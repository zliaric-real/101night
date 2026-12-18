# ============================================================
# 修改记录 2026-11-27
#   原文件: make_aperiodic_figures.py
#   改动: 1) 相对路径 (../data, ../fig)
#         2) 数据源 features_pkl_2 -> ../data/pkl/features_pkl_3
#         3) 中间结果目录 results/aperiodic -> ../data/aperiodic
# ============================================================
#!/usr/bin/env python
# coding: utf-8
"""
非周期(fractal)周期分析 —— 出版图 F7 / F8 / F9
================================================================================
数据源: results/aperiodic/{cycles,per_night,stage_slope}.csv (由 aperiodic_cycles_analysis.py 产出)
规格: 图宽 180 mm(双栏) / 字号 >=6.5 pt / Arial / 色盲安全 / PDF(矢量, TrueType 嵌入) + 600 dpi PNG
     ★内建自检★ 可见文本两两求交==0(只查我方放置的文本, 排除刻度标签) + 600dpi 实测四边距>0.5 mm

F7  逐夜示例: 带限(40-150 min)后的 z 斜率 + YASA hypnogram + 峰/谷 + 周期跨度(对标 Rosenblum Fig.1A)
F8  (A) 两类周期时长分布 (B) 逐夜均值散点(★我们独有: 同一人跨夜, 原文只在被试间做★)
F9  (A) 86 夜轨迹 + 漂移 rho (B) ★斜率按 YASA 分期(免分期验证)★
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pickle
import glob
from matplotlib.colors import ListedColormap, BoundaryNorm
from scipy import stats as ss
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

EPOCH_S, RUN, SMOOTH_W, BAND = 30.0, 10, 40, (40.0, 150.0)
WAKE_LIKE = ("WAKE", "ART", "UNS")
PROM = 0.6              # ★峰突出度门限(与主分析/ F10 一致; 替代绝对 |z|>0.9)★
SCOL = {"WAKE": "#bdbdbd", "N1": "#a6cee3", "N2": "#1f78b4", "N3": "#08306b", "REM": "#e31a1c"}
SORD = ["WAKE", "N1", "N2", "N3", "REM"]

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

# ───────────── 数据 ─────────────
cyc = pd.read_csv(os.path.join(AP, "cycles.csv"))
pn = pd.read_csv(os.path.join(AP, "per_night.csv"))
sg = pd.read_csv(os.path.join(AP, "stage_slope.csv"))
ck("[0] 三个产物 CSV 均读到", len(cyc) > 400 and len(pn) >= 80 and len(sg) > 300,
   f"{len(cyc)} 周期 / {len(pn)} 夜 / {len(sg)} 夜×分期")

# ───────────── F7 逐夜示例(重算带限序列) ─────────────
def load_night(night):
    # ★精确匹配★ 前缀写法会把 night10/11/... 一并抓进来(见 F10 诊断中的 99 小时假夜)
    ps = sorted(glob.glob(os.path.join(PDIR, f"features_night{night}.pkl"))
                + glob.glob(os.path.join(PDIR, f"features_night{night}_*.pkl")))
    S, ST, DT = [], [], []
    for p in ps:
        with open(p, "rb") as f:
            D = pickle.load(f)
        s = np.asarray(D["aperiodic"]["slope_per_epoch"], float).ravel()
        nm = int(np.isnan(s).sum())
        if nm:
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
    run = 0; on = None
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

def prep(s):
    """主口径：夜内 z 化 + 20 min 平滑（不再带通；带通仅作敏感性分析）"""
    z = (s - s.mean()) / (s.std() or 1.0)
    k = np.ones(SMOOTH_W) / SMOOTH_W
    return np.convolve(z, k, mode="same")

# 选两个示例夜: 经典周期最多的一夜 + 近中位的一夜
cand = pn.dropna(subset=["n_classical"]).sort_values("n_classical")
exA = int(cand.iloc[-1].night)
exB = int(cand.iloc[len(cand) // 2].night)
print(f"  示例夜: A=n{exA}(经典 {int(cand.iloc[-1].n_classical)} 个) "
      f"B=n{exB}(经典 {int(cand.iloc[len(cand)//2].n_classical)} 个)")

fig = plt.figure(figsize=(180 / 25.4, 104 / 25.4))
gs = fig.add_gridspec(4, 1, height_ratios=[1, 3.1, 1, 3.1], hspace=0.72,
                      left=0.075, right=0.985, top=0.93, bottom=0.095)
cmap = ListedColormap([SCOL[k] for k in SORD])
norm = BoundaryNorm(np.arange(-0.5, 5.5, 1), cmap.N)
for r, (night, lab) in enumerate(((exA, "A"), (exB, "B"))):
    s, st = load_night(night)
    z = prep(s)
    t = np.arange(len(s)) * EPOCH_S / 3600.0
    axh = fig.add_subplot(gs[2 * r, 0])
    codes = np.array([SORD.index(x) if x in SORD else 0 for x in st], float)
    axh.pcolormesh(np.append(t, t[-1] + EPOCH_S / 3600.0), [0, 1], codes[None, :],
                   cmap=cmap, norm=norm, shading="flat")
    axh.set_yticks([])
    axh.set_ylabel("Stage", fontsize=6.5)
    axh.set_xlim(0, t[-1] + EPOCH_S / 3600.0)
    if r == 0:
        axh.set_title(f"{lab}  Night {night}   YASA hypnogram (WAKE / N1 / N2 / N3 / REM)",
                      fontsize=7, loc="left")
    axs = fig.add_subplot(gs[2 * r + 1, 0])
    axs.plot(t, z, lw=0.9, color="#0072B2")
    pks, _ = find_peaks(z, prominence=PROM, height=0.0)     # ★突出度判据★
    trs, _ = find_peaks(-z, prominence=PROM, height=0.0)
    axs.plot(t[pks], z[pks], "v", ms=3.4, color="darkorange", zorder=5)
    axs.plot(t[trs], z[trs], "^", ms=3.4, color="darkorange", zorder=5)
    n_cy = 0
    for i in range(len(pks) - 1):
        a1, b1 = int(pks[i]), int(pks[i + 1])
        mid = trs[(trs > a1) & (trs < b1)]
        if mid.size:
            n_cy += 1
            axs.hlines(-2.55, t[a1], t[b1], color="0.35", lw=1.4)
    axs.set_ylim(-2.9, 2.6)
    axs.set_ylabel("z(slope)", fontsize=6.5)
    axs.set_xlim(0, t[-1] + EPOCH_S / 3600.0)
    if r == 0:
        axs.set_title(f"{lab}  z-scored aperiodic slope (20-min smoothing) — "
                      f"{n_cy} cycles detected", fontsize=7, loc="left")
    axs.set_xlabel("Time from sleep onset (h)", fontsize=7)
fig.text(0.075, 0.965, "F7  Fractal cycles in two example nights",
         fontsize=7.5, fontweight="bold")
save(fig, "F7_fractal_cycles_examples")

# ───────────── F8 分布 + 逐夜散点 ─────────────
f = cyc[cyc.kind == "fractal"]
c = cyc[cyc.kind == "classical"]
sub = pn.dropna(subset=["fractal_dur_mean", "classical_dur_mean"])
r_an = ss.spearmanr(sub.fractal_dur_mean, sub.classical_dur_mean)
fig = plt.figure(figsize=(180 / 25.4, 74 / 25.4))
axA = fig.add_axes([0.075, 0.19, 0.40, 0.70])
bins = np.arange(0, 240, 10)
axA.hist(f.dur_min.clip(0, 235), bins=bins, color="#0072B2", alpha=0.75, label="Fractal")
axA.hist(c.dur_min.clip(0, 235), bins=bins, color="#D55E00", alpha=0.55, label="Classical")
axA.axvline(f.dur_min.median(), color="#0072B2", ls="--", lw=0.9)
axA.axvline(c.dur_min.median(), color="#D55E00", ls="--", lw=0.9)
axA.text(f.dur_min.median() + 2, axA.get_ylim()[1] * 0.92, f"med {f.dur_min.median():.0f} min",
         fontsize=6.5, color="#0072B2")
axA.text(c.dur_min.median() + 2, axA.get_ylim()[1] * 0.80, f"med {c.dur_min.median():.0f} min",
         fontsize=6.5, color="#D55E00")
axA.set_xlabel("Cycle duration (min)", fontsize=7)
axA.set_ylabel("Number of cycles", fontsize=7)
axA.legend(frameon=False, fontsize=6.5, loc="upper right", handlelength=1.4,
           borderpad=0.15, labelspacing=0.2)
axA.set_title(f"A  Duration distributions (n = {len(f)} / {len(c)})", fontsize=7.5, loc="left")

axB = fig.add_axes([0.60, 0.19, 0.34, 0.70])
axB.scatter(sub.classical_dur_mean, sub.fractal_dur_mean, s=7, color="#009E73",
            edgecolors="none", alpha=0.85)
lim = [0, max(sub.classical_dur_mean.max(), sub.fractal_dur_mean.max()) * 1.12]
axB.plot(lim, lim, ls=":", color="0.5", lw=0.7)
axB.set_xlim(lim); axB.set_ylim(lim)
axB.set_xlabel("Classical cycle duration (min, night mean)", fontsize=7)
axB.set_ylabel("Fractal cycle duration (min, night mean)", fontsize=7)
axB.text(0.04, 0.94, f"Spearman r = {r_an.statistic:+.3f}\np = {r_an.pvalue:.2f}  (n = {len(sub)} nights)",
         transform=axB.transAxes, fontsize=6.5, va="top")
axB.set_title("B  Night-to-night association", fontsize=7.5, loc="left")
fig.text(0.075, 0.955, f"F8  Fractal vs classical sleep cycles (n = 1 participant, {len(pn)} nights)",
         fontsize=7.5, fontweight="bold")
save(fig, "F8_fractal_vs_classical")

# ───────────── F9 轨迹 + 分期箱线 ─────────────
x = sub.night.values.astype(float)
rho_f = ss.spearmanr(x, sub.fractal_dur_mean.values)
rho_c = ss.spearmanr(x, sub.classical_dur_mean.values)
fig = plt.figure(figsize=(180 / 25.4, 76 / 25.4))
axA = fig.add_axes([0.075, 0.19, 0.56, 0.69])
axA.plot(sub.night, sub.fractal_dur_mean, "-o", ms=1.9, lw=0.7, color="#0072B2",
         label=f"Fractal  (ρ = {rho_f.statistic:+.2f}, p = {rho_f.pvalue:.2f})")
axA.plot(sub.night, sub.classical_dur_mean, "-o", ms=1.9, lw=0.7, color="#D55E00",
         label=f"Classical  (ρ = {rho_c.statistic:+.2f}, p = {rho_c.pvalue:.2f})")
axA.set_xlabel("Night index (1–101)", fontsize=7)
axA.set_ylabel("Cycle duration (min, night mean)", fontsize=7)
axA.legend(frameon=False, fontsize=6.5, loc="upper left", handlelength=1.6,
           borderpad=0.15, labelspacing=0.25)
axA.set_title("A  Across the recording period", fontsize=7.5, loc="left")

axB = fig.add_axes([0.70, 0.19, 0.275, 0.69])
data = [sg.loc[sg.stage == k, "slope"].values for k in SORD]
bp = axB.boxplot(data, tick_labels=SORD, widths=0.6, patch_artist=True,
                 medianprops=dict(color="black", lw=0.9),
                 flierprops=dict(marker=".", ms=1.6, mec="0.6", mew=0.3))
for patch, k in zip(bp["boxes"], SORD):
    patch.set_facecolor(SCOL[k]); patch.set_alpha(0.85); patch.set_edgecolor("0.3")
    patch.set_linewidth(0.5)
for i, d in enumerate(data):
    axB.text(i + 1, np.median(d) + 0.09, f"{np.median(d):.2f}", ha="center", fontsize=6.2)
axB.set_ylabel("Median aperiodic slope", fontsize=7)
axB.tick_params(axis="x", labelsize=6.2)
axB.set_title("B  Slope by YASA stage", fontsize=7.5, loc="left")
fig.text(0.075, 0.955, "F9  Stability and staging-free staging information of the aperiodic slope",
         fontsize=7.5, fontweight="bold")
save(fig, "F9_aperiodic_stability_and_stages")

# ───────────── 数值自检(与 summary.json 一致, 不再硬编码) ─────────────
_sm_path = os.path.join(AP, "summary.json")
if os.path.exists(_sm_path):
    with open(_sm_path, encoding="utf-8") as _f:
        SM = json.load(_f)
    ck("[1] F8B 的 r 与 summary.json 一致",
       abs(r_an.statistic - SM["r_fractal_vs_classical"]) < 0.02,
       f"{r_an.statistic:+.3f} vs {SM['r_fractal_vs_classical']:+.3f}")
    ck("[2] F9A 的 fractal 漂移 rho 与 summary.json 一致",
       abs(rho_f.statistic - SM["drift_rho_fractal"]) < 0.02,
       f"{rho_f.statistic:+.3f} vs {SM['drift_rho_fractal']:+.3f}")
else:
    ck("[0] summary.json 存在", False, _sm_path)
md = sg.groupby("stage").slope.median().reindex(SORD)
ck("[3] 分期排序 N3>N2>WAKE>N1>REM 在图中呈现",
   md["N3"] > md["N2"] > md["WAKE"] > md["N1"] > md["REM"], dict(md.round(2)))
print()
print("=" * 80)
print("PASS" if not fails else f"FAIL ({len(fails)}): {fails}")
sys.exit(1 if fails else 0)
