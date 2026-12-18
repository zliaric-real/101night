#!/usr/bin/env python
# coding: utf-8 -*-
# ============================================================
# H1b: 电极水平频带功率 CV 地形图（5 频带 × 5 子图）
# ------------------------------------------------------------
# 数据: data/part2_heterogeneity_87nights.xlsx 的 CV_Scalp 工作表
#       (87 夜正式口径: 多段夜已拼接, 已剔除 Nathalie-3)
# 每个子图 = 一个频带, 256 个电极各显示自己的跨夜 CV
# 色阶: 5 个子图共享 (同一颜色 = 同一 CV 值), 线性
# 样式: 与 H1 一致 (RdYlBu_r, contours=4, GSN-HydroCel-256 montage)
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


def vec(feat):
    """某特征的 256 导 CV, 按 montage 通道顺序排列"""
    v = np.full(len(ch_names), np.nan)
    sub = sc[sc.Feature == feat]
    for loc, cv in zip(sub["Location"], sub["CV"]):
        if loc in idx_of:
            v[idx_of[loc]] = cv
    return v


vals = {b: vec(f"Power_{b}") for b in BANDS}
for b in BANDS:
    n_nan = int(np.isnan(vals[b]).sum())
    print(f"  Power_{b}: 256 导中缺失 {n_nan}, "
          f"median CV={np.nanmedian(vals[b]):.3f}, max={np.nanmax(vals[b]):.3f}")

# ---- 与 H1c(相对功率版)统一色条范围: 取 绝对∪相对 的并集 ----
# 相对功率 CV 从 Nightly_Scalp 现算 (rel = 频带 / 五频带总和 0.5–30 Hz), 仅用于定范围
ns_nightly = pd.read_excel(XL, sheet_name="Nightly_Scalp")
abs_mats = {b: ns_nightly.pivot_table(index="Night", columns="Channel",
                                      values=f"Power_{b}", aggfunc="median")
            .reindex(columns=ch_names) for b in BANDS}
_total = sum(abs_mats[b] for b in BANDS)
rel_cv_for_range = []
for b in BANDS:
    rel = abs_mats[b] / _total
    rel_cv_for_range.append((rel.std(ddof=1) / rel.mean()).abs().to_numpy(dtype=float))
abs_all = np.concatenate(list(vals.values()))
rel_all = np.concatenate(rel_cv_for_range)
cmin = float(min(np.nanmin(abs_all), np.nanmin(rel_all)))
cmax = float(max(np.nanmax(abs_all), np.nanmax(rel_all)))
vmin, vmax = np.log10(cmin), np.log10(cmax)
print(f"统一对数色阶(绝对∪相对): CV [{cmin:.3f}, {cmax:.3f}] -> log10 [{vmin:.2f}, {vmax:.2f}]")

# ---------- 绘图: 单排 5 子图 ----------
fig, axes = plt.subplots(1, len(BANDS), figsize=(3.2 * len(BANDS) + 1.2, 4.0))
im = None
for j, b in enumerate(BANDS):
    v = np.log10(vals[b])                      # log10 变换后线性绘制
    im, _ = mne.viz.plot_topomap(v, pos, axes=axes[j], cmap="RdYlBu_r",
                                 vlim=(vmin, vmax), contours=4, show=False,
                                 sphere=(0, 0, 0, 0.095))
    axes[j].set_title(f"{NICE[b]}\nmedian CV = {np.nanmedian(vals[b]):.3f}   "
                      f"max = {np.nanmax(vals[b]):.2f}", fontsize=10)

cb = fig.colorbar(im, ax=axes.tolist(), fraction=0.015, pad=0.01,
                  orientation="vertical")
cb.set_label(f"Cross-night CV = |σ / μ|  ({n_nights} nights, log scale)")
# 色条刻度: 在 CV 原值上取均匀好看的刻度, 位置 = log10(CV)
CV_TICKS = [0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0]
ticks = [np.log10(t) for t in CV_TICKS if cmin <= t <= cmax]
labels = [f"{t:g}" for t in CV_TICKS if cmin <= t <= cmax]
cb.set_ticks(ticks)
cb.set_ticklabels(labels)

fig.suptitle("Per-electrode cross-night CV of scalp band power — five bands, 256 channels\n"
             "per-night value = median over all 30-s epochs; "
             "log colour scale unified with the relative-power version (H1c); same colour = same CV",
             fontsize=12.5, fontweight="bold", y=1.06)

out_base = OUT / "H1b_power_cv_topography"
fig.savefig(str(out_base) + ".png", dpi=600, bbox_inches="tight", facecolor="white")
fig.savefig(str(out_base) + ".pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"[saved] {out_base}.png (600dpi) + .pdf")
