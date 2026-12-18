# ============================================================
# 修改记录 2026-11-27
#   原文件: visualize_periodicity.py
#   改动: 1) 输入数据改为相对路径 ../data（pkl: data/pkl/features_pkl_3）
#         2) 输出图片改为 ../fig
#         3) 数据源由 features_pkl_2(21 keys) 改为 features_pkl_3(41 keys)
# ============================================================
#   备注: --psd-fixed 开关已移除（pkl_3 的 psd 为未归一化版）
#!/usr/bin/env python
# coding: utf-8
"""
跨晚周期性分析
================================================================
对每个单通道指标做四栏分析:

  (1) 时间序列   : 原始点 + 7 夜晚滚动均值 + 线性趋势
  (2) 自相关 ACF : 按夜晚序号 (等间隔假设), ±1.96/√N 置信带
  (3) Lomb-Scargle (去线性趋势): 不等距采样直接上, 不插值; 附 FAP=0.05 阈值
  (4) Lomb-Scargle (仅去均值)  : 对照, 显示有多少"周期"其实来自单调漂移

为什么这样做:
  * 数据是 86 晚 / 100 天, 平均间隔 1.16 天 —— 不等距, 因此用
    Lomb-Scargle 而非 FFT, 且不做任何插值 (raw data preferred)
  * 先前的 256 导分析发现 delta/beta/SW 存在显著单调漂移
    (ρ=-0.41/+0.38/-0.35)。漂移会在功率谱低频堆积成假峰,
    故必须给出"去趋势 vs 不去趋势"的对照, 否则无法区分
    "真周期"与"单次趋势"。

显著性: 归一化 Lomb-Scargle 的虚警概率
    FAP(z) = 1 - (1 - z)^((N-3)/2)
  令 FAP=0.05 解得阈值 z* = 1 - 0.95^(2/(N-3))。

输出: results/single_channel/0{7,8,9}_*.png + periodicity_results.csv
"""
import warnings
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import lombscargle, detrend

from single_channel_data import (ROOT, load_nights, STAGE_ORDER, STAGE_FULL,
                                 WAVES_PLOT, WAVE_COLORS)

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
FAP_P = 0.05

plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 11, "axes.titlesize": 11,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def save(fig, name):
    p = OUT / (name.replace(".png", f"{SUF}.png") if SUF else name)
    fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [saved] {p.name}")
    return p


def ls_fap_threshold(n: int, span_days: float, f_max: float, f_min: float,
                     p: float = FAP_P) -> tuple:
    """归一化 Lomb-Scargle 在 FAP=p 处的功率阈值 (含独立频率数校正)

    单频概率:  P_single(z) = (1 - z)^((N-3)/2)
    带宽校正:  FAP(z) ≈ M · P_single(z),  M ≈ (t_span)·(f_max - f_min)  为独立频率数
    令 FAP = p  =>  z* = 1 - (p/M)^(2/(N-3))

    注: 若省略 M 校正, N=86 时会得到 z*=0.0012 —— 过于宽松,
        几乎所有谱峰都会被判为"显著"。故必须做此校正。
    """
    M = max(1.0, span_days * (f_max - f_min))
    return 1.0 - (p / M) ** (2.0 / max(n - 3, 1)), M


def lomb(t_days: np.ndarray, y: np.ndarray, periods: np.ndarray):
    """返回 (归一化功率, 峰值周期列表[(period, power)])"""
    yz = y - y.mean()
    sd = yz.std(ddof=0)
    if sd < 1e-12:
        return np.zeros_like(periods), []
    pgram = lombscargle(t_days, yz / sd, 2 * np.pi / periods, normalize=True)
    peaks = []
    for i in range(1, len(pgram) - 1):
        if pgram[i] > pgram[i - 1] and pgram[i] >= pgram[i + 1]:
            peaks.append((float(periods[i]), float(pgram[i])))
    return pgram, sorted(peaks, key=lambda x: -x[1])


def acf_by_index(y: np.ndarray, max_lag: int):
    """★标准 ACF★: 分子用滞后积和, 分母用【全序列】平方和 —— 不是两段子序列之间的 corrcoef。

    旧实现 `np.corrcoef(yz[:n-lag], yz[lag:])` 会分别标准化两段子序列, 于是:
      * 两段各自的均值差被"抹掉", 但方差异被放大 -> lag 越大偏差越大 (脚本取到 25/86);
      * 长 lag 时样本极少, 估计极不稳定。
    ── 口径声明 ──
    本函数接收的应是【线性去趋势后】的序列(调用处为 detrend(y))。报告中该数值必须标注为
    "ACF of the detrended series", 不能与"原始序列的跨夜记忆"混为一谈。
    注意(实测, 200 次实现, N=86 合成数据):
      * 对【趋势平稳】序列(线性趋势+噪声), 直线去趋势对 lag-1 的净影响很小
        (均值约 -0.03 ~ -0.01), 但**逐次实现散布可达 ±0.3** —— 单次实现值不可用作论断;
      * 对【随机游走】式序列, 去一条直线后 lag-1 仍**强正**(均值约 +0.86, 范围 +0.62 ~ +0.96)。
    故该数值只能作为"去趋势后序列"的描述, 不得据此反推原序列的记忆性。
    """
    yz = y - y.mean()
    n = len(yz)
    out = np.zeros(max_lag + 1)
    denom = float(np.sum(yz ** 2))
    if denom <= 1e-15:
        return out
    for lag in range(max_lag + 1):
        if n - lag > 2:
            out[lag] = float(np.sum(yz[:n - lag] * yz[lag:]) / denom)
    return out


# ============================================================
# 1. 数据
# ============================================================
print("=" * 72)
print("1. 加载单通道数据")
print("=" * 72)
df, night_data = load_nights(pkl_dir=PDIR)
N = len(df)
SPAN = float(df["t_days"].max())
PERIODS = np.linspace(2.5, SPAN / 3.0, 600)      # 最少 3 个完整周期
dt_span = float(df["t_days"].max())
t_days = df["t_days"].values.astype(float)
print(f"  样本 {N} 晚, 跨度 {SPAN:.0f} 天, 平均间隔 {SPAN/max(N-1,1):.2f} 天")
print(f"  搜索周期 {PERIODS.min():.1f} ~ {PERIODS.max():.1f} 天 "
      f"(Nyquist≈{2*SPAN/max(N-1,1):.1f} 天)")
FMAX, FMIN = 1.0 / PERIODS.min(), 1.0 / PERIODS.max()
ZCRIT, M_INDEP = ls_fap_threshold(N, SPAN, FMAX, FMIN)
print(f"  独立频率数 M≈{M_INDEP:.0f}; FAP=0.05 阈值 (N={N}): z* = {ZCRIT:.4f}")
print(f"  [对照] 不做 M 校正的单频阈值仅 {1-(1-FAP_P)**(2/(N-3)):.4f} (过宽, 未采用)")

# ============================================================
# 2. 指标定义
# ============================================================
ARCH = [
    ("total_hours", "Recording duration (h)", "#95a5a6"),
    ("sleep_hours", "Sleep duration (h)", "#3498db"),
    ("efficiency",  "Sleep efficiency (%)", "#2c3e50"),
    ("W_pct", "Wake (%)", "#fc8d62"),
    ("N1_pct", "N1 (%)", "#66c2a5"),
    ("N2_pct", "N2 (%)", "#8da0cb"),
    ("N3_pct", "N3 (%)", "#a6d854"),
    ("R_pct", "REM (%)", "#e78ac3"),
]
WAVES_M = [(f"wave_{w}", f"{w} count", WAVE_COLORS[w]) for w in WAVES_PLOT]


def panel(fig, gs, row, col_name, ylabel, color, x, t, y, results, group):
    """画一行四栏"""
    y = np.asarray(y, dtype=float)
    trend = np.polyval(np.polyfit(x, y, 1), x)
    slope = np.polyfit(x, y, 1)[0]

    # (1) 时序
    ax1 = fig.add_subplot(gs[row, 0])
    ax1.plot(x, y, "-", color=color, lw=0.5, alpha=0.35)
    ax1.scatter(x, y, c=color, s=9, zorder=5, edgecolors="white", linewidth=0.3)
    ax1.plot(x, pd.Series(y).rolling(7, center=True, min_periods=1).mean(),
             "k-", lw=1.6, alpha=0.9, label="7-night MA")
    ax1.plot(x, trend, "--", color="crimson", lw=1.0, alpha=0.7,
             label=f"linear ({slope:+.3g}/night)")
    ax1.set_ylabel(ylabel, fontsize=9)
    ax1.set_title(col_name.replace("_", " ").title(), fontsize=10, fontweight="bold")
    ax1.legend(fontsize=6, loc="best")
    ax1.grid(alpha=0.2, lw=0.4)

    # (2) ACF (按夜晚序号)
    ax2 = fig.add_subplot(gs[row, 1])
    max_lag = min(25, N // 3)
    a = acf_by_index(detrend(y), max_lag)
    ax2.vlines(range(max_lag + 1), 0, a, color=color, lw=1.4, alpha=0.85)
    ax2.axhline(0, color="gray", lw=0.5)
    conf = 1.96 / np.sqrt(N)
    # ★用【色带】表示白噪声置信带, 避免与第 1 栏的红色趋势虚线同形同色而致误解★
    ax2.axhspan(-conf, conf, color="#9ecae1", alpha=0.35, lw=0,
                zorder=0, label=f"±1.96/√N = ±{conf:.2f}")
    ax2.set_xlabel("Lag (nights)", fontsize=7)
    ax2.set_title("ACF (detrended)", fontsize=9)
    ax2.set_xlim(0, max_lag); ax2.grid(alpha=0.2, lw=0.4)
    ax2.legend(fontsize=6, loc="upper right", frameon=False, handlelength=1.0,
               borderpad=0.15, labelspacing=0.2)

    # (3) Lomb-Scargle (去趋势)
    ax3 = fig.add_subplot(gs[row, 2])
    pg, pk = lomb(t, detrend(y), PERIODS)
    ax3.plot(PERIODS, pg, "-", color=color, lw=1.3, label="Lomb-Scargle")
    # ★FAP 阈值改【黑色虚线】+ 图例; 不再把 'FAP=0.05' 写在曲线下方★
    ax3.axhline(ZCRIT, color="black", ls="--", lw=0.8, alpha=0.85,
                label=f"FAP=0.05 (z*={ZCRIT:.3f})")
    sig = [(p, v) for p, v in pk if v >= ZCRIT]
    for i, (p, _v) in enumerate(sig[:2]):
        ax3.axvline(p, color="blue", ls=":", lw=0.9,
                    label=f"peak {p:.1f} d" if i == 0 else None)
    ax3.set_xlabel("Period (days)", fontsize=7)
    ax3.set_title("Lomb-Scargle (detrended)", fontsize=9)
    ax3.set_xlim(PERIODS[0], PERIODS[-1]); ax3.grid(alpha=0.2, lw=0.4)
    ax3.legend(fontsize=6, loc="upper right", frameon=False, handlelength=1.2,
               borderpad=0.15, labelspacing=0.2)

    # (4) Lomb-Scargle (仅去均值, 保留漂移)
    ax4 = fig.add_subplot(gs[row, 3])
    pg2, pk2 = lomb(t, y, PERIODS)
    # ★实线颜色与第 3 栏保持一致(该指标自身的颜色), 不再用灰★
    ax4.plot(PERIODS, pg2, "-", color=color, lw=1.3, label="Lomb-Scargle")
    ax4.axhline(ZCRIT, color="black", ls="--", lw=0.8, alpha=0.85,
                label=f"FAP=0.05 (z*={ZCRIT:.3f})")
    # ★峰值竖线只在【超过 FAP 阈值】时画; 不再每个指标都画★
    if pk2 and pk2[0][1] >= ZCRIT:
        p2 = pk2[0][0]
        ax4.axvline(p2, color="orange", ls=":", lw=0.9, label=f"peak {p2:.1f} d")
    ax4.set_xlabel("Period (days)", fontsize=7)
    ax4.set_title("LS (mean-removed only)", fontsize=9)
    ax4.set_xlim(PERIODS[0], PERIODS[-1]); ax4.grid(alpha=0.2, lw=0.4)
    ax4.legend(fontsize=6, loc="upper right", frameon=False, handlelength=1.2,
               borderpad=0.15, labelspacing=0.2)

    results.append({
        "group": group, "metric": col_name, "ylabel": ylabel,
        "mean": float(y.mean()), "sd": float(y.std(ddof=1)),
        "cv": float(y.std(ddof=1) / y.mean()) if abs(y.mean()) > 1e-12 else np.nan,
        "trend_per_night": float(slope),
        "trend_r": float(np.corrcoef(x, y)[0, 1]),
        "ls_detrended_peak_d": float(pk[0][0]) if pk else np.nan,
        "ls_detrended_peak_power": float(pk[0][1]) if pk else np.nan,
        "ls_detrended_significant": bool(pk and pk[0][1] >= ZCRIT),
        "ls_raw_peak_d": float(pk2[0][0]) if pk2 else np.nan,
        "ls_raw_peak_power": float(pk2[0][1]) if pk2 else np.nan,
        # ★口径: 该 lag-1 来自【线性去趋势后】的序列(去趋势会诱导伪负相关), 见 acf_by_index 说明★
        "acf_lag1": float(a[1]) if len(a) > 1 else np.nan,
        "acf_scope": "detrended series (linear trend removed)",
    })


# ============================================================
# 3. 架构指标图
# ============================================================
print("\n2. 周期性分析")
results = []
x = df["night_index"].values.astype(float)

fig = plt.figure(figsize=(26, 2.9 * len(ARCH)))
gs = fig.add_gridspec(len(ARCH), 4, hspace=0.62, wspace=0.30)
for r, (col, ylab, color) in enumerate(ARCH):
    panel(fig, gs, r, col, ylab, color, x, t_days, df[col].values, results, "architecture")
fig.suptitle(f"Sleep Architecture Periodicity — {N} nights over {SPAN:.0f} days "
             f"(unevenly sampled, no interpolation)\n"
             f"col1 raw+7-night MA+linear trend | col2 ACF | "
             f"col3 Lomb-Scargle detrended | col4 Lomb-Scargle mean-removed only "
             f"(FAP=0.05, z*={ZCRIT:.3f})",
             fontsize=13, fontweight="bold", y=1.0)
save(fig, "07_periodicity_architecture.png")

# ============================================================
# 4. 特征波指标图
# ============================================================
fig = plt.figure(figsize=(26, 2.9 * len(WAVES_M)))
gs = fig.add_gridspec(len(WAVES_M), 4, hspace=0.62, wspace=0.30)
for r, (col, ylab, color) in enumerate(WAVES_M):
    panel(fig, gs, r, col, ylab, color, x, t_days, df[col].values, results, "feature_wave")
fig.suptitle(f"SSSM Feature-Wave Periodicity — {N} nights over {SPAN:.0f} days "
             f"(corrected class mapping; no interpolation)\n"
             f"col3 = detrended (tests true periodicity) vs col4 = mean-removed only "
             f"(drift inflates LF power)",
             fontsize=13, fontweight="bold", y=1.0)
save(fig, "08_periodicity_feature_waves.png")

res = pd.DataFrame(results)

# ============================================================
# 5. 汇总图: CV + 主导周期
# ============================================================
fig, axes = plt.subplots(1, 3, figsize=(22, 6.5))

for ax, grp, ttl in [(axes[0], "architecture", "Architecture"),
                     (axes[1], "feature_wave", "Feature waves")]:
    s = res[res["group"] == grp].sort_values("cv")
    y = np.arange(len(s))
    ax.barh(y, s["cv"], color="#8da0cb", alpha=0.85)
    ax.set_yticks(y); ax.set_yticklabels(s["ylabel"], fontsize=9)
    ax.set_xlabel("Cross-night CV")
    ax.set_title(f"{ttl}: night-to-night variability", fontweight="bold")
    ax.grid(axis="x", alpha=0.3)
    for yi, (v, r2) in enumerate(zip(s["cv"], s["trend_r"])):
        ax.text(v + 0.01, yi, f"r_trend={r2:+.2f}", fontsize=7, va="center",
                color="crimson" if abs(r2) > 0.5 else "#666")
    ax.set_xlim(0, s["cv"].max() * 1.35)

ax = axes[2]
s = res.sort_values("ls_detrended_peak_power", ascending=False).head(14)
y = np.arange(len(s))
cols = ["#e41a1c" if sig else "#bbbbbb" for sig in s["ls_detrended_significant"]]
ax.barh(y, s["ls_detrended_peak_power"], color=cols, alpha=0.9)
ax.axvline(ZCRIT, color="red", ls="--", lw=1.2, label=f"FAP=0.05 (z*={ZCRIT:.3f})")
ax.set_yticks(y); ax.set_yticklabels([f"{m}  ({d:.1f}d)" if np.isfinite(d) else m
                                      for m, d in zip(s["ylabel"], s["ls_detrended_peak_d"])],
                                     fontsize=8)
ax.set_xlabel("Lomb-Scargle peak power (detrended)")
ax.set_title("Strongest periodicity per metric\n(red = significant, period shown)", fontweight="bold")
ax.legend(fontsize=8); ax.grid(axis="x", alpha=0.3)

fig.suptitle("Cross-Night Variability and Periodicity Summary", fontsize=14, fontweight="bold")
fig.tight_layout()
save(fig, "09_periodicity_summary.png")

# ============================================================
# 6. 导出表
# ============================================================
csv = OUT / f"periodicity_results{SUF}.csv"
res.to_csv(csv, index=False, encoding="utf-8-sig")
print(f"  [saved] {csv.name}")

# ============================================================
# 6b. 「周期 × 指标」功率热图 —— 找周期最直观的视图
# ============================================================
allm = ARCH + WAVES_M
P_GRID = np.exp(np.linspace(np.log(2.5), np.log(SPAN / 3.0), 140))
power = np.zeros((len(allm), len(P_GRID)))
peak_d, peak_p = [], []
for i, (col, ylab, _c) in enumerate(allm):
    y = df[col].values.astype(float)
    z = detrend(y)
    z = (z - z.mean()) / (z.std() or 1.0)
    pg = lombscargle(t_days, z, 2 * np.pi / P_GRID, normalize=True)
    power[i] = pg
    j = int(np.argmax(pg))
    peak_d.append(P_GRID[j]); peak_p.append(pg[j])

YR = np.arange(len(allm))
fig, ax = plt.subplots(figsize=(17, 8.5))
im = ax.pcolormesh(P_GRID, YR, power, cmap="magma",
                   shading="nearest", vmin=0, vmax=float(power.max()))
for ref, lab in [(7.0, "1 week"), (14.8, "~semilunar"), (19.4, "N2 peak"), (29.5, "~synodic")]:
    if P_GRID[0] <= ref <= P_GRID[-1]:
        ax.axvline(ref, color="#66c2a5", ls=":", lw=1.0, alpha=0.8)
        ax.text(ref, len(allm) - 0.55, lab, color="#9ff0e2", fontsize=8,
                ha="center", va="top")
ax.scatter(peak_d, YR, marker="x", s=45, color="#00e5ff", linewidths=1.4,
           zorder=6, label="strongest peak")
sig_mask = np.array(peak_p) >= ZCRIT
ax.scatter(np.array(peak_d)[sig_mask], YR[sig_mask],
           marker="o", s=180, facecolors="none", edgecolors="red", linewidths=2,
           zorder=7, label=f"FAP<0.05 (z*={ZCRIT:.3f})")
ax.set_yticks(YR)
ax.set_yticklabels([l for _c, l, _col in allm], fontsize=9)
ax.set_xscale("log")
ax.set_xticks([2.5, 5, 7, 10, 14.8, 19.4, 25, 33])
ax.set_xticklabels(["2.5", "5", "7", "10", "14.8", "19.4", "25", "33"])
ax.set_xlabel("Period (days, log scale)")
ax.set_ylim(-0.5, len(allm) - 0.5)
ax.invert_yaxis()
ax.set_title(f"Lomb–Scargle Periodicity Power Across All Metrics — {N} nights / {SPAN:.0f} days "
             f"(linear detrended, no interpolation)\n"
             f"corrected class mapping; M≈{M_INDEP:.0f} independent frequencies, FAP=0.05 → z*={ZCRIT:.3f}",
             fontweight="bold")
cb = plt.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
cb.set_label("Normalized Lomb–Scargle power")
ax.legend(loc="lower right", fontsize=8, framealpha=0.9)
save(fig, "10_periodicity_heatmap.png")

print(f"\n  最强峰一览 (x = 最强峰, 红圈 = FAP<0.05):")
for (c, l, _col), d, pw in sorted(zip(allm, peak_d, peak_p), key=lambda z: -z[2])[:6]:
    mark = " ***" if pw >= ZCRIT else ""
    print(f"    {l:24s} {d:6.1f} d  power={pw:.3f}{mark}")

print("\n" + "=" * 72)
print("周期性结果汇总 (去趋势后 Lomb-Scargle)")
print("=" * 72)
print(f"{'metric':24s} {'CV':>6s} {'trend_r':>8s} {'peak_d':>7s} {'power':>7s} {'sig':>4s}")
print("-" * 72)
for _, r in res.sort_values("ls_detrended_peak_power", ascending=False).iterrows():
    print(f"{r['ylabel']:24s} {r['cv']:6.3f} {r['trend_r']:+8.3f} "
          f"{r['ls_detrended_peak_d']:7.1f} {r['ls_detrended_peak_power']:7.3f} "
          f"{'YES' if r['ls_detrended_significant'] else 'n.s.':>4s}")
print("\n完成 -> " + str(OUT))
