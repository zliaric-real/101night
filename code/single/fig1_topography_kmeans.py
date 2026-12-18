# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本：K-means(k=5) 各簇的平均头皮地形图（5 簇 × 5 频带）
# ------------------------------------------------------------
# 正文对应：Results §3.5 / 图注
#
# 数据：
#   data/psd/*.npz                      (n_epoch, 5, 256) 绝对功率
#   data/epoch_labels_kmeans_k5.csv     night, epoch(文件内), cluster, file
#
# 口径：
#   * 逐导相对功率（每导 5 个频带归一，和 = 1），并加逐夜下界防止除零
#   * 每簇取该簇全部 epoch 的平均地形，再跨夜平均
#   * 每夜每簇少于 MIN_EPOCH 个 epoch 则不参与
#   * 列（簇）按匈牙利匹配到的分期顺序排列，行标签保留原始簇号
#   * 每个频带独立色标（99 分位）
#
# 输出：fig/fig1_topography_kmeans.png
# 运行：python fig1_topography_kmeans.py
# ============================================================
from __future__ import annotations

import json
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import mne
from scipy.optimize import linear_sum_assignment

warnings.filterwarnings("ignore")

# ============================================================
# 路径与参数
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
PSD = DATA / "psd"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)
LABEL_CSV = DATA / "epoch_labels_kmeans_k5.csv"
OUT_NAME = "fig1_topography_kmeans.png"

DPI = 300
MIN_EPOCH = 10
EPS_FRAC = 1e-6
BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
STAGE_NAMES = ["Wake", "N1", "N2", "N3", "REM"]
N_CH = 256
# 头圈半径由蒙太奇实测最大投影半径决定（见下方 set_montage 之后）。
# 注意：0.15 是「制造商坐标」的最大半径，而本脚本用的是 MNE 的
# GSN-HydroCel-256 模板（重标定版，最大半径约 0.106），两者不可混用。

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "figure.dpi": 120, "savefig.dpi": DPI,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


# ============================================================
# 电极与相对功率
# ============================================================
CH_NAMES = [f"E{i}" for i in range(1, N_CH + 1)]
montage = mne.channels.make_standard_montage("GSN-HydroCel-256")
info = mne.create_info(CH_NAMES, 100.0, "eeg")
info.set_montage(montage, on_missing="ignore", match_case=False)
print(f"[montage] {len(info.ch_names)} channels")

# 头圈半径 = 蒙太奇实测最大 2D 投影半径 × 1.01，使最外圈电极正好落在头圈上
_pos = montage.get_positions()["ch_pos"]
_r = np.array([np.hypot(v[0], v[1]) for k, v in _pos.items() if k.startswith("E")])
HEAD_RADIUS = float(_r.max() * 1.01)
print(f"[head] r_max={_r.max():.4f} -> sphere={HEAD_RADIUS:.4f}")


def rel_power(P: np.ndarray, eps_frac: float = EPS_FRAC) -> np.ndarray:
    s = P.sum(axis=1, keepdims=True)                       # (n,1,256)
    pos = np.where(s > 0, s, np.nan)
    med = np.nanmedian(pos, axis=0, keepdims=True)
    med = np.nan_to_num(med, nan=1.0)
    eps = eps_frac * np.maximum(med, 1e-30)
    return np.clip(P / np.maximum(s, eps), 0.0, 1.0)


def load_labels():
    lab = pd.read_csv(LABEL_CSV)
    lab = lab[lab["cluster"] >= 0].copy()

    # CSV 的 epoch 是「文件内序号」：按文件后缀排序累积成整夜序号
    offs, cursor = {}, {}
    for (night, f), g in lab.groupby(["night", "file"]):
        cursor.setdefault(night, {})[f] = int(g["epoch"].max()) + 1
    for night, files in cursor.items():
        acc = 0
        for f in sorted(files):
            offs[(night, f)] = acc
            acc += files[f]
    lab["gepoch"] = [e + offs[(n, f)]
                     for n, e, f in zip(lab["night"], lab["epoch"], lab["file"])]
    return lab


def cluster_order(lab: pd.DataFrame):
    conf = np.zeros((5, 5), dtype=int)
    for s, c in zip(lab["yasa_label"].astype(int), lab["cluster"].astype(int)):
        conf[s, c] += 1
    row, col = linear_sum_assignment(-conf)
    return list(col), {int(s): int(c) for s, c in zip(row, col)}


def main():
    psd_files = {}
    for f in PSD.glob("*.npz"):
        m = re.search(r"Nathalie-(\d+)", f.name)
        if m:
            psd_files[int(m.group(1))] = f
    print(f"[psd] {len(psd_files)} 夜")

    lab = load_labels()
    order, mapping = cluster_order(lab)
    print(f"[mapping] 分期 -> 簇 {mapping}")
    print(f"[columns] {['C%d' % c for c in order]}")

    # 每夜每簇的 epoch 索引
    per_night = {}
    for night, g in lab.groupby("night"):
        per_night[int(night)] = (g["gepoch"].values.astype(int),
                                 g["cluster"].values.astype(int))

    sums = {(c, b): [] for c in range(5) for b in range(5)}
    used = {c: 0 for c in range(5)}

    for night, f in sorted(psd_files.items()):
        if night not in per_night:
            continue
        z = np.load(f, mmap_mode="r")
        P = np.asarray(z["power"], dtype=np.float32)
        n = P.shape[0]
        ep, cl = per_night[night]
        ok = (ep >= 0) & (ep < n)
        ep, cl = ep[ok], cl[ok]
        if ep.size == 0:
            continue

        rel = rel_power(P)
        for c in range(5):
            idx = ep[cl == c]
            if idx.size < MIN_EPOCH:
                continue
            vec = rel[idx].mean(axis=0)          # (5, 256)
            for b in range(5):
                sums[(c, b)].append(vec[b])
            used[c] += 1
        del P, rel, z

    print("[nights per cluster] " + ", ".join(f"C{c}={used[c]}" for c in range(5)))

    means = {}
    for c in range(5):
        for b in range(5):
            v = sums[(c, b)]
            if v:
                means[(c, b)] = np.nanmean(np.stack(v), axis=0)

    if not means:
        raise SystemExit("没有可用的数据，请检查标签对齐")

    vmaxes = []
    for b in range(5):
        vals = np.concatenate([means[(c, b)].ravel() for c in range(5)
                               if (c, b) in means])
        vmaxes.append(float(np.percentile(vals, 99)))

    fig = plt.figure(figsize=(15, 16))
    gs = fig.add_gridspec(6, 5, height_ratios=[1, 1, 1, 1, 1, 0.06],
                          hspace=0.08, wspace=0.03)

    for i, c in enumerate(order):
        for j, band in enumerate(BANDS):
            ax = fig.add_subplot(gs[i, j])
            if (c, j) not in means:
                ax.axis("off")
                continue
            mne.viz.plot_topomap(means[(c, j)], info, axes=ax, show=False,
                                 cmap="RdBu_r", vlim=(0, vmaxes[j]), contours=0,
                                 extrapolate="head", sphere=(0, 0, 0, HEAD_RADIUS))
            ax.set_xticks([]); ax.set_yticks([])
            if i == 0:
                ax.set_title(band, fontsize=11, pad=4)
            if j == 0:
                ax.text(-0.28, 0.5, f"C{c}", transform=ax.transAxes,
                        rotation=90, va="center", ha="center", fontsize=13)

    for j, band in enumerate(BANDS):
        cax = fig.add_subplot(gs[5, j])
        sm = plt.cm.ScalarMappable(norm=Normalize(0, vmaxes[j]), cmap="RdBu_r")
        cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
        cb.set_label(f"{band}: 0–{vmaxes[j]:.2f}", fontsize=9)
        cb.ax.tick_params(labelsize=7)

    # 图内不放总标题（投稿体例）；图注建议：
    # "Fig. X | Mean scalp topography of per-channel relative band power for each
    #  K-means cluster. Rows are clusters (ordered by the YASA stage they were
    #  matched to: C2→Wake, C1→N1, C4→N2, C0→N3, C3→REM); columns are frequency
    #  bands. Each band has its own colour scale (99th percentile)."

    out_path = OUT / OUT_NAME
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=DPI,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}  vmax per band = {[round(v, 3) for v in vmaxes]}")


if __name__ == "__main__":
    main()
