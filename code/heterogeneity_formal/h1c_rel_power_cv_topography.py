#!/usr/bin/env python
# coding: utf-8 -*-
# ============================================================
# H1c: 电极水平"相对"频带功率 CV 地形图（5 频带 × 5 子图）
# ------------------------------------------------------------
# 与 H1b（绝对功率）配对, 补齐头皮水平的形状-幅度分离
# 数据: data/part2_heterogeneity_87nights.xlsx 的 Nightly_Scalp 工作表
#       (87 夜正式口径: 多段夜已拼接, 已剔除 Nathalie-3)
# 定义: 每夜每电极 rel = Power_band / Σ(五频带)   [五带连续覆盖 0.5–30 Hz]
#       每夜值 = 该夜全部 30s epoch 功率的中位数(已在 Nightly_Scalp 中)
#       CV = |σ/μ|, 跨 87 夜, 逐电极计算
# 色阶: 5 个子图共享对数色阶 (同一颜色 = 同一 CV 值), 与 H1b/H4 一致
# 输出: fig/heterogeneity_formal/H1c_rel_power_cv_topography.png (600dpi) + .pdf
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

# ---------- 电极坐标: MNE 标准 GSN-HydroCel-256 (与 H1/H1b 同一套) ----------
info = mne.create_info(ch_names=[f"E{i}" for i in range(1, 257)],
                       sfreq=100.0, ch_types="eeg")
info.set_montage(mne.channels.make_standard_montage("GSN-HydroCel-256"))
picks = mne.pick_types(info, meg=False, eeg=True)
pos = np.array([info["chs"][p]["loc"][:2] for p in picks])
ch_names = [info["ch_names"][p] for p in picks]
idx_of = {c: i for i, c in enumerate(ch_names)}

# ---------- 数据: 逐夜绝对功率 -> 每夜相对功率 -> 跨夜 CV ----------
ns = pd.read_excel(XL, sheet_name="Nightly_Scalp")
n_nights = ns["Night"].nunique()
print(f"Nightly_Scalp: {ns.shape}, 夜数 = {n_nights}, 通道数 = {ns['Channel'].nunique()}")

# 每个频带的 夜×电极 矩阵 (按 montage 通道顺序排列列)
abs_mats = {}
for b in BANDS:
    w = ns.pivot_table(index="Night", columns="Channel",
                       values=f"Power_{b}", aggfunc="median")
    abs_mats[b] = w.reindex(columns=ch_names)          # (87, 256)

# 每夜相对功率: 该频带 / 五频带总和 (0.5–30 Hz)
total = sum(abs_mats[b] for b in BANDS)                 # (87, 256)
print(f"五频带总和范围: {total.min().min():.3e} ~ {total.max().max():.3e} V² "
      f"(全部 > 0: {bool((total > 0).all().all())})")

rel_cv = {}
for b in BANDS:
    rel = abs_mats[b] / total                           # (87, 256) 每夜相对功率
    cv = (rel.std(ddof=1) / rel.mean()).abs()           # (256,) 跨夜 CV
    rel_cv[b] = cv.to_numpy(dtype=float)

# ---------- 汇总对照: 绝对 vs 相对 ----------
print("\n=== 电极水平 CV 汇总 (256 导中位数 / 最大值) ===")
print(f"{'band':>7s} | {'abs median':>10s} {'abs max':>8s} | {'rel median':>10s} {'rel max':>8s}")
for b in BANDS:
    print(f"{b:>7s} | {'—':>10s} {'—':>8s} | "
          f"{np.nanmedian(rel_cv[b]):>10.3f} {np.nanmax(rel_cv[b]):>8.3f}")

# ---------- 绘图: 单排 5 子图, 共享对数色阶 ----------
# ---- 与 H1b(绝对功率版)统一色条范围: 取 绝对∪相对 的并集 ----
# 绝对功率 CV 从 abs_mats 现算 (与 CV_Scalp 表一致, 已验证), 仅用于定范围
abs_cv_for_range = [(abs_mats[b].std(ddof=1) / abs_mats[b].mean()).abs().to_numpy(dtype=float)
                    for b in BANDS]
abs_all = np.concatenate(abs_cv_for_range)
rel_all = np.concatenate(list(rel_cv.values()))
cmin = float(min(np.nanmin(abs_all), np.nanmin(rel_all)))
cmax = float(max(np.nanmax(abs_all), np.nanmax(rel_all)))
vmin, vmax = np.log10(cmin), np.log10(cmax)
print(f"\n统一对数色阶(绝对∪相对): CV [{cmin:.3f}, {cmax:.3f}] -> log10 [{vmin:.2f}, {vmax:.2f}]")

fig, axes = plt.subplots(1, len(BANDS), figsize=(3.2 * len(BANDS) + 1.2, 4.0))
im = None
for j, b in enumerate(BANDS):
    v = np.log10(rel_cv[b])
    im, _ = mne.viz.plot_topomap(v, pos, axes=axes[j], cmap="RdYlBu_r",
                                 vlim=(vmin, vmax), contours=4, show=False,
                                 sphere=(0, 0, 0, 0.095))
    axes[j].set_title(f"{NICE[b]}\nmedian CV = {np.nanmedian(rel_cv[b]):.3f}   "
                      f"max = {np.nanmax(rel_cv[b]):.2f}", fontsize=10)

cb = fig.colorbar(im, ax=axes.tolist(), fraction=0.015, pad=0.01,
                  orientation="vertical")
cb.set_label(f"Cross-night CV = |σ / μ|  ({n_nights} nights, log scale)")
CV_TICKS = [0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0]
ticks = [np.log10(t) for t in CV_TICKS if cmin <= t <= cmax]
labels = [f"{t:g}" for t in CV_TICKS if cmin <= t <= cmax]
cb.set_ticks(ticks)
cb.set_ticklabels(labels)

fig.suptitle("Per-electrode cross-night CV of scalp relative band power — five bands, 256 channels\n"
             "relative = band power / five-band (0.5–30 Hz) total, per night per electrode; "
             "per-night value = median over all 30-s epochs; log scale unified with H1b (absolute)",
             fontsize=12, fontweight="bold", y=1.08)

out_base = OUT / "H1c_rel_power_cv_topography"
fig.savefig(str(out_base) + ".png", dpi=600, bbox_inches="tight", facecolor="white")
fig.savefig(str(out_base) + ".pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"[saved] {out_base}.png (600dpi) + .pdf")
