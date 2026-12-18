# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本：K-means 各簇的跨夜地形相似矩阵
#   ① fig2_sim_kmeans.png      5 簇 × 5 频带（每格一个 夜×夜 矩阵）
#   ② fig2_sim_kmeans_avg.png  5 频带（对 5 个簇取平均，供正文用）
# ------------------------------------------------------------
# 配色与色标：
#   RdBu_r（蓝 = 低相关，红 = 高相关），**所有面板共用 0.5–1.0 的量程**，
#   每张图只有一条色条，便于跨面板直接比较。
#
# 数据：
#   data/psd/*.npz                      (n_epoch, 5, 256) 绝对功率
#   data/epoch_labels_kmeans_k5.csv     night, epoch(文件内), cluster, file
#
# 运行：python fig2_sim_kmeans.py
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
from matplotlib.cm import ScalarMappable
from scipy.stats import rankdata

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

DPI = 300
MIN_EPOCH = 10
EPS_FRAC = 1e-6
CMAP = "RdBu_r"
VMIN, VMAX = 0.5, 1.0        # 所有面板共用
BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
CLUSTER_ORDER = [2, 1, 4, 0, 3]          # Wake, N1, N2, N3, REM
CLUSTER_ROLE = {2: "Wake", 1: "N1", 4: "N2", 0: "N3", 3: "REM"}
N_CH = 256

plt.rcParams.update({
    "font.size": 9, "font.family": "sans-serif",
    "axes.titlesize": 10, "figure.dpi": 120, "savefig.dpi": DPI,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def rel_power(P: np.ndarray, eps_frac: float = EPS_FRAC) -> np.ndarray:
    s = P.sum(axis=1, keepdims=True)
    pos = np.where(s > 0, s, np.nan)
    med = np.nanmedian(pos, axis=0, keepdims=True)
    med = np.nan_to_num(med, nan=1.0)
    eps = eps_frac * np.maximum(med, 1e-30)
    return np.clip(P / np.maximum(s, eps), 0.0, 1.0)


def load_labels() -> pd.DataFrame:
    lab = pd.read_csv(LABEL_CSV)
    lab = lab[lab["cluster"] >= 0].copy()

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


def spear_matrix(R: np.ndarray) -> np.ndarray:
    return np.corrcoef(rankdata(R, axis=1))


def build_maps():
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
                                 g["cluster"].values.astype(int))

    maps = {(c, b): {} for c in range(5) for b in range(5)}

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
            vec = rel[idx].mean(axis=0)
            for b in range(5):
                maps[(c, b)][night] = vec[b]
        del P, rel, z
    return maps


def draw(ax, S, nights, band=None, title_size=10, show_n=True):
    """画一个 夜×夜 相似矩阵；band 作为子图标题（类别标签）"""
    S = S.copy()
    np.fill_diagonal(S, 1.0)              # 自身相关恒为 1
    ax.imshow(S, cmap=CMAP, vmin=VMIN, vmax=VMAX, interpolation="nearest")

    stat = f"mean r = {np.nanmean(S):.3f}"
    if show_n:
        stat += f"   (n = {len(nights)})"
    if band:
        ax.set_title(f"{band}\n{stat}", fontsize=title_size, pad=4)
    else:
        ax.set_title(stat, fontsize=8, pad=3)

    step = max(1, len(nights) // 4)
    t = np.arange(0, len(nights), step)
    ax.set_xticks(t)
    ax.set_xticklabels([nights[k] for k in t], fontsize=7)
    ax.set_yticks(t)
    ax.set_yticklabels([nights[k] for k in t], fontsize=7)
    ax.tick_params(length=2)


def add_colorbar(fig, axes, fraction=0.03, pad=0.05):
    sm = ScalarMappable(norm=Normalize(VMIN, VMAX), cmap=CMAP)
    cb = fig.colorbar(sm, ax=axes, orientation="horizontal",
                      fraction=fraction, pad=pad, aspect=60)
    cb.set_label("Spearman r across electrodes", fontsize=11)


def fig_full(maps):
    S_all = {}
    for c in CLUSTER_ORDER:
        for b in range(5):
            d = maps[(c, b)]
            nights = sorted(d)
            if len(nights) < 2:
                continue
            R = np.stack([d[n] for n in nights])
            S_all[(c, b)] = (spear_matrix(R), nights)

    fig, axes = plt.subplots(5, 5, figsize=(20, 19))
    for i, c in enumerate(CLUSTER_ORDER):
        for j, band in enumerate(BANDS):
            ax = axes[i, j]
            if (c, j) not in S_all:
                ax.axis("off")
                continue
            S, nights = S_all[(c, j)]
            draw(ax, S, nights)
            if i == 0:
                ax.annotate(band, xy=(0.5, 1.20), xycoords="axes fraction",
                            ha="center", fontsize=12)
            if j == 0:
                ax.text(-0.30, 0.5, f"C{c}  ({CLUSTER_ROLE[c]})",
                        transform=ax.transAxes, rotation=90,
                        va="center", ha="center", fontsize=11)
    add_colorbar(fig, axes, fraction=0.03, pad=0.05)

    out = OUT / "fig2_sim_kmeans.png"
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out.with_suffix(_ext), dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"[saved] {out}")


def fig_avg(maps):
    """5 个簇取公共夜后平均；每个面板标出频带类别"""
    mats, nights = {}, None
    for b in range(5):
        sets = [set(maps[(c, b)]) for c in CLUSTER_ORDER]
        common = sorted(set.intersection(*sets)) if all(sets) else []
        if len(common) < 2:
            continue
        acc = []
        for c in CLUSTER_ORDER:
            d = maps[(c, b)]
            R = np.stack([d[n] for n in common])
            acc.append(spear_matrix(R))
        mats[b] = np.nanmean(np.stack(acc), axis=0)
        nights = common

    fig, axes = plt.subplots(1, 5, figsize=(23, 5.6))
    for j, band in enumerate(BANDS):
        ax = axes[j]
        if j not in mats:
            ax.axis("off")
            continue
        draw(ax, mats[j], nights, band=band, title_size=11, show_n=False)
        ax.set_xlabel("Night")
        if j == 0:
            ax.set_ylabel("Night")
    add_colorbar(fig, axes, fraction=0.05, pad=0.22)

    out = OUT / "fig2_sim_kmeans_avg.png"
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out.with_suffix(_ext), dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"[saved] {out}")


def main():
    maps = build_maps()
    for c in CLUSTER_ORDER:
        print(f"  C{c} ({CLUSTER_ROLE[c]}): "
              f"{[len(maps[(c, b)]) for b in range(5)]} nights per band")
    fig_full(maps)
    fig_avg(maps)


if __name__ == "__main__":
    main()
