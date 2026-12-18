# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本：经典睡眠周期（Feinberg & Floyd 口径）—— 拆成两张
#   A  fig12a_cycle_ladder.png/png/pdf    周期阶梯
#   B  fig12b_cycle_duration.png/png/pdf  周期时长 vs 序号（均值 ± SD）
# ------------------------------------------------------------
# 数据：data/cycles/{cycles.csv, per_night.csv, summary.json}
# 运行：python fig12_cycle_structure.py
# ============================================================
from __future__ import annotations

import json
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
CYC = DATA / "cycles"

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


# ============================================================
# A 周期阶梯
# ============================================================
def fig_ladder(cyc, pn):
    nights = pn.sort_values("night").night.tolist()
    ypos = {n: i for i, n in enumerate(nights)}
    max_idx = int(cyc.cycle_idx.max())
    cmap = plt.cm.viridis(np.linspace(0.12, 0.88, max_idx))

    fig, ax = plt.subplots(figsize=(180 / 25.4, 112 / 25.4))
    fig.subplots_adjust(left=0.09, right=0.99, top=0.95, bottom=0.20)

    for r in cyc.itertuples():
        ax.barh(ypos[r.night],
                r.end_min / 60.0 - r.start_min / 60.0,
                left=r.start_min / 60.0, height=0.82,
                color=cmap[r.cycle_idx - 1],
                edgecolor="0.25" if not r.complete else "none",
                linewidth=0.5,
                hatch="///" if not r.complete else None, alpha=0.95)

    ax.set_ylim(-0.8, len(nights) - 0.2)
    ax.set_xlabel("Time from sleep onset (h)")
    ax.set_ylabel("Night")
    step = max(1, len(nights) // 10)
    yt = np.arange(0, len(nights), step)
    ax.set_yticks(yt)
    ax.set_yticklabels([nights[i] for i in yt], fontsize=6.2)
    ax.set_title(f"Cycle boundaries ({len(nights)} nights, {len(cyc)} cycles)",
                 fontsize=7.5, loc="left")
    ax.grid(axis="x", ls=":", lw=0.5, alpha=0.5)

    handles = [Patch(facecolor=cmap[i], edgecolor="none", label=str(i + 1))
               for i in range(max_idx)]
    handles.append(Patch(facecolor="white", edgecolor="0.25", hatch="///",
                         label="no REM (truncated)"))
    ax.legend(handles=handles, title="Cycle index", frameon=False,
              fontsize=6.5, title_fontsize=6.5, ncol=len(handles),
              loc="upper center", bbox_to_anchor=(0.5, -0.085),
              handlelength=0.9, columnspacing=1.1, handletextpad=0.35)

    save(fig, "fig12a_cycle_ladder")


# ============================================================
# B 周期时长 vs 序号（均值 ± SD）
# ============================================================
def fig_duration(cyc, summ):
    g = cyc.groupby("cycle_idx").dur_min
    mean, sd, n = g.mean(), g.std(ddof=1), g.count()

    fig, ax = plt.subplots(figsize=(88 / 25.4, 78 / 25.4))
    fig.subplots_adjust(left=0.19, right=0.97, top=0.95, bottom=0.16)

    # 先画误差线（淡），再画单夜点（深），最后叠加均值线/点，
    # 这样灰色单点不会被误差线盖住
    ax.errorbar(mean.index, mean.values, yerr=sd.values, fmt="none",
                capsize=2.2, capthick=0.7, elinewidth=0.7,
                ecolor=matplotlib.colors.to_rgba("#0072B2", 0.35), zorder=2)

    for _, d in cyc.groupby("night"):
        d = d.sort_values("cycle_idx")
        ax.plot(d.cycle_idx, d.dur_min, "-", lw=0.4, color="0.45",
                alpha=0.45, zorder=3)
        ax.scatter(d.cycle_idx, d.dur_min, s=3.0, color="0.30",
                   alpha=0.55, linewidths=0, zorder=3)

    ax.plot(mean.index, mean.values, "-o", ms=3.2, lw=1.2,
            color="#0072B2", zorder=4, label="mean ± SD")

    ax.set_xlabel("Cycle index")
    ax.set_ylabel("Cycle duration (min)")
    ax.set_xticks(range(1, int(cyc.cycle_idx.max()) + 1))
    ax.set_xticklabels([f"{i}\n(n={int(n[i])})"
                        for i in ax.get_xticks()], fontsize=6)
    ax.set_xlim(0.6, cyc.cycle_idx.max() + 0.4)
    ax.set_title("Duration by cycle index", fontsize=7.5, loc="left")
    ax.legend(frameon=False, fontsize=6.5, loc="upper right",
              handlelength=1.6, borderpad=0.2)
    ax.text(0.03, 0.97,
            f"Across nights: CV = {summ['cv_dur_mean']:.2f}",
            transform=ax.transAxes, va="top", fontsize=6.2)

    save(fig, "fig12b_cycle_duration")


def main():
    cyc = pd.read_csv(CYC / "cycles.csv")
    pn = pd.read_csv(CYC / "per_night.csv")
    summ = json.loads((CYC / "summary.json").read_text(encoding="utf-8"))
    fig_ladder(cyc, pn)
    fig_duration(cyc, summ)


if __name__ == "__main__":
    main()
