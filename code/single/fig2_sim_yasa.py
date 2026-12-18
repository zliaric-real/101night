# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本：YASA 各分期的跨夜地形相似矩阵
#           （5 期 × 5 频带，每格一个 夜×夜 矩阵）
# ------------------------------------------------------------
# 与 fig2_sim_kmeans.py 同一套口径：
#   * 每夜每期取相对功率（每导 5 带归一）的平均地形（256 维）
#   * 夜与夜之间在 256 个导联上做 Spearman 相关
#   * 每夜每期少于 MIN_EPOCH 个 epoch 则不计入 → 各期 n 不同
#   * 对角线固定 1.0；所有面板共用 0.5–1.0 量程；RdBu_r
#
# 输出：fig/fig2_sim_yasa.png
# 运行：python fig2_sim_yasa.py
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
VMIN, VMAX = 0.5, 1.0
BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
STAGE_NAMES = ["Wake", "N1", "N2", "N3", "REM"]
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
    lab = lab[(lab["yasa_label"] >= 0) & (lab["yasa_label"] <= 4)].copy()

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
                                 g["yasa_label"].values.astype(int))

    maps = {(s, b): {} for s in range(5) for b in range(5)}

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
                maps[(s, b)][night] = vec[b]
        del P, rel, z
    return maps


def draw(ax, S, nights, band=None, title_size=10, show_n=True):
    S = S.copy()
    np.fill_diagonal(S, 1.0)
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
    fig, axes = plt.subplots(5, 5, figsize=(20, 19))
    for i, s in enumerate(range(5)):
        for j, band in enumerate(BANDS):
            ax = axes[i, j]
            d = maps[(s, j)]
            nights = sorted(d)
            if len(nights) < 2:
                ax.axis("off")
                continue
            R = np.stack([d[n] for n in nights])
            draw(ax, spear_matrix(R), nights)
            if i == 0:
                ax.annotate(band, xy=(0.5, 1.20), xycoords="axes fraction",
                            ha="center", fontsize=12)
            if j == 0:
                ax.text(-0.28, 0.5, STAGE_NAMES[s], transform=ax.transAxes,
                        rotation=90, va="center", ha="center", fontsize=12)
    add_colorbar(fig, axes, fraction=0.03, pad=0.05)

    out = OUT / "fig2_sim_yasa.png"
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out.with_suffix(_ext), dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"[saved] {out}")


def fig_avg(maps):
    """5 期取公共夜后平均；每个面板标出频带类别（与 kmeans 平均版对应）"""
    mats, nights = {}, None
    for b in range(5):
        sets = [set(maps[(s, b)]) for s in range(5)]
        common = sorted(set.intersection(*sets)) if all(sets) else []
        if len(common) < 2:
            continue
        acc = []
        for s in range(5):
            d = maps[(s, b)]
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

    out = OUT / "fig2_sim_yasa_avg.png"
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out.with_suffix(_ext), dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"[saved] {out}")


def main():
    maps = build_maps()
    for s in range(5):
        print(f"  {STAGE_NAMES[s]}: {[len(maps[(s, b)]) for b in range(5)]} nights per band")
    fig_full(maps)
    fig_avg(maps)


if __name__ == "__main__":
    main()
