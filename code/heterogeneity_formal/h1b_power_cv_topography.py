#!/usr/bin/env python
# coding: utf-8 -*-
# ============================================================
# H1b: 电极水平频带功率 CV 地形图（5 频带 × 5 子图）
# ------------------------------------------------------------
# 数据: data/part2_heterogeneity_87nights.xlsx 的 CV_Scalp 工作表
#       (87 夜正式口径: 多段夜已拼接, 已剔除 Nathalie-3; 2026-12-22 起为清洗后数据)
# 排除 30 个肌电重导（清洗前 87 夜中位 rel_beta > 0.016）：仅用剩余 226 导插值/统计，
# 重导位置以灰点标出。
# 每个子图 = 一个频带; 颜色 = 跨夜 CV (log), 5 个子图共享
# 样式: RdYlBu_r, contours=4, 混合模板头半径 (自适应)
# 输出: fig/heterogeneity_formal/H1b_power_cv_topography.png (600dpi) + .pdf
# ============================================================
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mne

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
XL = _PAPER / "data" / "part2_heterogeneity_87nights.xlsx"
OUT = _PAPER / "fig" / "heterogeneity_formal"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 11, "axes.titlesize": 11,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})

BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
NICE = {"delta": "Delta (0.5–4.5 Hz)", "theta": "Theta (4.5–8 Hz)",
        "alpha": "Alpha (8–12 Hz)", "sigma": "Sigma (12–16 Hz)",
        "beta": "Beta (16–30 Hz)"}

# 肌电影响较大的 30 个导（清洗前 87 夜中位 rel_beta > 0.016）
HEAVY = ["E62", "E63", "E64", "E69", "E70", "E71", "E72", "E74", "E75", "E76",
         "E84", "E85", "E86", "E96", "E97", "E98", "E162", "E163", "E164",
         "E171", "E172", "E173", "E179", "E180", "E181", "E182", "E192", "E193",
         "E194", "E202"]

# ---------- 数据 ----------
sc = pd.read_excel(XL, sheet_name="CV_Scalp")
summary = pd.read_excel(XL, sheet_name="Summary")
n_nights = int(summary["N_nights"].iloc[0])
print(f"CV_Scalp: {sc.shape}, N_nights = {n_nights}")

# 电极坐标: MNE 标准 GSN-HydroCel-256 (与 H1 同一套)
info = mne.create_info(ch_names=[f"E{i}" for i in range(1, 257)],
                       sfreq=100.0, ch_types="eeg")
info.set_montage(mne.channels.make_standard_montage("GSN-HydroCel-256"))
picks = mne.pick_types(info, meg=False, eeg=True)
pos = np.array([info["chs"][p]["loc"][:2] for p in picks])
ch_names = [info["ch_names"][p] for p in picks]
idx_of = {c: i for i, c in enumerate(ch_names)}
heavy_idx = np.array([idx_of[c] for c in HEAVY])
keep_idx = np.array([i for i in range(len(ch_names)) if i not in set(heavy_idx)])
HEAD_RADIUS = float(np.hypot(pos[:, 0], pos[:, 1]).max() * 1.01)
# 与 fig1 混合模板一致的电极布局：直接传 info（MNE 3D→2D 球面投影），而非 pos 的 loc[:2]
info_keep = mne.pick_info(info, keep_idx.tolist(), copy=True)
from mne.channels.layout import _find_topomap_coords
_xy_all = _find_topomap_coords(info, picks, sphere=(0, 0, 0, HEAD_RADIUS))
pos_heavy = _xy_all[heavy_idx]


def vec(feat):
    """某特征的 256 导 CV, 按 montage 通道顺序排列"""
    v = np.full(len(ch_names), np.nan)
    sub = sc[sc.Feature == feat]
    for loc, cv in zip(sub["Location"], sub["CV"]):
        if loc in idx_of:
            v[idx_of[loc]] = cv
    return v


vals = {b: vec(f"Power_{b}") for b in BANDS}
vals_keep = {b: vals[b][keep_idx] for b in BANDS}
for b in BANDS:
    n_nan = int(np.isnan(vals_keep[b]).sum())
    print(f"  Power_{b}: 226 导中缺失 {n_nan}, "
          f"median CV={np.nanmedian(vals_keep[b]):.3f}, max={np.nanmax(vals_keep[b]):.3f}")

# ---- 与 H1c(相对功率版)统一色条范围: 取 绝对∪相对 的并集 (均只统计 226 导) ----
ns_nightly = pd.read_excel(XL, sheet_name="Nightly_Scalp")
abs_mats = {b: ns_nightly.pivot_table(index="Night", columns="Channel",
                                      values=f"Power_{b}", aggfunc="median")
            .reindex(columns=ch_names) for b in BANDS}
_total = sum(abs_mats[b] for b in BANDS)
rel_cv_for_range = []
for b in BANDS:
    rel = abs_mats[b] / _total
    c = (rel.std(ddof=1) / rel.mean()).abs().to_numpy(dtype=float)
    rel_cv_for_range.append(c[keep_idx])
abs_all = np.concatenate(list(vals_keep.values()))
rel_all = np.concatenate(rel_cv_for_range)
cmin = float(min(np.nanmin(abs_all), np.nanmin(rel_all)))
cmax = float(max(np.nanmax(abs_all), np.nanmax(rel_all)))
vmin, vmax = np.log10(cmin), np.log10(cmax)
print(f"统一对数色阶(绝对∪相对): CV [{cmin:.3f}, {cmax:.3f}] -> log10 [{vmin:.2f}, {vmax:.2f}]")

# ---------- 绘图: 单排 5 子图 ----------
fig, axes = plt.subplots(1, len(BANDS), figsize=(3.2 * len(BANDS) + 1.2, 4.0))
im = None
for j, b in enumerate(BANDS):
    v = np.log10(vals_keep[b])                 # log10 变换后线性绘制
    im, _ = mne.viz.plot_topomap(v, info_keep, axes=axes[j], cmap="RdYlBu_r",
                                 vlim=(vmin, vmax), contours=4, show=False,
                                 extrapolate="head",
                                 sphere=(0, 0, 0, HEAD_RADIUS))
    axes[j].scatter(pos_heavy[:, 0], pos_heavy[:, 1], s=7, c="0.62",
                    marker="o", linewidths=0, zorder=5)
    axes[j].set_title(f"{NICE[b]}\nmedian CV = {np.nanmedian(vals_keep[b]):.3f}   "
                      f"max = {np.nanmax(vals_keep[b]):.2f}", fontsize=10)

cb = fig.colorbar(im, ax=axes.tolist(), fraction=0.015, pad=0.01,
                  orientation="vertical")
cb.set_label(f"Cross-night CV = |σ / μ|  ({n_nights} nights, log scale)")
# 色条刻度: 在 CV 原值上取均匀好看的刻度, 位置 = log10(CV)
CV_TICKS = [0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0]
ticks = [np.log10(t) for t in CV_TICKS if cmin <= t <= cmax]
labels = [f"{t:g}" for t in CV_TICKS if cmin <= t <= cmax]
cb.set_ticks(ticks)
cb.set_ticklabels(labels)

fig.suptitle("Per-electrode cross-night CV of scalp band power — five bands, 226 channels\n"
             "(30 EMG-heavy electrodes excluded, grey dots = excluded positions; "
             "per-night value = median over all 30-s epochs; log colour scale unified with H1c)",
             fontsize=12, fontweight="bold", y=1.06)

out_base = OUT / "H1b_power_cv_topography"
fig.savefig(str(out_base) + ".png", dpi=600, bbox_inches="tight", facecolor="white")
fig.savefig(str(out_base) + ".pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"[saved] {out_base}.png (600dpi) + .pdf")
