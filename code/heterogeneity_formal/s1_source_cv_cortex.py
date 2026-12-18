#!/usr/bin/env python
# coding: utf-8
"""
源空间脑区地形图（带脑区轮廓）v2
================================================================
输入: data/part2_heterogeneity_87nights.xlsx  -> CV_Source (68 ROI x 5 bands x rel/abs)
      data/fsaverage/fsaverage                 -> 表面 + aparc 分区

输出:
  fig/heterogeneity_formal/S1_source_cv_cortex_lateral.png/.pdf
  fig/heterogeneity_formal/S1_source_cv_cortex_medial.png/.pdf

实现:
  - 依赖 nibabel 读表面/annot (本机无 pyvista；mne 导入过慢，绕过)
  - 正交投影 + 背面剔除 -> 侧/内侧视图
  - tripcolor 分区着色 + LineCollection 描分区边界
  - 左右半球分置两侧; 共享 LogNorm 色条
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib.collections import LineCollection
from matplotlib.colors import LogNorm
from nibabel.freesurfer.io import read_geometry, read_annot

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
FIG = _PAPER / "fig" / "heterogeneity_formal"
FIG.mkdir(parents=True, exist_ok=True)
XL = DATA / "part2_heterogeneity_87nights.xlsx"
FS = DATA / "fsaverage" / "fsaverage"

SURF = "inflated"
DEBUG = "--debug" in sys.argv

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
})

BANDS = ["delta", "theta", "alpha", "sigma", "beta"]

# ============================================================
# 1. 数据
# ============================================================
srcv = pd.read_excel(XL, sheet_name="CV_Source")
CV = {(m, b, r): v for m, b, r, v in
      zip(srcv["Metric"], srcv["Band"], srcv["ROI"], srcv["CV"])}
all_cv = np.array([v for v in CV.values() if np.isfinite(v)])
VMIN = max(float(np.percentile(all_cv, 1)), 0.02)
VMAX = float(np.percentile(all_cv, 99))


# ============================================================
# 2. 表面 + 分区
# ============================================================
def load_hemi(hemi):
    v, f = read_geometry(str(FS / "surf" / f"{hemi}.{SURF}"))
    lab, ctab, names = read_annot(str(FS / "label" / f"{hemi}.aparc.annot"))
    names = [n.decode() if isinstance(n, bytes) else n for n in names]
    return v, f, lab, names


def vertex_values(lab, names, hemi, metric, band):
    lut = np.full(len(names), np.nan)
    for i, n in enumerate(names):
        if n in ("unknown", "corpuscallosum"):
            continue
        lut[i] = CV.get((metric, band, f"{n}-{hemi}"), np.nan)
    vals = np.full(lab.shape, np.nan)
    ok = (lab >= 0) & (lab < len(lut))
    vals[ok] = lut[lab[ok]]
    return vals


def border_segments(v2d, faces, lab):
    e = np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    e.sort(axis=1)
    e = e[lab[e[:, 0]] != lab[e[:, 1]]]
    e = np.unique(e, axis=0)
    return np.stack([v2d[e[:, 0]], v2d[e[:, 1]]], axis=1)


CACHE = {h: load_hemi(h) for h in ("lh", "rh")}


def hemi_pieces(hemi, metric, band, view):
    """返回该半球在指定视图下的 2D 三角面、面值、边界线段 (u 未平移)"""
    v, f, lab, names = CACHE[hemi]
    vals = vertex_values(lab, names, hemi, metric, band)

    p0, p1, p2 = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(p1 - p0, p2 - p0)
    fn /= (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)

    # 外侧表面朝向: lh 指向 -x, rh 指向 +x
    outward = -1.0 if hemi == "lh" else 1.0
    vd = np.array([outward, 0.0, 0.0]) if view == "lateral" else np.array([-outward, 0.0, 0.0])
    keep = fn @ vd > 0.0
    fk = f[keep]

    # 2D: u = 前后(y), v = 上下(z); 保证前后方向符合惯例
    if view == "lateral":
        flip = -1.0 if hemi == "lh" else 1.0   # lh: 前在左; rh: 前在右
    else:
        flip = 1.0 if hemi == "lh" else -1.0   # 内侧: lh 前在右; rh 前在左
    v2d = np.column_stack([flip * v[:, 1], v[:, 2]])

    fv = vals[fk]                                    # (nf,3)
    fvals = np.full(len(fk), np.nan)
    cnt = np.sum(np.isfinite(fv), axis=1)
    good = cnt > 0
    fvals[good] = np.nansum(fv[good], axis=1) / cnt[good]

    return v2d, fk, fvals, border_segments(v2d, fk, lab)


def _draw_one(sub, hemi, metric, band, view, cmap, norm, lw):
    v2d, fk, fvals, segs = hemi_pieces(hemi, metric, band, view)
    colors = cmap(norm(fvals))
    colors[~np.isfinite(fvals)] = (0.86, 0.86, 0.86, 1.0)
    tri = mtri.Triangulation(v2d[:, 0], v2d[:, 1], fk)
    sub.tripcolor(tri, facecolors=np.arange(len(fk)),
                  cmap=matplotlib.colors.ListedColormap(colors),
                  edgecolors="none", shading="flat", rasterized=True)
    sub.add_collection(LineCollection(segs, colors="#333333", linewidths=lw,
                                      alpha=0.9, rasterized=True))
    sub.set_aspect("equal")
    sub.axis("off")


def draw_pair(ax, metric, band, view, cmap, norm, lw=0.22):
    """左半球画左 inset, 右半球画右 inset (各自独立坐标, 避免同轴叠加问题)"""
    ax.axis("off")
    left = ax.inset_axes([0.0, 0.0, 0.5, 1.0])
    right = ax.inset_axes([0.5, 0.0, 0.5, 1.0])
    _draw_one(left, "lh", metric, band, view, cmap, norm, lw)
    _draw_one(right, "rh", metric, band, view, cmap, norm, lw)
    left.text(0.5, -0.04, "L", transform=left.transAxes, ha="center", va="top",
              fontsize=7, color="#555")
    right.text(0.5, -0.04, "R", transform=right.transAxes, ha="center", va="top",
               fontsize=7, color="#555")


norm = LogNorm(vmin=VMIN, vmax=VMAX)
cmap = plt.get_cmap("RdYlBu_r")


# ============================================================
# 3. 出图
# ============================================================
def make_figure(view, out_name, lw=0.22):
    nrow = len(BANDS)
    fig, axes = plt.subplots(nrow, 2, figsize=(7.0, 1.42 * nrow + 1.3), squeeze=False)
    titles = ["Relative band power", "Absolute band power"]
    metrics = ["rel", "abs"]
    for r, band in enumerate(BANDS):
        for c in (0, 1):
            ax = axes[r][c]
            t1 = time.time()
            draw_pair(ax, metrics[c], band, view, cmap, norm, lw=lw)
            if r == 0:
                ax.set_title(titles[c], fontsize=11, fontweight="bold", pad=4)
            print(f"  [{view}] {band}/{metrics[c]}: {time.time()-t1:.1f}s")

    fig.subplots_adjust(left=0.10, right=0.90, top=0.90, bottom=0.02,
                        wspace=0.02, hspace=0.02)

    # 行标签: band 名 + 该 band 的 median CV (rel/abs 各自)
    for r, band in enumerate(BANDS):
        bb = axes[r][0].get_position()
        ymid = (bb.y0 + bb.y1) / 2
        med_rel = np.nanmedian([CV[("rel", band, roi)] for roi in
                                srcv.loc[(srcv.Metric == "rel") & (srcv.Band == band), "ROI"]])
        med_abs = np.nanmedian([CV[("abs", band, roi)] for roi in
                                srcv.loc[(srcv.Metric == "abs") & (srcv.Band == band), "ROI"]])
        fig.text(0.055, ymid, band.capitalize(), fontsize=11, fontweight="bold",
                 ha="right", va="center")
        fig.text(0.055, ymid - 0.028, f"rel {med_rel:.2f} | abs {med_abs:.2f}",
                 fontsize=7, color="#666", ha="right", va="center")

    sm = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
    cax = fig.add_axes([0.925, 0.25, 0.011, 0.50])
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label("Cross-night CV (log colour scale)", fontsize=9)
    fig.suptitle(f"Source-Space Cross-Night CV — Desikan–Killiany parcels\n"
                 f"{view.capitalize()} view (inflated fsaverage), 87 nights; "
                 f"grey = medial wall / unlabelled", fontsize=12, fontweight="bold", y=0.975)
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"{out_name}.{ext}", dpi=600, facecolor="white")
    plt.close(fig)
    print(f"  saved {out_name}.png/.pdf")


if DEBUG:
    fig, ax = plt.subplots(figsize=(4, 3))
    t1 = time.time()
    draw_pair(ax, "rel", "sigma", "lateral", cmap, norm)
    fig.savefig(FIG / "S1_debug.png", dpi=200, facecolor="white", bbox_inches="tight")
    print(f"debug: {time.time()-t1:.1f}s")
else:
    make_figure("lateral", "S1_source_cv_cortex_lateral")
    make_figure("medial", "S1_source_cv_cortex_medial")
