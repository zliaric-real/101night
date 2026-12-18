# -*- coding: utf-8 -*-
# ============================================================
# 修改记录 2026-11-27
#   原文件: analysis_stepB_hypnogram.py
#   改动: 1) 输入数据改为相对路径 ../data（pkl: data/pkl/features_pkl_3）
#         2) 输出图片改为 ../fig
#         3) 数据源由 features_pkl_2(21 keys) 改为 features_pkl_3(41 keys)
# ============================================================
"""
stepB: 自动选 3 个"完整且结构差异明显"的夜晚，画 hypnogram
================================================================
筛选:
  1) 单段夜（排除 27/34/95 多段拼接）
  2) 记录时长 >= 6 h
  3) 全零/断档 epoch < 1%
  4) 五个分期各占 > 1%
选夜:
  在标准化指标空间 [N3%, REM%, W%, 觉醒次数/h, 睡眠效率] 中，
  枚举所有三元组，取两两欧氏距离之和最大的一组 -> 差异最大且都可解释
输出:
  hypnogram/fig_hypnogram_3nights.png
  hypnogram/selected_nights.csv
"""
from pathlib import Path
import pickle, re, itertools
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
DATA = _PAPER / "data"
PKL = DATA / "pkl" / "features_pkl_3"
OUT = _PAPER / "fig"
OUT.mkdir(exist_ok=True)

LAB = {"WAKE": 0, "N1": 1, "N2": 2, "N3": 3, "REM": 4}
STAGE_NAME = ["W", "N1", "N2", "N3", "REM"]
# 纵轴：从上到下 W, REM, N1, N2, N3  ->  y 值
MAP_Y = np.array([4, 2, 1, 0, 3])          # seq(0..4) -> y
Y_TICKS = [4, 3, 2, 1, 0]
Y_LABELS = ["W", "REM", "N1", "N2", "N3"]
COLORS = {"W": "#d62728", "REM": "#9467bd", "N1": "#7fb3d5",
          "N2": "#2e6da4", "N3": "#0b2f5c"}


def read_night(night):
    p = PKL / f"features_night{night}.pkl"
    with open(p, "rb") as f:
        d = pickle.load(f)
    st = d["sleep_stages"]["stages"]
    seq = np.array([LAB.get(s, -1) for s in st.values])
    # -1（ART/UNS）用前值填充
    for i in range(1, len(seq)):
        if seq[i] < 0:
            seq[i] = seq[i - 1]
    if seq[0] < 0:
        seq[0] = 0
    idx = pd.DatetimeIndex(st.index)
    return seq, idx


def main():
    df = pd.read_csv(DATA / "night_metrics.csv")
    q = df[(~df.multi_segment)
           & (df.dur_h >= 6.0)
           & (df.zero_epoch_pct.fillna(0) < 1.0)].copy()
    q = q[(q[["W", "N1", "N2", "N3", "REM"]] > 1.0).all(axis=1)]
    q["aw_per_h"] = q["awakenings"] / q["dur_h"]
    print(f"合格夜: {len(q)}")

    feats = ["N3", "REM", "W", "aw_per_h", "SE"]
    Z = (q[feats] - q[feats].mean()) / q[feats].std(ddof=0)
    Z.index = q["night"].values

    best = None
    for i, j, k in itertools.combinations(Z.index, 3):
        d = (np.linalg.norm(Z.loc[i] - Z.loc[j])
             + np.linalg.norm(Z.loc[i] - Z.loc[k])
             + np.linalg.norm(Z.loc[j] - Z.loc[k]))
        if best is None or d > best[0]:
            best = (d, (i, j, k))
    sel = list(best[1])
    print(f"选中夜: {sel}  分散度={best[0]:.2f}")

    info = q[q.night.isin(sel)].copy()
    info["spread_order"] = info["night"].map({n: i for i, n in enumerate(sel)})
    info = info.sort_values("spread_order")
    info.to_csv(DATA / "selected_nights.csv", index=False)
    print(info[["night", "dur_h", "W", "N1", "N2", "N3", "REM",
                "awakenings", "SE"]].round(2).to_string(index=False))

    fig, axes = plt.subplots(3, 1, figsize=(12, 9), sharex=True)
    xmax = max(info["dur_h"].max(), 6)
    for ax, (_, row) in zip(axes, info.iterrows()):
        night = int(row["night"])
        seq, idx = read_night(night)
        x = np.arange(len(seq)) * 0.5 / 60.0      # 30 s -> 小时
        y = MAP_Y[seq]

        # 阶梯线
        ax.step(x, y, where="post", color="k", lw=1.0, zorder=3)
        # 阶段色块（增强可读性）
        for c in range(5):
            m = (seq == c)
            if not m.any():
                continue
            ax.fill_between(x, y, y - 0.5, where=m, step="post",
                            color=COLORS[STAGE_NAME[c]], alpha=0.55, zorder=2, lw=0)

        t0, t1 = idx[0], idx[-1]
        ax.set_yticks(Y_TICKS)
        ax.set_yticklabels(Y_LABELS, fontsize=11)
        ax.set_ylim(-0.6, 4.6)
        ax.set_ylabel("Stage", fontsize=11)
        ax.grid(axis="x", ls=":", lw=0.6, alpha=0.6)
        ax.set_title(
            f"Night {night}  |  {t0:%Y-%m-%d %H:%M} – {t1:%H:%M}  "
            f"({row['dur_h']:.1f} h)   "
            f"W {row['W']:.1f}%  REM {row['REM']:.1f}%  "
            f"N1 {row['N1']:.1f}%  N2 {row['N2']:.1f}%  N3 {row['N3']:.1f}%   "
            f"awakenings {int(row['awakenings'])}",
            fontsize=10, loc="left")
        ax.spines[["top", "right"]].set_visible(False)

    axes[-1].set_xlabel("Time from recording start (h)", fontsize=11)
    axes[-1].set_xlim(0, xmax)
    fig.tight_layout()
    fig.savefig(OUT / "fig_hypnogram_3nights.png", dpi=300,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved -> {OUT/'fig_hypnogram_3nights.png'}")


if __name__ == "__main__":
    main()
