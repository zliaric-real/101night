# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本：分型（fractal）周期的跨夜结构 —— 与经典周期图同构
#   A  fig13a_fractal_ladder   周期阶梯
#   B  fig13b_fractal_duration 周期时长 vs 序号（均值 ± SD）
# ------------------------------------------------------------
# 数据：data/aperiodic_rosenblum/{cycles.csv, per_night.csv}
#       （fractal_cycles_rosenblum.py，逐夜 z + beta 符号 + 原文参数）
# 运行：python fig13_fractal_structure.py
# ============================================================
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)
SRC = DATA / "aperiodic_rosenblum"

DPI = 300
plt.rcParams.update({
    "font.size": 7, "font.family": "Arial",
    "axes.linewidth": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 1.8, "ytick.major.size": 1.8,
})


def save(fig, name):
    for ext in (".png", ".pdf"):
        fig.savefig(OUT / f"{name}{ext}", dpi=DPI,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {OUT / (name + '.png')}")


def fig_ladder(cyc, pn):
    nights = pn.sort_values("night").night.tolist()
    ypos = {n: i for i, n in enumerate(nights)}
    max_idx = int(cyc.idx.max())
    cmap = plt.cm.plasma(np.linspace(0.10, 0.85, max_idx))

    fig, ax = plt.subplots(figsize=(180 / 25.4, 112 / 25.4))
    fig.subplots_adjust(left=0.09, right=0.99, top=0.95, bottom=0.20)

    for r in cyc.itertuples():
        ax.barh(ypos[r.night], r.end_min / 60.0 - r.start_min / 60.0,
                left=r.start_min / 60.0, height=0.82,
                color=cmap[r.idx - 1], edgecolor="none", alpha=0.95)

    ax.set_ylim(-0.8, len(nights) - 0.2)
    ax.set_xlabel("Time from sleep onset (h)")
    ax.set_ylabel("Night")
    step = max(1, len(nights) // 10)
    yt = np.arange(0, len(nights), step)
    ax.set_yticks(yt)
    ax.set_yticklabels([nights[i] for i in yt], fontsize=6.2)
    ax.set_title(f"Fractal cycle boundaries ({len(nights)} nights, "
                 f"{len(cyc)} cycles)", fontsize=7.5, loc="left")
    ax.grid(axis="x", ls=":", lw=0.5, alpha=0.5)

    handles = [Patch(facecolor=cmap[i], edgecolor="none", label=str(i + 1))
               for i in range(max_idx)]
    ax.legend(handles=handles, title="Cycle index", frameon=False,
              fontsize=6.5, title_fontsize=6.5, ncol=len(handles),
              loc="upper center", bbox_to_anchor=(0.5, -0.085),
              handlelength=0.9, columnspacing=1.1, handletextpad=0.35)

    save(fig, "fig13a_fractal_ladder")


def fig_duration(cyc):
    g = cyc.groupby("idx").dur_min
    mean, sd, n = g.mean(), g.std(ddof=1), g.count()

    fig, ax = plt.subplots(figsize=(88 / 25.4, 78 / 25.4))
    fig.subplots_adjust(left=0.19, right=0.97, top=0.95, bottom=0.16)

    for _, d in cyc.groupby("night"):
        d = d.sort_values("idx")
        ax.plot(d.idx, d.dur_min, "-", lw=0.4, color="0.45",
                alpha=0.45, zorder=3)
        ax.scatter(d.idx, d.dur_min, s=3.0, color="0.30",
                   alpha=0.55, linewidths=0, zorder=3)

    ax.errorbar(mean.index, mean.values, yerr=sd.values, fmt="none",
                capsize=2.2, capthick=0.7, elinewidth=0.7,
                ecolor=matplotlib.colors.to_rgba("#7A0177", 0.35), zorder=2)
    ax.plot(mean.index, mean.values, "-o", ms=3.2, lw=1.2,
            color="#7A0177", zorder=4, label="mean ± SD")

    ax.set_xlabel("Cycle index")
    ax.set_ylabel("Cycle duration (min)")
    ax.set_xticks(range(1, int(cyc.idx.max()) + 1))
    ax.set_xticklabels([f"{i}\n(n={int(n[i])})" if i in n.index else f"{i}"
                        for i in ax.get_xticks()], fontsize=6)
    ax.set_xlim(0.6, cyc.idx.max() + 0.4)
    ax.set_title("Duration by cycle index", fontsize=7.5, loc="left")
    ax.legend(frameon=False, fontsize=6.5, loc="upper right",
              handlelength=1.6, borderpad=0.2)

    cv = cyc.groupby("night").dur_min.mean()
    ax.text(0.03, 0.97, f"Across nights: CV = {cv.std(ddof=1)/cv.mean():.2f}",
            transform=ax.transAxes, va="top", fontsize=6.2)

    save(fig, "fig13b_fractal_duration")


def main():
    cyc = pd.read_csv(SRC / "cycles.csv")
    pn = pd.read_csv(SRC / "per_night.csv")
    fig_ladder(cyc, pn)
    fig_duration(cyc)


if __name__ == "__main__":
    main()
