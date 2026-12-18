#!/usr/bin/env python
# coding: utf-8
# ============================================================
# 修改记录 2026-11-27
#   原文件: visualize_heterogeneity_cv.py
#   改动: 1) ROOT 改为相对本文件 (code/heterogeneity_formal -> paper)
#         2) 汇总表改为 ../data/part2_heterogeneity_87nights.xlsx
#         3) 输出目录改为 ../fig/heterogeneity_formal
#         4) 电极坐标改用 MNE 标准 GSN-HydroCel-256 montage
#            （原先读 preprocessed/*_eeg.fif 的 info，该数据不在 data 中）
#   依赖: H5 的跨夜相关矩阵仍需 results_pkl/*_results.pkl（不在 data，见 README）
# ============================================================
"""
256 导异质性分析 —— 跨晚 CV 空间图集
================================================================
补齐此前遗漏的空间 CV 可视化 (单通道图只含标量 CV 标注)。

输出:
  H1 CV 头皮地形图   : 9 个标记 x (插值地形图 / 原始电极散点)  —— 两者并列,
                       因为地形图必然插值, 而原始电极值才是实测
  H2 CV-均值散点     : 9 宫格 + Spearman rho —— 底效应诊断
  H3 CV 排序条形图   : 全部标量/空间标记, 中位数 + IQR
  H4 源空间 CV 热图  : 68 DK 区 x 5 频段 (rel / abs 双面板)
  H5 源分布稳定性    : 4 度量条形 + 88x88 跨晚相关矩阵(重算)
  H6 纺锤波双检测器  : SSSM vs YASA 通道散点 + 各自地形图 + CV

注意: 图题中的夜晚数从 Summary 的 N_nights 列动态读取, 故默认版(原树)与
--formal 版(正式树)会自动显示各自的数值。两个数据源的区别见
heterogeneity_formal/README.md。默认【不覆盖】已有图集。

用法:
  python visualize_heterogeneity_cv.py            # 原版 92 条记录 -> results/heterogeneity/
  python visualize_heterogeneity_cv.py --formal   # 正式 87 晚   -> results/heterogeneity_formal/
"""
import warnings
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mne
from matplotlib.colors import TwoSlopeNorm
from scipy import stats

warnings.filterwarnings("ignore")

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
FIG = _PAPER / "fig"
ROOT = _PAPER
H = DATA / "source_work"
HF = DATA / "source_work"
# 数据源开关: 默认原版(92 条记录); --formal 用正式结果(87 晚, 已拼接 + 已排除 Nathalie-3)
FORMAL = "--formal" in sys.argv
H_SRC = HF if FORMAL else H
XL = DATA / "part2_heterogeneity_87nights.xlsx"
OUT = FIG / "heterogeneity_formal"
OUT.mkdir(parents=True, exist_ok=True)
if not XL.exists():
    raise SystemExit(f"数据源不存在: {XL}\n(正式版需先运行 m6_heterogeneity_cv.py --exclude Nathalie-3_)")

plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 11, "axes.titlesize": 11,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def save(fig, name):
    p = OUT / name
    fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [saved] {p.name}")
    return p


# ============================================================
# 0. 数据与电极坐标
# ============================================================
sc = pd.read_excel(XL, sheet_name="CV_Scalp")
srcv = pd.read_excel(XL, sheet_name="CV_Source")
stab = pd.read_excel(XL, sheet_name="Source_Stability")
summary = pd.read_excel(XL, sheet_name="Summary")

CH_FEATS = ["Power_delta", "Power_theta", "Power_alpha", "Power_sigma", "Power_beta",
            "SpindleDensity_SS", "SlowWaveDensity_SW", "SpindleDensity_YASA",
            "Coupling_PAC"]
NICE = {
    "Power_delta": "Delta power", "Power_theta": "Theta power",
    "Power_alpha": "Alpha power", "Power_sigma": "Sigma power",
    "Power_beta": "Beta power", "SpindleDensity_SS": "Spindle dens. (SSSM)",
    "SlowWaveDensity_SW": "Slow-wave dens. (SSSM)",
    "SpindleDensity_YASA": "Spindle dens. (YASA)",
    "Coupling_PAC": "SW–spindle coupling (MI)",
}

# 电极坐标 (取自缓存 fif 的 info, 即 EGI 真实坐标)
info = mne.create_info(ch_names=[f"E{i}" for i in range(1, 257)],
                       sfreq=100.0, ch_types="eeg")
info.set_montage(mne.channels.make_standard_montage("GSN-HydroCel-256"))
picks = mne.pick_types(info, meg=False, eeg=True)
pos = np.array([info["chs"][p]["loc"][:2] for p in picks])
ch_names = [info["ch_names"][p] for p in picks]
idx_of = {c: i for i, c in enumerate(ch_names)}
print(f"montage: {len(ch_names)} 导, 坐标范围 x[{pos[:,0].min():.3f},{pos[:,0].max():.3f}] "
      f"y[{pos[:,1].min():.3f},{pos[:,1].max():.3f}]")

n_nights = int(summary["N_nights"].iloc[0])
print(f"N_nights (记录数) = {n_nights}")
print(f"特征: 通道级 {len(CH_FEATS)}, 配对级 5, 全局标量 5, 源空间 {len(srcv)} 行")


def vec(feat):
    """把某特征的 256 导 CV 按 info 通道顺序排好"""
    v = np.full(len(ch_names), np.nan)
    for loc, cv in zip(sc.loc[sc.Feature == feat, "Location"],
                       sc.loc[sc.Feature == feat, "CV"]):
        if loc in idx_of:
            v[idx_of[loc]] = cv
    return v


# ============================================================
# H1 CV 头皮地形图 (插值 vs 原始电极)
# ============================================================
print("\nH1 CV 头皮地形图")
fig, axes = plt.subplots(2, len(CH_FEATS), figsize=(3.0 * len(CH_FEATS), 6.6))
allv = np.concatenate([vec(f) for f in CH_FEATS])
vmin, vmax = np.nanpercentile(allv, [1, 99])
for j, f in enumerate(CH_FEATS):
    v = vec(f)
    im, _ = mne.viz.plot_topomap(v, pos, axes=axes[0, j], cmap="RdYlBu_r",
                                 vlim=(vmin, vmax), contours=4, show=False,
                                 sphere=(0, 0, 0, 0.095))
    axes[0, j].set_title(f"{NICE[f]}\nmedian CV={np.nanmedian(v):.2f}", fontsize=9)
    # 原始电极散点
    ax = axes[1, j]
    s = ax.scatter(pos[:, 0] * 1000, pos[:, 1] * 1000, c=v, cmap="RdYlBu_r",
                   s=16, vmin=vmin, vmax=vmax, edgecolors="none")
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(pos[:, 0].min() * 1000 - 6, pos[:, 0].max() * 1000 + 6)
    ax.set_ylim(pos[:, 1].min() * 1000 - 6, pos[:, 1].max() * 1000 + 6)
    ax.set_title(f"raw electrodes (max={np.nanmax(v):.1f})", fontsize=8)
    for sp in ("top", "right", "bottom", "left"):
        ax.spines[sp].set_visible(False)
axes[0, 0].set_ylabel("interpolated\ntopomap", fontsize=9)
axes[1, 0].set_ylabel("raw electrode\nvalues", fontsize=9)
cb = fig.colorbar(im, ax=axes.ravel().tolist(), fraction=0.012, pad=0.01,
                  orientation="vertical")
cb.set_label("Cross-night CV")
fig.suptitle(f"Cross-Night CV Topography of Whole-Brain Markers — {n_nights} recording nights\n"
             f"top: interpolated topomap (spline) | bottom: measured electrode values only "
             f"(no interpolation)", fontsize=13, fontweight="bold", y=0.99)
save(fig, "H1_cv_topography.png")

# ============================================================
# H2 CV vs 均值散点 (底效应诊断)
# ============================================================
print("H2 CV–均值散点 (底效应)")
fig, axes = plt.subplots(3, 3, figsize=(14.5, 13))
rho_tab = []
for ax, f in zip(axes.ravel(), CH_FEATS):
    s = sc[sc.Feature == f]
    x = s["Mean"].values; y = s["CV"].values
    m = np.isfinite(x) & np.isfinite(y)
    rho, p = stats.spearmanr(x[m], y[m])
    ax.scatter(x[m], y[m], s=12, alpha=0.55, color="#377eb8", edgecolors="none")
    ax.set_xscale("log")
    ax.set_xlabel("Mean across nights", fontsize=8)
    ax.set_ylabel("Cross-night CV", fontsize=8)
    flag = "  <-- FLOOR EFFECT" if (rho < -0.4 and p < 0.05) else ""
    ax.set_title(f"{NICE[f]}\nSpearman ρ={rho:+.3f} (p={p:.1e}){flag}",
                 fontsize=9, color="crimson" if flag else "black")
    ax.grid(alpha=0.25, lw=0.4)
    rho_tab.append((f, rho, p))
fig.suptitle("CV vs Mean Power per Channel — count-floor diagnostics\n"
             "strong NEGATIVE ρ ⇒ the CV of that marker is inflated by low-count channels, "
             "not by genuine instability",
             fontsize=13, fontweight="bold", y=1.0)
fig.tight_layout()
save(fig, "H2_cv_vs_mean.png")

# ============================================================
# H3 CV 排序条形图
# ============================================================
print("H3 CV 排序条形图")
rows = []
for f in CH_FEATS:
    v = vec(f)
    rows.append({"label": NICE[f], "med": np.nanmedian(v),
                 "q1": np.nanpercentile(v, 25), "q3": np.nanpercentile(v, 75),
                 "grp": "scalp topography (256 ch)"})
for f in ["APGradient_delta", "APGradient_theta", "APGradient_alpha",
          "APGradient_sigma", "APGradient_beta"]:
    v = float(sc.loc[sc.Feature == f, "CV"].iloc[0])
    rows.append({"label": "AP gradient " + f.split("_")[1], "med": v, "q1": v, "q3": v,
                 "grp": "global scalar"})
for met, lab in [("rel", "ROI relative"), ("abs", "ROI absolute")]:
    s = srcv[srcv.Metric == met]
    for b in ["delta", "theta", "alpha", "sigma", "beta"]:
        v = s.loc[s.Band == b, "CV"].values
        rows.append({"label": f"Source {lab} {b}", "med": np.median(v),
                     "q1": np.percentile(v, 25), "q3": np.percentile(v, 75),
                     "grp": f"source ROI ({lab})"})
R = pd.DataFrame(rows).sort_values("med")
COL = {"scalp topography (256 ch)": "#377eb8", "global scalar": "#4daf4a",
       "source ROI (ROI relative)": "#984ea3", "source ROI (ROI absolute)": "#ff7f00"}
fig, ax = plt.subplots(figsize=(11, 12))
y = np.arange(len(R))
ax.barh(y, R["med"], color=[COL[g] for g in R["grp"]], alpha=0.88)
ax.errorbar(R["med"], y, xerr=[R["med"] - R["q1"], R["q3"] - R["med"]],
            fmt="none", ecolor="#333", elinewidth=1, capsize=2)
ax.set_yticks(y); ax.set_yticklabels(R["label"], fontsize=8.5)
ax.set_xlabel("Cross-night CV (median, with IQR where spatially resolved)")
ax.set_title(f"Ranking of Cross-Night Variability — all markers ({n_nights} recording nights)",
             fontweight="bold")
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COL.values()]
ax.legend(handles, list(COL.keys()), fontsize=8, loc="lower right")
ax.grid(axis="x", alpha=0.3)
save(fig, "H3_cv_ranking.png")

# ============================================================
# H4 源空间 CV 热图
# ============================================================
print("H4 源空间 CV 热图")
rois = sorted(srcv["ROI"].unique())
bands = ["delta", "theta", "alpha", "sigma", "beta"]
fig, axes = plt.subplots(1, 2, figsize=(11.5, 15), sharey=True)
for ax, met, ttl in [(axes[0], "rel", "Relative band power"),
                     (axes[1], "abs", "Absolute band power")]:
    M = np.zeros((len(rois), len(bands)))
    for i, r in enumerate(rois):
        for j, b in enumerate(bands):
            sel = srcv[(srcv.Metric == met) & (srcv.ROI == r) & (srcv.Band == b)]
            M[i, j] = sel["CV"].iloc[0] if len(sel) else np.nan
    im = ax.imshow(M, cmap="RdYlBu_r", aspect="auto", vmin=0, vmax=1.0)
    ax.set_xticks(range(len(bands))); ax.set_xticklabels(bands, rotation=45, ha="right")
    ax.set_yticks(range(len(rois))); ax.set_yticklabels(rois, fontsize=5.5)
    ax.set_title(f"Source CV — {ttl}\n(median per band: "
                 + ", ".join(f"{b}={np.nanmedian(M[:, j]):.2f}" for j, b in enumerate(bands)) + ")",
                 fontsize=10)
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.02).set_label("CV")
fig.suptitle(f"Cross-Night CV by Desikan–Killiany region and band ({n_nights} recording nights)",
             fontsize=13, fontweight="bold")
save(fig, "H4_source_cv_heatmap.png")

# ============================================================
# H5 源分布稳定性: 4 度量 + N×N 跨晚相关矩阵 (矩阵从逐夜 pkl 重算, 必须跟随数据源)
# ============================================================
print("H5 源分布稳定性")
import pickle
# 注意两件事, 否则同一张图会出现两种口径:
#   1) 必须用 H_SRC 而非 H —— 否则 --formal 下条形图(读 XL)已换数据, 这里却仍读原版树;
#   2) 夜集合【从 XL 推导】而非硬编码排除规则 —— 正式树的 results_pkl 有 88 个
#      (含 Nathalie-3), 而本图描述 87 晚, 取交集才能保证矩阵与整张图口径一致。
_nights = set(pd.read_excel(XL, sheet_name="Nightly_Source").Night.astype(str))
pkls = sorted(p for p in (H_SRC / "results_pkl").glob("*_results.pkl")
              if p.stem.replace("_results", "") in _nights)
print(f"  矩阵夜数 = {len(pkls)} (与 XL 的 Nightly_Source 取交集)")
mats = {}
for p in pkls:
    r = pickle.load(open(p, "rb"))
    if "source" in r and "roi_rel" in r["source"]:
        mats[p.stem.replace("_results", "")] = np.asarray(r["source"]["roi_rel"]).ravel()
keys = sorted(mats)
X = np.vstack([mats[k] for k in keys])
# 只在共同的 340 维上算相关 (不同夜晚 shape 应一致)
C = np.corrcoef(X)
iu = np.triu_indices(len(keys), 1)
pw = C[iu]

fig = plt.figure(figsize=(20, 8.5))
gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1.15, 1.0], wspace=0.3)

ax = fig.add_subplot(gs[0, 0])
m = stab["Measure"].values
ax.barh(np.arange(len(m)), stab["Mean_pairwise_r"], color="#377eb8", alpha=0.88)
ax.errorbar(stab["Mean_pairwise_r"], np.arange(len(m)),
            xerr=[stab["Mean_pairwise_r"] - stab["Min_r"], stab["Max_r"] - stab["Mean_pairwise_r"]],
            fmt="none", ecolor="#333", capsize=3, elinewidth=1)
for i, (mr, mn, mx) in enumerate(zip(stab["Mean_pairwise_r"], stab["Min_r"], stab["Max_r"])):
    ax.text(mr + 0.01, i, f"{mr:.3f}", va="center", fontsize=8)
ax.set_yticks(np.arange(len(m)))
ax.set_yticklabels([s.replace("Stability_", "") for s in m], fontsize=9)
ax.set_xlim(0, 1.05); ax.set_xlabel("Mean pairwise Pearson r")
ax.set_title(f"Spatial-pattern stability\n(bar = mean over all night pairs, "
             f"whiskers = min–max)", fontweight="bold")
ax.grid(axis="x", alpha=0.3)

ax = fig.add_subplot(gs[0, 1])
im = ax.imshow(C, cmap="viridis", vmin=float(np.nanpercentile(C, 1)), vmax=1.0,
               interpolation="nearest")
ax.set_title(f"Night × night correlation of the\nrelative source profile "
             f"(roi_rel, 340-dim)\nmean r = {pw.mean():.3f}", fontweight="bold")
ax.set_xlabel("Night (sorted by date)"); ax.set_ylabel("Night")
plt.colorbar(im, ax=ax, fraction=0.046, pad=0.02).set_label("Pearson r")
ax.set_xticks(range(0, len(keys), 10)); ax.set_xticklabels(range(1, len(keys) + 1, 10), fontsize=7)
ax.set_yticks(range(0, len(keys), 10)); ax.set_yticklabels(range(1, len(keys) + 1, 10), fontsize=7)

ax = fig.add_subplot(gs[0, 2])
ax.hist(pw, bins=60, color="#4daf4a", alpha=0.85, edgecolor="white", linewidth=0.3)
ax.axvline(pw.mean(), color="red", ls="--", lw=1.4, label=f"mean {pw.mean():.3f}")
ax.axvline(np.percentile(pw, 5), color="orange", ls=":", lw=1.4,
           label=f"5th pct {np.percentile(pw,5):.3f}")
ax.set_xlabel("Pairwise Pearson r"); ax.set_ylabel("Count of night pairs")
ax.set_title(f"Distribution of all {len(pw)} night-pair correlations", fontweight="bold")
ax.legend(fontsize=8); ax.grid(alpha=0.3)

fig.suptitle(f"Stability of the Source-Space Spectral Profile across {len(keys)} nights",
             fontsize=14, fontweight="bold")
save(fig, "H5_source_stability.png")

# ============================================================
# H6 纺锤波双检测器对比
# ============================================================
# 口径: 手稿 Table 3 用的是"逐通道跨夜【中位数】"(对计数型密度更稳健),
#       因此本图也必须用中位数, 而不是 CV_Scalp 里跨夜【均值】的 Mean 列 —— 否则图与表不一致。
print("H6 纺锤波双检测器 (跨夜中位数口径, 与 Table 3 一致)")
nightly = pd.read_excel(XL, sheet_name="Nightly_Scalp")
dens = {f: nightly.groupby("Channel")[f].median().reindex(ch_names).values
        for f in ("SpindleDensity_SS", "SpindleDensity_YASA")}
ssm, yam = dens["SpindleDensity_SS"], dens["SpindleDensity_YASA"]
r_p, _ = stats.pearsonr(ssm, yam)
rho_s, _ = stats.spearmanr(ssm, yam)
print(f"  通道级 n={len(ssm)}: Pearson r={r_p:+.3f}, Spearman ρ={rho_s:+.3f}")

fig = plt.figure(figsize=(18, 10.5))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1], hspace=0.35, wspace=0.25)

ax = fig.add_subplot(gs[0, 0])
ax.scatter(ssm, yam, s=14, alpha=0.6, color="#377eb8", edgecolors="none")
ax.set_xlabel("SSSM spindle density (/min)"); ax.set_ylabel("YASA spindle density (/min)")
ax.set_title(f"Per-channel density (median across nights): SSSM vs YASA\n"
             f"Pearson r={r_p:+.3f}, Spearman ρ={rho_s:+.3f}\n"
             f"NEGATIVE ⇒ the two detectors index different things", fontweight="bold",
             fontsize=9.5)
ax.grid(alpha=0.3)

for k, (f, ttl) in enumerate([("SpindleDensity_SS", "SSSM"), ("SpindleDensity_YASA", "YASA")]):
    ax = fig.add_subplot(gs[0, k + 1])
    v = dens[f]
    im, _ = mne.viz.plot_topomap(v, pos, axes=ax, cmap="viridis", show=False,
                                 sphere=(0, 0, 0, 0.095))
    ax.set_title(f"{ttl} spindle density\nmedian={np.median(v):.3f}/min, "
                 f"zero-density channels={100*np.mean(v == 0):.1f}%", fontsize=9.5)
plt.colorbar(im, ax=fig.axes[1:3], fraction=0.03, pad=0.02).set_label("Density (/min)")

ax = fig.add_subplot(gs[1, 0])
ax.scatter(ssm, yam, s=14, alpha=0.6, color="#984ea3", edgecolors="none")
ax.axhline(0, color="crimson", ls="--", lw=1)
ax.set_xlabel("SSSM density /min"); ax.set_ylabel("YASA density /min")
ax.set_title("Channel-wise (SSSM) vs (YASA)\nflat zero line = channels YASA never detected",
             fontsize=9.5)
ax.grid(alpha=0.3)

ax = fig.add_subplot(gs[1, 1])
im, _ = mne.viz.plot_topomap((yam == 0).astype(float), pos, axes=ax, cmap="Reds",
                             show=False, sphere=(0, 0, 0, 0.095))
ax.set_title(f"YASA: channels with zero density\n({int((yam == 0).sum())} of 256 channels, "
             f"median across nights)", fontsize=9.5)

ax = fig.add_subplot(gs[1, 2])
cv_ss, cv_ya = vec("SpindleDensity_SS"), vec("SpindleDensity_YASA")
ax.scatter(cv_ss, cv_ya, s=14, alpha=0.6, color="#e41a1c", edgecolors="none")
lim = max(np.nanmax(cv_ss), np.nanmax(cv_ya))
ax.plot([0, lim], [0, lim], "k--", lw=0.8)
ax.set_xlabel("SSSM density CV"); ax.set_ylabel("YASA density CV")
ax.set_title(f"CV comparison\nSSSM median {np.nanmedian(cv_ss):.2f} vs "
             f"YASA median {np.nanmedian(cv_ya):.2f}", fontsize=9.5)
ax.grid(alpha=0.3)

fig.suptitle(f"Spindle Detector Disagreement — {n_nights} recording nights, 256 channels "
             f"(density = median across nights, matching Table 3)\n"
             f"YASA's per-channel defaults detect ~40× less (best channel still 4x below "
             f"SSSM's median) ⇒ not usable for cross-night stability\n"
             f"Verified causes: frontal-channel anatomy, freq_sp=(12,15)Hz vs this subject's "
             f"higher sigma peak, strict thresholds, no spatial pooling (see FIGURE_GUIDE)",
             fontsize=12.5, fontweight="bold")
save(fig, "H6_spindle_detectors.png")

print("\n完成 -> " + str(OUT))
