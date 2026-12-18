# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本：三夜 hypnogram（自动选夜）
# ------------------------------------------------------------
# 正文对应：Results（示例夜展示）/ 图注
#
# 选夜规则（沿用原 analysis_stepB_hypnogram.py）：
#   1) 单段夜（排除 27/34/95 多段拼接）
#   2) 记录时长 >= 6 h
#   3) 全零/断档 epoch < 1%
#   4) 五个分期各占 > 1%
#   在标准化指标空间 [N3%, REM%, W%, 觉醒次数/h, 睡眠效率] 中，
#   枚举所有三元组，取两两欧氏距离之和最大的一组。
#
# 绘图：整夜（从记录起点开始），不做睡眠期裁剪
#   纵轴顺序 W / REM / N1 / N2 / N3
#   配色与 01/03/05 一致
#
# 输出：fig/fig_hypnogram_3nights.png
# 运行：python fig_hypnogram_3nights.py
# ============================================================
from __future__ import annotations

import itertools
import pickle
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

# ============================================================
# 路径
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
PKL = DATA / "pkl" / "features_pkl_3"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)
OUT_NAME = "fig_hypnogram_3nights.png"

# ============================================================
# 参数
# ============================================================
EPOCH_SEC = 30
MIN_HOURS = 6.0
MAX_ZERO_PCT = 1.0

LAB = {"WAKE": 0, "N1": 1, "N2": 2, "N3": 3, "REM": 4}
STAGE_NAME = ["W", "N1", "N2", "N3", "REM"]
# 纵轴：从上到下 W, REM, N1, N2, N3
MAP_Y = np.array([4, 2, 1, 0, 3])
Y_TICKS = [4, 3, 2, 1, 0]
Y_LABELS = ["W", "REM", "N1", "N2", "N3"]
COLORS = {"W": "#d62728", "REM": "#ffd92f", "N1": "#9ecae1",
          "N2": "#3182bd", "N3": "#08306b"}

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 11, "ytick.labelsize": 10, "xtick.labelsize": 10,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def read_night(night: int):
    p = PKL / f"features_night{night}.pkl"
    with open(p, "rb") as f:
        d = pickle.load(f)
    st = d["sleep_stages"]["stages"]
    seq = np.array([LAB.get(s, -1) for s in st.values])
    for i in range(1, len(seq)):          # ART/UNS 用前值填充
        if seq[i] < 0:
            seq[i] = seq[i - 1]
    if seq[0] < 0:
        seq[0] = 0
    idx = pd.DatetimeIndex(st.index)
    return seq, idx


def main():
    df = pd.read_csv(DATA / "night_metrics.csv")
    q = df[(~df.multi_segment)
           & (df.dur_h >= MIN_HOURS)
           & (df.zero_epoch_pct.fillna(0) < MAX_ZERO_PCT)].copy()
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

    fig, axes = plt.subplots(3, 1, figsize=(11, 7.5), sharex=True)
    xmax = max(info["dur_h"].max(), MIN_HOURS)

    for ax, (_, row) in zip(axes, info.iterrows()):
        night = int(row["night"])
        seq, idx = read_night(night)
        x = np.arange(len(seq)) * EPOCH_SEC / 3600.0
        y = MAP_Y[seq]

        ax.step(x, y, where="post", color="k", lw=0.9, zorder=3)
        for c in range(5):
            m = (seq == c)
            if not m.any():
                continue
            ax.fill_between(x, y, y - 0.5, where=m, step="post",
                            color=COLORS[STAGE_NAME[c]], alpha=0.75,
                            zorder=2, lw=0)

        t0, t1 = idx[0], idx[-1]
        ax.set_yticks(Y_TICKS)
        ax.set_yticklabels(Y_LABELS)
        ax.set_ylim(-0.6, 4.6)
        ax.set_ylabel("Stage")
        ax.grid(axis="x", ls=":", lw=0.6, alpha=0.6)
        ax.set_title(
            f"Night {night}  |  {t0:%Y-%m-%d %H:%M} – {t1:%H:%M}  "
            f"({row['dur_h']:.1f} h)    "
            f"W {row['W']:.1f}%  REM {row['REM']:.1f}%  "
            f"N1 {row['N1']:.1f}%  N2 {row['N2']:.1f}%  N3 {row['N3']:.1f}%    "
            f"awakenings {int(row['awakenings'])}",
            fontsize=9, loc="left")
        ax.spines[["top", "right"]].set_visible(False)

    axes[-1].set_xlabel("Time from recording start (h)")
    axes[-1].set_xlim(0, xmax)

    # 图内不放总标题（投稿体例）；图注建议：
    # "Fig. X | Representative hypnograms of three nights selected to maximise
    #  dispersion in N3%, REM%, Wake%, awakenings per hour and sleep efficiency."

    out_path = OUT / OUT_NAME
    fig.tight_layout()
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
