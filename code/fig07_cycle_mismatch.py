# ============================================================
# 修改记录 2026-11-27
#   原文件: make_aperiodic_mismatch_figure.py
#   改动: 1) 相对路径 (../data, ../fig)
#         2) 数据源 features_pkl_2 -> ../data/pkl/features_pkl_3
#         3) 中间结果目录 results/aperiodic -> ../data/aperiodic
# ============================================================
#!/usr/bin/env python
# coding: utf-8
"""
诊断图 F10 —— classical 与 fractal 差别最大的夜晚(按 F7 形式, 加寻峰诊断要素)
================================================================================
目的: 用户的怀疑 —— 斜率上的【寻峰算法】可能有系统性问题。本图把差异最大的夜画出来,
      并显式给出 ±0.9 z 门限(看哪些极值被门限挡掉)与每夜的 n_band / n_classical / Δ。

判据: 差异 = |n_classical - n_band|, 其中
      n_band    = 带限(40-150 min)后按 |z|>0.9 峰-谷-峰 检出的周期数
      n_classical = YASA 分期派生的经典周期数(cycles.csv)
规格: 同 F1/F7-F9(180 mm / Arial / TrueType 嵌入 / 0 重叠 / 四边距自检 / 600dpi)
"""
import glob
import os
import pickle
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from scipy.signal import butter, sosfiltfilt, find_peaks

from pathlib import Path
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
DATA = _PAPER / "data"
FIG = _PAPER / "fig"
R = str(_PAPER)
AP = str(DATA / "aperiodic")
OUT = str(FIG)
PDIR = str(DATA / "pkl" / "features_pkl_3")
os.makedirs(OUT, exist_ok=True)

EPOCH_S, RUN, SMOOTH_W, Z_THR, BAND = 30.0, 10, 40, 0.9, (40.0, 150.0)
PROM = 0.6              # ★峰突出度门限(与主分析一致; 替代绝对 |z|>0.9 的稳健判据)★
WAKE_LIKE = ("WAKE", "ART", "UNS")
# ★排除拼接夜★ 段间真实空档+空隙填清醒, 会造出人工周期边界
STITCHED = (27, 34, 95)
SCOL = {"WAKE": "#bdbdbd", "N1": "#a6cee3", "N2": "#1f78b4", "N3": "#08306b", "REM": "#e31a1c"}
SORD = ["WAKE", "N1", "N2", "N3", "REM"]
TOPN = 10               # 差别最大的 N 晚(按 |Δ| 降序)

plt.rcParams.update({"font.family": "Arial", "font.size": 7, "axes.linewidth": 0.6,
                     "pdf.fonttype": 42, "ps.fonttype": 42,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "xtick.major.size": 1.8, "ytick.major.size": 1.8})

fails = []
def ck(l, ok, ex=""):
    print(f"  {'OK  ' if ok else 'FAIL'} {l}" + (f"   [{ex}]" if ex else ""), flush=True)
    if not ok:
        fails.append(l)

def save(fig, name):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    texts = []
    for ax in fig.axes:
        texts += list(ax.texts) + [ax.title, ax.xaxis.label, ax.yaxis.label]
        if ax.get_legend() is not None:
            texts += list(ax.get_legend().get_texts())
    texts += list(fig.texts)
    for lg in fig.legends:                     # ★图级图例同样纳入查重(此前为盲区)★
        texts += list(lg.get_texts())
    boxes = []
    for t in texts:
        s = t.get_text().strip()
        if not s or not t.get_visible():
            continue
        bb = t.get_window_extent(renderer=rend)
        if bb.width > 0 and bb.height > 0:
            boxes.append((s[:22], bb))
    ov = [(a[0], b[0]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if a[1].overlaps(b[1])]
    tmp = os.path.join(OUT, "_t.png")
    fig.savefig(tmp, dpi=200)
    im = matplotlib.image.imread(tmp)
    g = im[..., :3].mean(axis=2) * 255
    nz = np.argwhere(g < 245)
    h, w = g.shape
    top, bot = int(nz[:, 0].min()), int(h - 1 - nz[:, 0].max())
    lef, rig = int(nz[:, 1].min()), int(w - 1 - nz[:, 1].max())
    mm = lambda p: p / 200 * 25.4
    os.remove(tmp)
    fig.savefig(os.path.join(OUT, f"{name}.pdf"))
    fig.savefig(os.path.join(OUT, f"{name}.png"), dpi=600)
    plt.close(fig)
    ck(f"{name}: 文本无重叠({len(boxes)} 个)", not ov, f"{ov[:2]}")
    ck(f"{name}: 四边距 >0.5 mm (上{mm(top):.2f} 下{mm(bot):.2f} 左{mm(lef):.2f} 右{mm(rig):.2f})",
       min(top, bot, lef, rig) / 200 * 25.4 > 0.5)
    ck(f"{name}: PNG 宽 = 180 mm @600dpi",
       abs(matplotlib.image.imread(os.path.join(OUT, f"{name}.png")).shape[1] / 600 * 25.4 - 180) < 0.4)

# ─────────── 载入一夜(含多段拼接与睡中口径) ───────────
def load_night(night):
    # ★精确匹配★ 旧写法 "features_night{night}*.pkl" 是【前缀匹配】, night=1 会把
    #   night10/11/.../100/101 一并抓进来 -> 拼成 99 小时的假夜(本次诊断即因此暴露)
    ps = sorted(glob.glob(os.path.join(PDIR, f"features_night{night}.pkl"))
                + glob.glob(os.path.join(PDIR, f"features_night{night}_*.pkl")))
    S, ST, DT = [], [], []
    for p in ps:
        with open(p, "rb") as f:
            D = pickle.load(f)
        s = np.asarray(D["aperiodic"]["slope_per_epoch"], float).ravel()
        if np.isnan(s).any():
            ok = np.isfinite(s)
            if ok.sum() > 10:
                s = np.interp(np.arange(len(s)), np.flatnonzero(ok), s[ok])
        raw = D["sleep_stages"]
        if isinstance(raw, dict):
            raw = raw["stages"]
        st = np.array([str(v).upper() for v in np.asarray(raw).ravel()])
        n = min(len(s), len(st))
        S.append(s[:n]); ST.append(st[:n]); DT.append(str(D.get("recording_date", "")))
    order = np.argsort(DT) if all(DT) else np.arange(len(ps))
    s = np.concatenate([S[i] for i in order]) if len(S) > 1 else S[0]
    st = np.concatenate([ST[i] for i in order]) if len(ST) > 1 else ST[0]
    nz = ~np.isin(st, WAKE_LIKE)
    run, on = 0, None
    for i, v in enumerate(nz):
        run = run + 1 if v else 0
        if run >= RUN:
            on = i - RUN + 1
            break
    if on is None:
        a, b = 0, len(st)
    else:
        ix = np.flatnonzero(nz[on:])
        a, b = on, (on + int(ix[-1]) + 1 if ix.size else len(st))
    return s[a:b], st[a:b]

def band_z(s):
    z = (s - s.mean()) / (s.std() or 1.0)
    z = np.convolve(z, np.ones(SMOOTH_W) / SMOOTH_W, mode="same")
    fs = 1.0 / EPOCH_S
    lo, hi = 1.0 / (BAND[1] * 60), 1.0 / (BAND[0] * 60)
    sos = butter(2, [lo / (fs / 2), hi / (fs / 2)], btype="band", output="sos")
    zf = sosfiltfilt(sos, z)
    return (zf - zf.mean()) / (zf.std() or 1.0)

def cycles_of(z, prom=PROM):
    """★突出度判据(主口径)★: 峰/谷由 prominence 判定(相对该夜自身振幅), 峰>0;
    绝对 |z|>0.9 的原文口径仅在图中以虚线示意作对照, 不再用于计数。"""
    pk, _ = find_peaks(z, prominence=prom, height=0.0)
    tr, _ = find_peaks(-z, prominence=prom, height=0.0)
    out = []
    for i in range(len(pk) - 1):
        a, b = int(pk[i]), int(pk[i + 1])
        mid = tr[(tr > a) & (tr < b)]
        if mid.size:
            out.append((a, int(mid[np.argmin(z[mid])]), b))
    return out, pk, tr

# ─────────── 逐夜计算 n_band 与 n_classical ───────────
cyc = pd.read_csv(os.path.join(AP, "cycles.csv"))
ncl = cyc[cyc.kind == "classical"].groupby("night").size()
pn = pd.read_csv(os.path.join(AP, "per_night.csv"))
rows = []
print(f"  ★拼接夜 {STITCHED}: 逐夜统计时跳过(与主分析口径一致)★")
for night in sorted(pn.night):
    if int(night) in STITCHED:
        continue
    s, st = load_night(int(night))
    if len(s) < 400:
        continue
    fc, pk, tr = cycles_of(band_z(s))
    rows.append({"night": int(night), "n_band": len(fc),
                 "n_classical": int(ncl.get(night, 0)),
                 "n_peak": len(pk), "n_trough": len(tr), "n_epoch": len(s)})
D = pd.DataFrame(rows)
D["delta"] = D.n_classical - D.n_band
D["abs_delta"] = D.delta.abs()
print("  Δ = n_classical − n_band 的分布:")
print(f"    n={len(D)} 夜 | 均值 {D.delta.mean():+.2f} 中位 {D.delta.median():+.1f} "
      f"| 范围 [{D.delta.min()}, {D.delta.max()}]")
print(f"    |Δ|>=3 的夜数: {int((D.abs_delta >= 3).sum())} | |Δ|>=2: {int((D.abs_delta >= 2).sum())}")
print("\n  差异最大的 8 夜:")
print(D.sort_values("abs_delta", ascending=False).head(8).to_string(index=False))
ck("★[0c] 拼接夜未进入本图统计★",
   int(D.night.isin(STITCHED).sum()) == 0 and all(n not in set(D.night) for n in STITCHED),
   f"命中 {int(D.night.isin(STITCHED).sum())} 个")
ck("★[0] Δ 分布已算出, 且存在明显差异夜★", len(D) >= 70 and D.abs_delta.max() >= 3,
   f"max|Δ|={D.abs_delta.max()}")

sel = D.sort_values("abs_delta", ascending=False).head(TOPN).reset_index(drop=True)
print(f"\n  选中差别最大的 {len(sel)} 夜(按 |Δ| 降序):")
print(sel[["night", "n_band", "n_classical", "n_peak", "n_trough", "n_epoch", "delta"]]
      .to_string(index=False))
print(f"  组成: Δ>0(漏检) {int((sel.delta > 0).sum())} 夜, Δ<0(多检) "
      f"{int((sel.delta < 0).sum())} 夜")
ck("★[0b] 每夜 epoch 数合理(<2000, 即未被前缀误拼)★",
   bool(D.n_epoch.max() < 2000), f"max n_epoch={int(D.n_epoch.max())}")

# ─────────── 出图 ───────────
# 每夜的物理尺寸与 3 夜版一致(约 47 mm/夜) -> 加夜数只增高, 不改变字号与留白比例
fig = plt.figure(figsize=(180 / 25.4, (3 + 47.2 * len(sel)) / 25.4))
gs = fig.add_gridspec(2 * len(sel), 1, height_ratios=[1, 3.1] * len(sel), hspace=0.62,
                      left=0.085, right=0.985, top=0.955, bottom=0.055)
cmap = ListedColormap([SCOL[k] for k in SORD])
norm = BoundaryNorm(np.arange(-0.5, 5.5, 1), cmap.N)
for r, row in enumerate(sel.itertuples()):
    s, st = load_night(int(row.night))
    z = band_z(s)
    fc, pk, tr = cycles_of(z)
    t = np.arange(len(s)) * EPOCH_S / 3600.0
    axh = fig.add_subplot(gs[2 * r, 0])
    codes = np.array([SORD.index(x) if x in SORD else 0 for x in st], float)
    axh.pcolormesh(np.append(t, t[-1] + EPOCH_S / 3600.0), [0, 1], codes[None, :],
                   cmap=cmap, norm=norm, shading="flat")
    axh.set_yticks([]); axh.set_ylabel("Stage", fontsize=6.5)
    axh.set_xlim(0, t[-1] + EPOCH_S / 3600.0)
    axh.set_title(f"Night {int(row.night)}   n_band(prom≥{PROM}) = {len(fc)}   "
                  f"n_classical = {int(row.n_classical)}   Δ = {int(row.delta):+d}",
                  fontsize=7, loc="left")
    axs = fig.add_subplot(gs[2 * r + 1, 0])
    axs.plot(t, z, lw=0.9, color="#0072B2", zorder=3)
    axs.axhline(Z_THR, ls="--", lw=0.7, color="0.35", zorder=1)
    axs.axhline(-Z_THR, ls="--", lw=0.7, color="0.35", zorder=1)
    axs.text(t[-1], Z_THR + 0.06, r"$|z|=0.9$ (paper's absolute criterion, for reference only)",
             fontsize=6, color="0.3", ha="right", va="bottom")
    axs.plot(t[pk], z[pk], "v", ms=3.6, color="darkorange", zorder=5)
    axs.plot(t[tr], z[tr], "^", ms=3.6, color="darkorange", zorder=5)
    for (a1, _m, b1) in fc:
        axs.hlines(-2.62, t[a1], t[b1], color="0.3", lw=1.4, zorder=4)
    axs.set_ylim(-2.95, 2.7)
    axs.set_ylabel("z(slope)", fontsize=6.5)
    axs.set_xlim(0, t[-1] + EPOCH_S / 3600.0)
    axs.set_xlabel("Time from sleep onset (h)", fontsize=7)
fig.text(0.085, 0.975, f"F10  Diagnostic: the {len(sel)} nights with the largest "
                       f"classical-vs-fractal cycle-count difference", fontsize=7.5,
         fontweight="bold")
# ★分期色条图例★(放在图底部, 与 y 轴色带对应)
handles = [Patch(facecolor=SCOL[k], edgecolor="0.3", lw=0.4, label=k) for k in SORD]
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.006), ncol=5,
           frameon=False, fontsize=6.5, handlelength=1.0, columnspacing=1.3,
           handletextpad=0.4)
save(fig, "F10_cycle_mismatch_diagnostic")

# 关键诊断量: 门限挡掉了多少极值
tot_pk = int(D.n_peak.sum()); tot_tr = int(D.n_trough.sum())
print(f"\n  [诊断] 全夜合计: 过门限峰 {tot_pk} 个, 谷 {tot_tr} 个 "
      f"→ 交替后成周期 {int(D.n_band.sum())} 个")
print(f"  [诊断] 门限 |z|>0.9 下'多检'夜数(n_band 远大于 classical): "
      f"{int((D.delta <= -3).sum())} | '漏检'夜数(delta>=3): {int((D.delta >= 3).sum())}")
ck("★[1] 诊断量已量化(峰/谷/周期数与两种错法夜数)★", tot_pk > 0 and tot_tr > 0,
   f"峰{tot_pk} 谷{tot_tr}")
D.to_csv(os.path.join(AP, "band_vs_classical_counts.csv"), index=False, encoding="utf-8-sig")
print(f"  已写 {AP}\\band_vs_classical_counts.csv")
print()
print("=" * 80)
print("PASS" if not fails else f"FAIL ({len(fails)}): {fails}")
sys.exit(1 if fails else 0)
