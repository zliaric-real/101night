# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本：YASA 各分期的平均头皮地形图（5 期 × 5 频带）
# ------------------------------------------------------------
# 正文对应：Results §3.2 / 图注
#
# 数据：
#   data/psd/*.npz                      (n_epoch, 5, 256) 绝对功率
#   data/epoch_labels_kmeans_k5.csv     night, epoch(文件内), yasa_label, file
#
# 口径（与 fig1_topography_kmeans.py 完全一致）：
#   * 逐导相对功率（每导 5 个频带归一，和 = 1），加逐夜下界防止除零
#   * 每期取该期全部 epoch 的平均地形，再跨夜平均
#   * 每夜每期少于 MIN_EPOCH 个 epoch 则不参与
#   * 两个 3D 电极布局、头圈半径均由蒙太奇实测（非硬编码）
#   * 每频带独立色标（99 分位）
#
# 输出：fig/fig1_topography_yasa.png
# 运行：python fig1_topography_yasa.py
# ============================================================
from __future__ import annotations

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
OUT_NAME = "fig1_topography_yasa.png"

DPI = 300
MIN_EPOCH = 10
EPS_FRAC = 1e-6
BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
STAGE_NAMES = ["Wake", "N1", "N2", "N3", "REM"]
N_CH = 256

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

# 头圈半径 = 蒙太奇实测最大 2D 投影半径 × 1.01
_pos = montage.get_positions()["ch_pos"]
_r = np.array([np.hypot(v[0], v[1]) for k, v in _pos.items() if k.startswith("E")])
HEAD_RADIUS = float(_r.max() * 1.01)
print(f"[head] r_max={_r.max():.4f} -> sphere={HEAD_RADIUS:.4f}")


def rel_power(P: np.ndarray, eps_frac: float = EPS_FRAC) -> np.ndarray:
    s = P.sum(axis=1, keepdims=True)
    pos = np.where(s > 0, s, np.nan)
    med = np.nanmedian(pos, axis=0, keepdims=True)
    med = np.nan_to_num(med, nan=1.0)
    eps = eps_frac * np.maximum(med, 1e-30)
    return np.clip(P / np.maximum(s, eps), 0.0, 1.0)


def load_labels() -> pd.DataFrame:
    lab = pd.read_csv(LABEL_CSV)
    lab = lab[(lab["yasa_label"] >= 0) & (lab["yasa_label"] <= 4)].copy()

    # CSV 的 epoch 是「文件内序号」：按文件后缀累积成整夜序号
    sizes = {}
    for (night, f), g in lab.groupby(["night", "file"]):
        sizes.setdefault(night, {})[f] = int(g["epoch"].max()) + 1
    offs = {}
    for night, files in sizes.items():
        acc = 0
        for f in sorted(files):
            offs[(night, f)] = acc
            acc += files[f]
    lab["gepoch"] = [e + offs[(n, f)]
                     for n, e, f in zip(lab["night"], lab["epoch"], lab["file"])]
    return lab


def main():
    psd_files = {}
    for f in PSD.glob("*.npz"):
        m = re.search(r"Nathalie-(\d+)", f.name)
        if m:
            psd_files[int(m.group(1))] = f
    print(f"[psd] {len(psd_files)} 夜")

    lab = load_labels()
    per_night = {}
    for night, g in lab.groupby("night"):
        per_night[int(night)] = (g["gepoch"].values.astype(int),
                                 g["yasa_label"].values.astype(int))

    sums = {(s, b): [] for s in range(5) for b in range(5)}
    used = {s: 0 for s in range(5)}

    for night, f in sorted(psd_files.items()):
        if night not in per_night:
            continue
        z = np.load(f, mmap_mode="r")
        P = np.asarray(z["power"], dtype=np.float32)
        n = P.shape[0]
        ep, st = per_night[night]
        ok = (ep >= 0) & (ep < n)
        ep, st = ep[ok], st[ok]
        if ep.size == 0:
            continue

        rel = rel_power(P)
        for s in range(5):
            idx = ep[st == s]
            if idx.size < MIN_EPOCH:
                continue
            vec = rel[idx].mean(axis=0)
            for b in range(5):
                sums[(s, b)].append(vec[b])
            used[s] += 1
        del P, rel, z

    print("[nights per stage] " + ", ".join(f"{STAGE_NAMES[s]}={used[s]}" for s in range(5)))

    means = {}
    for s in range(5):
        for b in range(5):
            v = sums[(s, b)]
            if v:
                means[(s, b)] = np.nanmean(np.stack(v), axis=0)

    if not means:
        raise SystemExit("没有可用的数据，请检查标签对齐")

    vmaxes = []
    for b in range(5):
        vals = np.concatenate([means[(s, b)].ravel() for s in range(5)
                               if (s, b) in means])
        vmaxes.append(float(np.percentile(vals, 99)))

    fig = plt.figure(figsize=(15, 16))
    gs = fig.add_gridspec(6, 5, height_ratios=[1, 1, 1, 1, 1, 0.06],
                          hspace=0.08, wspace=0.03)

    for i, s in enumerate(range(5)):
        for j, band in enumerate(BANDS):
            ax = fig.add_subplot(gs[i, j])
            if (s, j) not in means:
                ax.axis("off")
                continue
            mne.viz.plot_topomap(means[(s, j)], info, axes=ax, show=False,
                                 cmap="RdBu_r", vlim=(0, vmaxes[j]), contours=0,
                                 extrapolate="head", sphere=(0, 0, 0, HEAD_RADIUS))
            ax.set_xticks([]); ax.set_yticks([])
            if i == 0:
                ax.set_title(band, fontsize=11, pad=4)
            if j == 0:
                ax.text(-0.28, 0.5, STAGE_NAMES[s], transform=ax.transAxes,
                        rotation=90, va="center", ha="center", fontsize=12)

    for j, band in enumerate(BANDS):
        cax = fig.add_subplot(gs[5, j])
        sm = plt.cm.ScalarMappable(norm=Normalize(0, vmaxes[j]), cmap="RdBu_r")
        cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
        cb.set_label(f"{band}: 0–{vmaxes[j]:.2f}", fontsize=9)
        cb.ax.tick_params(labelsize=7)

    # 图内不放总标题（投稿体例）；图注建议：
    # "Fig. X | Mean scalp topography of per-channel relative band power for each
    #  YASA stage. Rows are stages (Wake, N1, N2, N3, REM); columns are frequency
    #  bands. Each band has its own colour scale (99th percentile)."

    out_path = OUT / OUT_NAME
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=DPI,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}  vmax per band = {[round(v, 3) for v in vmaxes]}")


if __name__ == "__main__":
    main()
