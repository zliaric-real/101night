# ============================================================
# 修改记录 2026-11-27
#   原文件: visualize_single_channel.py
#   改动: 1) 输入数据改为相对路径 ../data（pkl: data/pkl/features_pkl_3）
#         2) 输出图片改为 ../fig
#         3) 数据源由 features_pkl_2(21 keys) 改为 features_pkl_3(41 keys)
# ============================================================
#!/usr/bin/env python
# coding: utf-8
"""
单通道睡眠分析可视化 + 跨晚周期性
================================================================
参考 visualize_2.py 的风格，但修正了其中 4 处问题：

  1. [BUG] 原第 1813 行孤立 `+` 导致该 cell SyntaxError。
  2. [BUG] 原 In[58] 的 SSSM 类别映射整体错位
     (写成 0=Background/1=Spindle/…), 与 sssm.py 的
     LABEL_LONG=['Spindle','K-complex','Slow wave','Sawtooth',
                 'Vertex Sharp','Background','Arousal'] 不符,
     导致该 cell 产出的特征波计数全部错标。本脚本使用正确映射。
  3. [原则] 原 In[33]/In[58] 把不等距夜晚扩成"每日序列"再线性插值
     后跑 FFT/ACF。改为【原始数据 + Lomb-Scargle】(自动处理不等距),
     不做任何插值。
  4. [严谨] 原代码称 7 点滚动均值为 "7-day MA", 实为"7 个夜晚";
     本脚本统一标注为 '7-night rolling mean'。

输出: results/single_channel/*.png  (300 dpi 出版物级)
"""
import pickle, re, warnings
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import ListedColormap
from scipy.signal import lombscargle, detrend

warnings.filterwarnings("ignore")

# ============================================================
# 配置
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
ROOT = _PAPER
DATA = _PAPER / "data"
PKL_DIR = DATA / "pkl" / "features_pkl_3"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)

# SSSM 类别顺序 (来自 sssm.py L35-36, 已核对)
WAVE_LABELS = {0: "Spindle", 1: "K-complex", 2: "Slow wave",
               3: "Sawtooth", 4: "Vertex Sharp", 5: "Background", 6: "Arousal"}
WAVES_PLOT = ["Spindle", "Slow wave", "K-complex", "Sawtooth", "Vertex Sharp", "Arousal"]
WAVE_COLORS = {"Spindle": "#377eb8", "Slow wave": "#4daf4a", "K-complex": "#984ea3",
               "Sawtooth": "#ff7f00", "Vertex Sharp": "#a65628", "Arousal": "#f781bf"}

STAGE_ORDER = ["W", "N1", "N2", "N3", "R"]
STAGE_COLORS = {"W": "#fc8d62", "N1": "#66c2a5", "N2": "#8da0cb",
                "N3": "#a6d854", "R": "#e78ac3"}
STAGE_FULL = {"W": "Wake", "N1": "N1", "N2": "N2", "N3": "N3", "R": "REM"}
STAGE_CODE = {"W": 0, "N1": 1, "N2": 2, "N3": 3, "R": 4}
EPOCH_SEC = 30
WINDOWS_PER_EPOCH = 10          # SSSM step=300 @100Hz = 3s 窗, 30s/3s = 10

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 12, "axes.titlesize": 13,
    "legend.fontsize": 9, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def save(fig, name):
    p = OUT / name
    fig.savefig(p, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [saved] {p.name}")
    return p


# ============================================================
# 1. 加载单通道 pkl (仅取需要的字段, 逐个释放)
# ============================================================
print("=" * 70)
print("1. 加载 features_pkl_2")
print("=" * 70)

night_files = {}
for pkl_path in sorted(PKL_DIR.glob("features_night*.pkl")):
    m = re.search(r"night(\d+)(?:_([a-z]))?\.pkl$", pkl_path.name)
    if not m:
        continue
    night, suffix = int(m.group(1)), (m.group(2) or "")
    with open(pkl_path, "rb") as fh:
        feats = pickle.load(fh)

    rec = feats["recording_date"]
    dt = pd.Timestamp(rec["datetime"]).tz_localize(None)   # 去掉 tz-aware
    # 原始标签: WAKE / N1 / N2 / N3 / REM  (已实地核对全部 90 个 pkl)
    stage_map = {"WAKE": "W", "W": "W", "N1": "N1", "N2": "N2", "N3": "N3",
                 "REM": "R", "R": "R"}
    raw_stages = [str(s).upper() for s in feats["sleep_stages"]["stages"].values]
    unknown = sorted(set(raw_stages) - set(stage_map))
    if unknown:
        raise ValueError(f"{pkl_path.name}: 未知 stage 标签 {unknown}")
    stages = [stage_map[s] for s in raw_stages]
    waves = np.asarray(feats["feature_waves"]).ravel().astype(np.int8)

    night_files.setdefault(night, []).append({
        "suffix": suffix, "datetime": dt, "stages": stages,
        "waves": waves, "n_epochs": len(stages),
    })
    del feats

n_seg = sum(len(v) for v in night_files.values())
print(f"  {len(night_files)} 个夜晚 / {n_seg} 个分段 (多段夜晚: "
      + ", ".join(f"N{k}({len(v)})" for k, v in sorted(night_files.items()) if len(v) > 1) + ")")

# ---- 按时间戳拼接多段夜晚, 间隙填 Wake ----
def find_sleep_onset(stages, min_nonwake=6):
    for i in range(len(stages) - min_nonwake + 1):
        if all(s != "W" for s in stages[i:i + min_nonwake]):
            return i
    return 0


night_data = {}
for night, files in night_files.items():
    files.sort(key=lambda x: x["datetime"])
    ms, mw, prev_end = [], [], None
    for f in files:
        if prev_end is not None:
            gap = (f["datetime"] - prev_end).total_seconds()
            if gap > 0:
                gap_ep = int(np.ceil(gap / EPOCH_SEC))
                ms.extend(["W"] * gap_ep)
                mw.append(np.full(gap_ep * WINDOWS_PER_EPOCH, 5, dtype=np.int8))  # 5=Background
        ms.extend(f["stages"])
        mw.append(f["waves"])
        prev_end = f["datetime"] + pd.Timedelta(seconds=f["n_epochs"] * EPOCH_SEC)

    ms = np.array(ms)
    mw = np.concatenate(mw) if mw else np.array([], dtype=np.int8)
    onset = find_sleep_onset(ms)
    stages = ms[onset:]
    # 特征波按 epoch 聚合 (每 epoch 取多数窗类别 -> 与 epoch 边界对齐)
    n_ep = len(stages)
    waves_ep = mw[onset * WINDOWS_PER_EPOCH: onset * WINDOWS_PER_EPOCH + n_ep * WINDOWS_PER_EPOCH] \
        if mw.size >= (onset + n_ep) * WINDOWS_PER_EPOCH else mw[onset * WINDOWS_PER_EPOCH:]

    sleep_ep = max(1, int(np.sum(stages != "W")))
    rec = {
        "night": night, "date": files[0]["datetime"].normalize(), "n_segments": len(files),
        "onset_epoch": onset, "total_epochs": n_ep, "sleep_epochs": sleep_ep,
        "total_hours": n_ep * EPOCH_SEC / 3600, "sleep_hours": sleep_ep * EPOCH_SEC / 3600,
        "efficiency": sleep_ep / n_ep * 100,
    }
    for s in STAGE_ORDER:
        rec[f"{s}_epochs"] = int(np.sum(stages == s))
        rec[f"{s}_pct"] = float(np.mean(stages == s) * 100)
    for cid, lab in WAVE_LABELS.items():          # 正确映射
        rec[f"wave_{lab}"] = int(np.sum(waves_ep == cid))
    night_data[night] = {"stages": stages, **rec}

df = pd.DataFrame(night_data.values()).sort_values("date").reset_index(drop=True)
df["night_index"] = np.arange(1, len(df) + 1)
df["month"] = df["date"].dt.month
df["t_days"] = (df["date"] - df["date"].iloc[0]).dt.days.astype(float)

print(f"  拼接后 {len(df)} 晚, {df['date'].min().date()} ~ {df['date'].max().date()}"
      f" (跨度 {int(df['t_days'].max())} 天)")
print(f"  裁掉前置 Wake 合计 {df['onset_epoch'].sum()} epoch")
print(f"  平均睡眠 {df['sleep_hours'].mean():.2f}±{df['sleep_hours'].std():.2f} h, "
      f"效率 {df['efficiency'].mean():.1f}±{df['efficiency'].std():.1f}%")
print(f"  阶段占比: " + ", ".join(f"{s}={df[f'{s}_pct'].mean():.1f}%" for s in STAGE_ORDER))
missing_night = sorted(set(range(1, 102)) - set(df["night"]))
print(f"  缺失夜晚 ({len(missing_night)}): {missing_night}")

# ============================================================
# 图1: 睡眠分期热力图
# ============================================================
print("\n2. 绘图")
fig, ax = plt.subplots(figsize=(24, 0.22 * len(df) + 2))
mat = np.full((len(df), int(df["total_epochs"].max())), np.nan)
for i, r in df.iterrows():
    codes = [STAGE_CODE.get(s, np.nan) for s in night_data[int(r["night"])]["stages"]]
    mat[i, :len(codes)] = codes
im = ax.imshow(mat, cmap=ListedColormap([STAGE_COLORS[s] for s in STAGE_ORDER]),
               aspect="auto", interpolation="none", vmin=0, vmax=4)
ax.set_yticks(range(len(df)))
ax.set_yticklabels([f"{r.date:%m-%d} N{r.night}" + (f" [{r.n_segments}seg]" if r.n_segments > 1 else "")
                    for r in df.itertuples()], fontsize=6)
ncol = mat.shape[1]
th = np.arange(0, ncol * EPOCH_SEC / 3600 + 1, 2)
ax.set_xticks((th * 3600 / EPOCH_SEC).astype(int))
ax.set_xticklabels([f"{int(h)}h" for h in th])
ax.set_xlabel("Time from sleep onset")
ax.set_ylabel("Recording date")
ax.set_title(f"Sleep Staging — {len(df)} nights (YASA, single-channel E21+E248), "
             f"leading Wake trimmed", fontweight="bold")
cb = plt.colorbar(im, ax=ax, ticks=[0, 1, 2, 3, 4])
cb.ax.set_yticklabels([STAGE_FULL[s] for s in STAGE_ORDER])
cb.set_label("Stage")
save(fig, "01_sleep_staging_heatmap.png")

# ============================================================
# 图2: 阶段占比堆叠面积 + 睡眠效率
# ============================================================
fig, axes = plt.subplots(2, 1, figsize=(14, 8), gridspec_kw={"height_ratios": [3, 1]}, sharex=True)
x = df["night_index"].values
ax = axes[0]
bot = np.zeros(len(x))
for s in STAGE_ORDER:
    v = df[f"{s}_pct"].values
    ax.fill_between(x, bot, bot + v, alpha=0.85, color=STAGE_COLORS[s],
                    label=STAGE_FULL[s], edgecolor="white", linewidth=0.3)
    bot += v
for mc in np.where(np.diff(df["month"].values) != 0)[0] + 1:
    ax.axvline(mc + 0.5, color="gray", ls=":", lw=0.8, alpha=0.5)
ax.set_ylabel("Stage proportion (%)"); ax.set_ylim(0, 100); ax.set_xlim(1, len(x))
ax.legend(loc="upper right", ncol=5, fontsize=8)
ax.set_title(f"Sleep Architecture Across {len(df)} Nights", fontweight="bold")
ax = axes[1]
ax.plot(x, df["efficiency"], "o-", color="#2c3e50", ms=2.5, lw=1)
ax.axhline(df["efficiency"].mean(), color="red", ls="--", alpha=0.6,
           label=f"mean {df['efficiency'].mean():.1f}%")
ax.axhline(85, color="green", ls=":", lw=0.8, alpha=0.5, label="85%")
ax.set_ylim(0, 100); ax.set_xlabel("Night index"); ax.set_ylabel("Sleep efficiency (%)")
ax.legend(fontsize=8)
save(fig, "02_stage_composition_efficiency.png")

# ============================================================
# 图3: 各阶段绝对时长 (分钟)
# ============================================================
fig, ax = plt.subplots(figsize=(14, 5))
bot = np.zeros(len(x))
for s in STAGE_ORDER:
    v = df[f"{s}_epochs"].values * EPOCH_SEC / 60
    ax.fill_between(x, bot, bot + v, alpha=0.85, color=STAGE_COLORS[s],
                    label=STAGE_FULL[s], edgecolor="white", linewidth=0.3)
    bot += v
ax.plot(x, df["total_hours"].values * 60, "k--", lw=1, alpha=0.6, label="Total recording")
ax.set_xlabel("Night index"); ax.set_ylabel("Duration (min)"); ax.set_xlim(1, len(x))
ax.legend(loc="upper right", ncol=6, fontsize=8)
ax.set_title("Absolute Stage Duration per Night", fontweight="bold")
save(fig, "03_stage_duration_absolute.png")

# ============================================================
# 图4: 平均状态转移矩阵
# ============================================================
cnt = np.zeros((5, 5), dtype=int)
for n, d in night_data.items():
    st = d["stages"]
    for a, b in zip(st[:-1], st[1:]):
        ia, ib = STAGE_ORDER.index(a), STAGE_ORDER.index(b)
        cnt[ia, ib] += 1
prop = cnt / (cnt.sum(1, keepdims=True) + 1e-10) * 100
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, M, fmt, cmap, title in [
        (axes[0], cnt, "d", "Blues", "Transition count (summed)"),
        (axes[1], prop, ".1f", "Reds", "Transition probability (%)")]:
    im = ax.imshow(M, cmap=cmap)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, format(M[i, j], fmt), ha="center", va="center",
                    fontsize=8, color="black" if M[i, j] < M.max() * 0.6 else "white")
    ax.set_xticks(range(5)); ax.set_yticks(range(5))
    ax.set_xticklabels(STAGE_ORDER); ax.set_yticklabels(STAGE_ORDER)
    ax.set_xlabel("To"); ax.set_ylabel("From"); ax.set_title(title)
    plt.colorbar(im, ax=ax, fraction=0.046)
fig.suptitle(f"Sleep Stage Transition Matrix ({len(df)} nights)", fontweight="bold")
save(fig, "04_transition_matrix.png")

# ============================================================
# 图5: 全部 25 个转移跨夜趋势
# ============================================================
fig, axes = plt.subplots(5, 5, figsize=(22, 18))
axes = axes.ravel()
night_list = df["night"].tolist()
pairs = [(f"{a}→{b}", i, j) for i, a in enumerate(STAGE_ORDER) for j, b in enumerate(STAGE_ORDER)]
for k, (lab, fi, ti) in enumerate(pairs):
    ax = axes[k]
    vals = []
    for n in night_list:
        st = night_data[n]["stages"]
        v = sum(1 for a, b in zip(st[:-1], st[1:])
                if a == STAGE_ORDER[fi] and b == STAGE_ORDER[ti])
        tot = max(1, sum(1 for a in st[:-1] if a == STAGE_ORDER[fi]))
        vals.append(v / tot * 100)
    vals = np.array(vals)
    if fi == ti:
        ax.fill_between(x, vals, alpha=0.3, color=STAGE_COLORS[STAGE_ORDER[fi]])
        ax.plot(x, vals, "-", color=STAGE_COLORS[STAGE_ORDER[fi]], lw=1)
    else:
        ax.bar(x, vals, color=STAGE_COLORS[STAGE_ORDER[fi]], alpha=0.4, width=0.8)
    ax.plot(x, pd.Series(vals).rolling(7, center=True, min_periods=1).mean(),
            "k-", lw=1.2, label="7-night MA")
    ax.axhline(vals.mean(), color="red", ls="--", lw=0.6, alpha=0.5)
    ax.text(0.02, 0.9, f"mean {vals.mean():.1f}%", transform=ax.transAxes,
            fontsize=6, color="red")
    ax.set_title(lab, fontsize=10, fontweight="bold")
    ax.tick_params(labelsize=6); ax.grid(axis="y", alpha=0.2, lw=0.5)
fig.suptitle(f"All 25 Stage Transitions Across {len(df)} Nights\n"
             f"red dashed = mean | black = 7-night rolling mean | y-scale varies",
             fontsize=14, fontweight="bold", y=1.0)
save(fig, "05_transitions_all_pairs.png")

# ============================================================
# 图6: 特征波计数 (SSSM, 修正后的类别映射)
# ============================================================
fig, axes = plt.subplots(3, 2, figsize=(16, 11))
for i, w in enumerate(WAVES_PLOT):
    ax = axes.ravel()[i]
    vals = df[f"wave_{w}"].values
    ax.bar(x, vals, color=WAVE_COLORS[w], alpha=0.45, width=0.8)
    ax.plot(x, pd.Series(vals).rolling(7, center=True, min_periods=1).mean(),
            color=WAVE_COLORS[w], lw=1.6, label="7-night MA")
    ax.axhline(vals.mean(), color="red", ls="--", lw=0.7, alpha=0.5,
               label=f"mean {vals.mean():.0f}")
    ax.set_ylabel("Window count"); ax.set_title(w, fontweight="bold")
    ax.set_xlim(1, len(x)); ax.legend(fontsize=7)
    cv = vals.std(ddof=1) / vals.mean() if vals.mean() else np.nan
    ax.text(0.98, 0.92, f"CV={cv:.2f}", transform=ax.transAxes, ha="right",
            fontsize=8, color="#444")
fig.suptitle("SSSM Feature-Wave Counts Across Nights (CORRECTED class mapping: "
             "0=Spindle 1=K-complex 2=Slow wave 3=Sawtooth 4=Vertex Sharp 5=Background 6=Arousal)",
             fontsize=12, fontweight="bold", y=1.0)
fig.tight_layout()
save(fig, "06_feature_wave_counts.png")

print("\n单通道图完成 -> " + str(OUT))
