#!/usr/bin/env python
# coding: utf-8
"""
H4 源空间 CV 热图 —— 发表级 v3
================================================
修改要求 (v2 → v3):
  [1] rel / abs 两面板共享同一色阶 (取并集的 1st–99th pct)
  [2] 去掉所有分隔线 (深色 + 浅灰)
  [3] Left / Right 标签不再重合 (上半区=Left, 下半区=Right)
  [4] 子图标题只留 "Relative band power" / "Absolute band power"

用法:
  python h4_source_cv_publication.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
FIG = _PAPER / "fig" / "heterogeneity_formal"
FIG.mkdir(parents=True, exist_ok=True)
XL = DATA / "part2_heterogeneity_87nights.xlsx"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.12,
})

# ============================================================
# 1. 数据加载
# ============================================================
srcv = pd.read_excel(XL, sheet_name="CV_Source")
summary = pd.read_excel(XL, sheet_name="Summary")
n_nights = int(summary["N_nights"].iloc[0])

rois = sorted(srcv["ROI"].unique())   # 68 entries, lh/rh 成对
bands = ["delta", "theta", "alpha", "sigma", "beta"]

def build_matrix(metric):
    M = np.full((len(rois), len(bands)), np.nan)
    for i, roi in enumerate(rois):
        mask = (srcv["ROI"] == roi) & (srcv["Metric"] == metric)
        for j, b in enumerate(bands):
            sel = srcv.loc[mask & (srcv["Band"] == b), "CV"]
            if len(sel):
                M[i, j] = sel.values[0]
    return M

M_rel = build_matrix("rel")
M_abs = build_matrix("abs")

# 共享色阶: 取 rel + abs 合并的 1st 和 99th pct
lo_all, hi_all = np.nanpercentile(np.concatenate([M_rel.ravel(), M_abs.ravel()]), [1, 99])

# ============================================================
# 2. 绘图
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(12, 19), sharey=True)
cmap = "RdYlBu_r"

def draw_heatmap(ax, M, panel_title):
    im = ax.imshow(M, cmap=cmap, aspect="auto",
                   vmin=lo_all, vmax=hi_all, interpolation="nearest")

    # x 轴
    ax.set_xticks(range(len(bands)))
    ax.set_xticklabels([b.capitalize() for b in bands], fontsize=11)

    # y 轴: ROI 名 + 颜色编码半球 (lh=蓝, rh=红)
    roi_labels = []
    roi_colors = []
    for r in rois:
        base = r.replace("-lh", "").replace("-rh", "")
        roi_labels.append(base)
        roi_colors.append("#2166ac" if r.endswith("-lh") else "#b2182b")
    ax.set_yticks(range(len(rois)))
    ax.set_yticklabels(roi_labels, fontsize=6)
    for tick, col in zip(ax.get_yticklabels(), roi_colors):
        tick.set_color(col)
    ax.tick_params(axis="y", pad=2, length=0)

    # cell 数值标注
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            if np.isnan(v):
                continue
            brightness = (v - lo_all) / max(hi_all - lo_all, 1e-6)
            text_color = "white" if (brightness < 0.28 or brightness > 0.72) else "black"
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    fontsize=4.8, color=text_color)

    # 去掉所有 spine
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_frame_on(False)

    # 简洁标题
    ax.set_title(panel_title, fontsize=11, fontweight="bold", pad=10)

    return im

im = draw_heatmap(axes[0], M_rel, "Relative band power")
draw_heatmap(axes[1], M_abs, "Absolute band power")

# colorbar: 共享一个色阶
cbar_ax = fig.add_axes([0.32, 0.035, 0.36, 0.015])
cb = fig.colorbar(im, cax=cbar_ax, orientation="horizontal")
cb.set_label("Cross-night CV", fontsize=9)
cb.ax.tick_params(labelsize=7)

# suptitle
fig.suptitle(
    f"Cross-Night CV of Source Band Power — Desikan–Killiany 68 regions  "
    f"({n_nights} recording nights)",
    fontsize=13, fontweight="bold", y=0.995
)

# Left / Right 半球标签: 上半区 = Left (蓝), 下半区 = Right (红)
mid_y = len(rois) / 2.0
fig.text(0.01, 0.755, "Left", rotation=90, ha="center", va="center",
         fontsize=11, fontweight="bold", color="#2166ac")
fig.text(0.01, 0.245, "Right", rotation=90, ha="center", va="center",
         fontsize=11, fontweight="bold", color="#b2182b")

# ============================================================
# 3. 导出
# ============================================================
out_pdf = FIG / "H4_source_cv_heatmap_pub.pdf"
out_png = FIG / "H4_source_cv_heatmap_pub.png"
fig.savefig(out_pdf, dpi=600, bbox_inches="tight", facecolor="white")
fig.savefig(out_png, dpi=600, bbox_inches="tight", facecolor="white")
plt.close(fig)

print(f"Saved PDF : {out_pdf}")
print(f"Saved PNG : {out_png}")
print(f"Shared colorbar range (1st–99th pct): {lo_all:.3f} – {hi_all:.3f}")
