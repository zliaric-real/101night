# ============================================================
# 修改记录 2026-11-27
#   原文件: visualize_cv_cumulative.py
#   改动: 1) 输入数据改为相对路径 ../data（pkl: data/pkl/features_pkl_3）
#         2) 输出图片改为 ../fig
#         3) 数据源由 features_pkl_2(21 keys) 改为 features_pkl_3(41 keys)
# ============================================================
#   备注: --psd-fixed 开关已移除
#!/usr/bin/env python
# coding: utf-8
"""
CV 累积收敛分析 (单通道指标)
================================================================
方法变更说明
------------
旧方法: 从全部夜晚中【多次随机抽样】若干晚 -> 算 CV -> 汇总 CV 的均值与标准差。
        问题: CV 已是间接指标(去量纲后的变异性), 再对它做二阶汇总过于间接,
              且结果依赖随机种子与重采样次数。

新方法: 确定性累积。对每个指标, 从第 2 晚开始, 每次【按录音日期顺序增加一晚】,
        在 [第1晚 .. 第k晚] 这个窗口上计算一次 CV:

            CV_k = | SD(x_1..x_k, ddof=1) / mean(x_1..x_k) |,   k = 2 .. N

        于是每个指标得到 N-1 个 CV 值, 构成一个"数据簇", 反映
        「样本量增加时 CV 如何收敛」。

图示: y 轴 = 各指标依次排开, x 轴 = CV, 每个指标一条水平数据簇。
      点按 k 着色 -> 同时可见收敛轨迹; 竖线 = 该指标收敛后的 CV(核 k=N)。

注意(诚实声明): 这些点是【嵌套窗口】的结果, 相邻点高度相关,
      并非独立样本 —— 因此不应据此做显著性检验, 它的用途是描述收敛过程。

输出: results/single_channel/11_cv_cumulative_convergence.png
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from single_channel_data import ROOT, load_nights, WAVE_COLORS

warnings.filterwarnings("ignore")

# 数据源: data/pkl/features_pkl_3（41 keys，含 EOG）
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
DATA = _PAPER / "data"
PDIR = DATA / "pkl" / "features_pkl_3"
SUF = ""
SRC_TXT = "original psd (unfiltered, 0-Nyquist normalisation)"

OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 12, "axes.titlesize": 12,
    "legend.fontsize": 8, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def cumulative_cv(y):
    """返回 (k数组, CV数组): 对 x[:k] 依次计算 CV, k = 2..N"""
    y = np.asarray(y, dtype=float)
    n = len(y)
    ks = np.arange(2, n + 1)
    cvs = np.empty(len(ks))
    for i, k in enumerate(ks):
        w = y[:k]
        mu = np.mean(w)
        cvs[i] = abs(np.std(w, ddof=1) / mu) if mu != 0 else np.nan
    return ks, cvs


def stabilise_k(ks, cvs, tol=0.05, need=10):
    """第一个 k: 此后所有 CV 都在最终值的 ±tol 内 (且至少剩余 need 个点)"""
    final = cvs[-1]
    if not np.isfinite(final) or final == 0:
        return None
    for i in range(len(ks)):
        if len(ks) - i < need:
            break
        if np.all(np.abs(cvs[i:] - final) <= tol * abs(final)):
            return int(ks[i])
    return None


# ============================================================
# 1. 数据
# ============================================================
print("=" * 74)
print("1. 加载单通道指标")
print("=" * 74)
df, _ = load_nights(pkl_dir=PDIR, verbose=True)
N = len(df)
print(f"  用于累积分析的夜晚数 N = {N}  ->  每个指标 {N-1} 个 CV 值")

METRICS = [
    ("total_hours", "Recording duration (h)", "#95a5a6"),
    ("sleep_hours", "Sleep duration (h)", "#3498db"),
    ("efficiency", "Sleep efficiency (%)", "#2c3e50"),
    ("W_pct", "Wake (%)", "#fc8d62"),
    ("N1_pct", "N1 (%)", "#66c2a5"),
    ("N2_pct", "N2 (%)", "#8da0cb"),
    ("N3_pct", "N3 (%)", "#a6d854"),
    ("R_pct", "REM (%)", "#e78ac3"),
    ("wave_Spindle", "Spindle count", WAVE_COLORS["Spindle"]),
    ("wave_Slow wave", "Slow-wave count", WAVE_COLORS["Slow wave"]),
    ("wave_K-complex", "K-complex count", WAVE_COLORS["K-complex"]),
    ("wave_Sawtooth", "Sawtooth count", WAVE_COLORS["Sawtooth"]),
    ("wave_Vertex Sharp", "Vertex Sharp count", WAVE_COLORS["Vertex Sharp"]),
    ("wave_Arousal", "Arousal count", WAVE_COLORS["Arousal"]),
]

recs = []
for col, label, colr in METRICS:
    ks, cvs = cumulative_cv(df[col].values)
    recs.append({"col": col, "label": label, "color": colr, "ks": ks, "cvs": cvs,
                 "final": cvs[-1], "median": np.nanmedian(cvs),
                 "kstab": stabilise_k(ks, cvs)})
R = pd.DataFrame(recs).sort_values("final").reset_index(drop=True)

print(f"\n{'metric':24s} {'CV(k=2)':>9s} {'CV(final)':>10s} {'CV median':>10s} {'收敛k':>7s}")
print("-" * 66)
for r in R.itertuples():
    st = f"{r.kstab}" if r.kstab else "未收敛"
    print(f"{r.label:24s} {r.cvs[0]:9.3f} {r.final:10.3f} {r.median:10.3f} {st:>7s}")

# ============================================================
# 2. 主图: 每个指标一条水平数据簇
# ============================================================
print("\n2. 绘图")
fig, ax = plt.subplots(figsize=(15, 10))

YJ = 0.22                     # 竖直抖动幅度
rng = np.random.default_rng(0)
cmap = plt.get_cmap("viridis")
kmin, kmax = 2, N

# 先算 x 范围 (此前把标签写在 xlim 确定之前, 会导致位置错乱)
allv = np.concatenate([r.cvs for r in R.itertuples()])
xlo, xhi = float(np.nanmin(allv)), float(np.nanmax(allv))
pad = 0.06 * (xhi - xlo)
ax.set_xlim(xlo - pad, xhi + pad * 3.2)      # 右侧留白给数值标注

for yi, r in enumerate(R.itertuples()):
    jit = rng.uniform(-YJ, YJ, len(r.ks))
    sc = ax.scatter(r.cvs, yi + jit, c=r.ks, cmap=cmap, vmin=kmin, vmax=kmax,
                    s=16, alpha=0.75, edgecolors="none", zorder=3)
    ax.plot([r.median, r.median], [yi - 0.34, yi + 0.34], color="#333",
            lw=1.6, zorder=4, solid_capstyle="butt")
    ax.plot([r.final, r.final], [yi - 0.34, yi + 0.34], color="crimson",
            lw=2.0, zorder=5, solid_capstyle="butt")
    ax.text(r.final, yi + 0.40, f"{r.final:.2f}", color="crimson", fontsize=8,
            ha="center", va="bottom", zorder=6)

ax.set_yticks(range(len(R)))
ax.set_yticklabels(R["label"], fontsize=10)
ax.set_ylim(-0.8, len(R) - 0.2)
ax.set_xlabel("Cross-night coefficient of variation  CV = |σ/μ|", fontsize=12)
ax.set_title(f"Cumulative CV Convergence — single-channel markers\n"
             f"each feature starts at 2 nights then gains one night at a time "
             f"(nested windows, k = 2…{N}); each row is one data cluster\n"
             f"source: {SRC_TXT}",
             fontweight="bold")
ax.grid(axis="x", alpha=0.28, lw=0.5)
ax.axvline(1.0, color="gray", ls=":", lw=0.9, alpha=0.6)
ax.text(1.0, len(R) - 0.35, " CV = 1", fontsize=7, color="gray", va="top")

cb = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.015)
cb.set_label(f"Nights included in the cumulative window (k = 2…{N})")

leg = [Line2D([0], [0], color="crimson", lw=2, label="CV at k = N (all nights)"),
       Line2D([0], [0], color="#333", lw=1.6, label="median of the CV trajectory"),
       Line2D([0], [0], marker="o", color="w", markerfacecolor="#440154",
              markersize=7, label="early window (k small)"),
       Line2D([0], [0], marker="o", color="w", markerfacecolor="#fde725",
              markersize=7, label="late window (k large, converged)")]
ax.legend(handles=leg, loc="lower right", framealpha=0.95)

fig.tight_layout()
p = OUT / f"11_cv_cumulative_convergence{SUF}.png"
fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"  [saved] {p.name}")

# ============================================================
# 3. 导出轨迹表
# ============================================================
rows = []
for r in R.itertuples():
    for k, c in zip(r.ks, r.cvs):
        rows.append({"metric": r.col, "label": r.label, "k_nights": int(k), "CV": float(c)})
csv = OUT / f"cv_cumulative_trajectories{SUF}.csv"
pd.DataFrame(rows).to_csv(csv, index=False, encoding="utf-8-sig")
print(f"  [saved] {csv.name}  ({len(rows)} 行)")
print("\n完成 -> " + str(OUT))
