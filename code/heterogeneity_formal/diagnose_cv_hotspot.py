#!/usr/bin/env python
# coding: utf-8
# ============================================================
# 修改记录 2026-11-27
#   原文件: diagnose_cv_hotspot.py
#   改动: 1) ROOT 改为相对本文件 (code/heterogeneity_formal -> paper)
#         2) 汇总表改为 ../data/part2_heterogeneity_87nights.xlsx
#         3) 输出目录改为 ../fig/heterogeneity_formal
#         4) 电极坐标改用 MNE 标准 GSN-HydroCel-256 montage
#            （原先读 preprocessed/*_eeg.fif 的 info，该数据不在 data 中）
#   依赖: H5 的跨夜相关矩阵仍需 results_pkl/*_results.pkl（不在 data，见 README）
# ============================================================
"""
诊断图: 全脑功率 CV 地形图上的"头顶热点"是什么
================================================================
现象: CV 地形图上差异只集中在头顶几个电极。
假设: 那是 Nathalie-3 上被判死并插值的 3 个通道 (E132/E186/E196),
      单夜插值造成极端离群 -> CV 爆炸, 而非跨夜生物学波动。
验证: 画出 [含全部记录] vs [剔除 Nathalie-3] 的 CV 地形图对照。
输出: results/heterogeneity/CV_hotspot_diagnosis.png
"""
import re
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mne

ROOT = Path(r"E:\zhaochenhao\101night_analy\101night-master")
# --formal: 用正式树(拼接后 88 晚)作为"含 N3"的一侧, 与"排除 N3"(87 晚)对照。
# 默认: 用原版 92 条记录对照。两者输出到各自目录, 不互相覆盖。
FORMAL = "--formal" in sys.argv
_HERE2 = Path(__file__).resolve().parent
_PAPER2 = _HERE2.parent.parent
DATA2 = _PAPER2 / "data"
FIG2 = _PAPER2 / "fig"
if FORMAL:
    XLSX = DATA2 / "source_work" / "heterogeneity_results.xlsx"
    XLSX_WO = DATA2 / "part2_heterogeneity_87nights.xlsx"
    OUT = FIG2 / "heterogeneity_formal"
else:
    XLSX = ROOT / "heterogeneity" / "heterogeneity_results.xlsx"
    XLSX_WO = None                       # 默认版: 由脚本内部按夜名过滤
    OUT = ROOT / "results" / "heterogeneity"
OUT.mkdir(parents=True, exist_ok=True)
for _p in (XLSX, XLSX_WO):
    if _p is not None and not _p.exists():
        raise SystemExit(f"数据源不存在: {_p}")
BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
N3 = "Nathalie-3_"

nightly = pd.read_excel(XLSX, sheet_name="Nightly_Scalp")
# XLSX_WO (--formal) 本身已是排除 N3 后的表: 只读一次, 供 cv_maps 与夜数标签共用
nightly_wo = (pd.read_excel(XLSX_WO, sheet_name="Nightly_Scalp")
              if XLSX_WO is not None else None)
mon = mne.channels.make_standard_montage("GSN-HydroCel-256")
names = [n for n in mon.ch_names if re.fullmatch(r"E\d+", n)]
_ch = mon.get_positions()["ch_pos"]
_xy = np.array([[_ch[n][0], _ch[n][1]] for n in names], dtype=float) * 1000.0   # mm
_xy = _xy / np.percentile(np.linalg.norm(_xy, axis=1), 98)                      # 归一化到 ~1
POS = _xy
info = mne.create_info(names, 100.0, "eeg")
info.set_montage(mon, match_case=False, on_missing="ignore")

def cv_maps(drop_n3=False):
    """返回 {band: (256,) CV} 和 {band: 中位}"""
    if drop_n3 and nightly_wo is not None:
        df = nightly_wo                                            # 已是排除后的表
    else:
        df = nightly
        if drop_n3:
            df = df[~df.Night.astype(str).str.contains(N3, na=False)]
    out = {}
    for b in BANDS:
        w = df.pivot_table(index="Night", columns="Channel", values=f"Power_{b}",
                           aggfunc="median")
        c = (w.std(ddof=1) / w.mean()).abs()
        out[b] = c.reindex(names).values.astype(float)
    return out

full = cv_maps(False)
wo = cv_maps(True)

fig, axes = plt.subplots(2, 5, figsize=(21, 8.5))
# 行标签按实际夜数动态生成 (原版 92/91, 正式版 88/87), 避免图题与数据不符
_n_full = nightly.Night.nunique()
_n_wo = (_n_full - 1) if nightly_wo is None else nightly_wo.Night.nunique()
rows = [(f"All {_n_full} records", full), (f"Excluding {N3[:-1]} ({_n_wo} nights)", wo)]
for ri, (lab, mp) in enumerate(rows):
    for bi, b in enumerate(BANDS):
        ax = axes[ri, bi]
        v = mp[b]
        med = np.nanmedian(v)
        mne.viz.plot_topomap(v, POS, axes=ax, show=False, cmap="magma",
                             vlim=(np.nanpercentile(v, 1), np.nanpercentile(v, 99.5)),
                             image_interp="cubic", contours=0, sensors=True)
        ax.set_title(f"{b.upper()}\nmedian CV = {med:.3f}   max = {np.nanmax(v):.2f}",
                     fontsize=10)
    axes[ri, 0].text(-0.35, 0.5, lab, transform=axes[ri, 0].transAxes,
                     rotation=90, va="center", ha="center", fontsize=12,
                     fontweight="bold")
_top_max = max(float(np.nanmax(full[b])) for b in BANDS)
_bot_max = max(float(np.nanmax(wo[b])) for b in BANDS)
fig.suptitle("Cross-night CV topography of whole-brain band power: the \"vertex hotspot\" is an artefact\n"
             f"Top: all {_n_full} records (hotspot CV {_top_max:.1f}).\n"
             f"Bottom: excluding Nathalie-3, {_n_wo} nights (hotspot gone; max CV {_bot_max:.1f}).\n"
             "The three hotspot electrodes E132/E186/E196 are exactly the channels interpolated on Nathalie-3.",
             fontsize=13, fontweight="bold", y=0.99)
fig.tight_layout(rect=[0.02, 0.02, 1, 0.90])
p = OUT / "CV_hotspot_diagnosis.png"
fig.savefig(p, dpi=150, bbox_inches="tight")
print("✅", p)

# 数值汇总
print("\n%-7s %8s %8s %8s %8s" % ("band", "含N3中位", "含N3最大", "去N3中位", "去N3最大"))
for b in BANDS:
    print("%-7s %8.3f %8.2f %8.3f %8.2f" % (
        b, np.nanmedian(full[b]), np.nanmax(full[b]),
        np.nanmedian(wo[b]), np.nanmax(wo[b])))

# delta 频段: 热点通道一览
v = full["delta"]
order = np.argsort(-np.nan_to_num(v))[:6]
print("\ndelta CV Top-6 通道:")
for i in order:
    print("   %-6s CV=%6.2f  (去N3后 %.2f)" % (names[i], v[i], wo["delta"][i]))
thr = np.nanmax(wo["delta"])
print("\ndelta 中 CV>1 的通道数: 含N3=%d, 去N3=%d" % (
    int(np.nansum(v > 1)), int(np.nansum(wo["delta"] > 1))))
