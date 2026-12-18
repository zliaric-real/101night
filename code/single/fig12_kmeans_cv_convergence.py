# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 12：k-means 五类聚类 CV 收敛轨迹（epoch 数版）
# ------------------------------------------------------------
# 样式与 fig11_cv_cumulative_convergence.py 完全一致：
#   - 散点 viridis 按 window length k 着色
#   - x 轴三段背景（黄/橙/红，alpha 相同 fade 程度一致）
#   - 灰竖线 = CV trajectory 中位数，红竖线 = k=N 时的 CV
#   - colorbar + 红线灰线图例
#
# 纵轴 10 行：C0~C4 各两行（绝对 epoch 数 + 相对百分比）
#   abs = 每夜属于该聚类的 epoch 数
#   rel = 该聚类 epoch / 当夜总 epoch × 100
#
# 用法: python fig12_kmeans_cv_convergence.py
# ============================================================
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from _fig_shared import X_MIN, X_MAX, SYMLOG_LINTHRESH, ALPHA_BG, BINS_BG

# ============================================================
# 路径 / 参数（与 fig11 一致）
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
EPOCH_LABELS = DATA / "epoch_labels_kmeans_k5.csv"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 12, "legend.fontsize": 9,
    "xtick.labelsize": 10, "ytick.labelsize": 10,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def sliding_cv(y: np.ndarray):
    """与 fig11 相同"""
    n = len(y)
    ks = np.arange(2, n + 1)
    out = np.empty(len(ks))
    for i, k in enumerate(ks):
        vals = []
        for s in range(0, n - k + 1):
            w = y[s:s + k]
            mu = w.mean()
            if mu:
                vals.append(abs(w.std(ddof=1) / mu))
        out[i] = np.mean(vals) if vals else np.nan
    return ks, out


def load_epoch_counts():
    """
    读 epoch_labels_kmeans_k5.csv:
      night  epoch  yasa_label  cluster  file
    按 night + cluster 汇总绝对 epoch 数，
    再算相对（占当夜总数的百分比）。
    返回 DataFrame: night, date, cluster, abs_count, rel_pct
    """
    ep = pd.read_csv(EPOCH_LABELS)

    # night → date 映射（取每夜最早 epoch 的 file 列）
    # file 列形如 "features_night1"，从中可以提取原始文件名
    ep = ep.copy()
    # cluster 列加 "C" 前缀，让 label 显示 C0~C4
    ep["cluster"] = "C" + ep["cluster"].astype(str)

    # 汇总 absolute count
    abs_df = (ep.groupby(["night", "cluster"])
                .size()
                .reset_index(name="abs_count"))

    # 每夜总数（用于算相对）
    total = ep.groupby("night").size().reset_index(name="total")
    abs_df = abs_df.merge(total, on="night", how="left")
    abs_df["rel_pct"] = abs_df["abs_count"] / abs_df["total"] * 100.0

    # 加 date 占位（按 night 编号排序即可，night 编号本身是时间顺序）
    # 用 night 编号当顺序，无真实日期
    abs_df["date"] = abs_df["night"]  # 占位，按 night 升序 = 时间升序

    return abs_df


def build_trajectories(df: pd.DataFrame):
    """
    构造 R DataFrame（结构同 fig11 的 R）：
      label: "C0 abs" / "C0 rel" / ... / "C4 rel"  共 10 行
    每个 cluster 先 abs 后 rel，cluster 内按 final CV 排序
    """
    recs = []
    for cl in sorted(df["cluster"].unique()):
        sub = df[df["cluster"] == cl].sort_values("night").reset_index(drop=True)
        if len(sub) < 3:
            continue
        for metric_col, metric_label in [("abs_count", "abs"), ("rel_pct", "rel")]:
            y = sub[metric_col].to_numpy(dtype=float)
            y = y[np.isfinite(y)]
            if len(y) < 3:
                continue
            ks, cvs = sliding_cv(y)
            recs.append({
                "cluster": cl, "metric": metric_label,
                "label": f"{cl} ({metric_label})",
                "ks": ks, "cvs": cvs, "n": len(y),
                "final": cvs[-1], "median": float(np.nanmedian(cvs)),
            })
    R = pd.DataFrame(recs)
    # 每个 cluster 内 abs 在前 rel 在后；cluster 按编号顺序
    order = {m: i for i, m in enumerate(["abs", "rel"])}
    R["morder"] = R["metric"].map(order)
    R = R.sort_values(["cluster", "morder"]).reset_index(drop=True)
    return R


def plot_cv_convergence(R: pd.DataFrame, n_total: int):
    """完全复用 fig11 的绘图逻辑"""
    fig, ax = plt.subplots(figsize=(12, max(5.6, 0.40 * len(R) + 1.6)))
    rng = np.random.default_rng(0)
    cmap = plt.get_cmap("viridis")
    kmin, kmax = 2, n_total
    yj = 0.18

    allv = np.concatenate([r["cvs"] for _, r in R.iterrows()])
    # 全局统一坐标（与 fig11 完全一致）
    ax.set_xlim(X_MIN, X_MAX)
    ax.set_xscale("symlog", linthresh=SYMLOG_LINTHRESH, linscale=1.0)

    # 背景带
    for color, x0, x1 in BINS_BG:
        x0c = max(X_MIN, x0); x1c = min(X_MAX, x1)
        if x1c > x0c:
            ax.axvspan(x0c, x1c, color=color, alpha=ALPHA_BG, zorder=0)

    sc = None
    for yi, (_, r) in enumerate(R.iterrows()):
        jit = rng.uniform(-yj, yj, len(r["ks"]))
        sc = ax.scatter(r["cvs"], yi + jit, c=r["ks"], cmap=cmap,
                        vmin=kmin, vmax=kmax,
                        s=14, alpha=0.8, edgecolors="none", zorder=3)
        ax.plot([np.nanmedian(r["cvs"])] * 2, [yi - 0.3, yi + 0.3],
                color="#333", lw=1.5, zorder=4, solid_capstyle="butt")
        ax.plot([r["final"]] * 2, [yi - 0.3, yi + 0.3],
                color="crimson", lw=2.0, zorder=5, solid_capstyle="butt")
        ax.text(r["final"], yi + 0.36, f"{r['final']:.2f}", color="crimson",
                fontsize=8, ha="center", va="bottom", zorder=6)

    ax.set_yticks(range(len(R)))
    ax.set_yticklabels(R["label"])
    ax.set_ylim(-0.7, len(R) - 0.3)
    ax.set_xlabel("Cross-night coefficient of variation  CV = |σ / μ|")
    ax.grid(axis="x", alpha=0.25, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    # 标记 symlog 压缩起点
    ax.axvline(SYMLOG_LINTHRESH, color="gray", lw=0.7, ls="--", zorder=1)
    ax.text(SYMLOG_LINTHRESH, len(R) - 0.3, f"→ log @{SYMLOG_LINTHRESH}",
            color="gray", fontsize=7, ha="left", va="top", zorder=7)

    cb = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.015)
    cb.set_label(f"Window length k (nights), k = 2…{n_total}")

    leg = [Line2D([0], [0], color="crimson", lw=2, label="CV at k = N"),
           Line2D([0], [0], color="#333", lw=1.5, label="median of the CV trajectory")]
    ax.legend(handles=leg, loc="lower right", frameon=False)

    return fig


def main():
    print("Loading epoch-level k-means labels...")
    df = load_epoch_counts()

    n_total = df["night"].nunique()
    print(f"Total nights: {n_total}")
    print(f"\n=== 每夜绝对 epoch 数 (按 cluster) ===")
    for cl in sorted(df["cluster"].unique()):
        sub = df[df["cluster"] == cl]
        print(f"  {cl}: mean={sub['abs_count'].mean():.0f} "
              f"min={sub['abs_count'].min()} max={sub['abs_count'].max()} "
              f"over {len(sub)} nights")

    R = build_trajectories(df)
    print(f"\n=== k-means CV summary ===")
    print(f"  {'label':>12s}  {'n':>4s}  {'final':>8s}  {'median':>8s}")
    for _, r in R.iterrows():
        print(f"  {r['label']:>12s}  {r['n']:>4d}  {r['final']:>8.3f}  {r['median']:>8.3f}")

    fig = plot_cv_convergence(R, n_total)
    out_path = OUT / "11c_kmeans_cv_convergence"
    fig.tight_layout()
    for ext in (".png", ".pdf"):
        fig.savefig(str(out_path) + ext, dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"\n[saved] {out_path}.png/.pdf")


if __name__ == "__main__":
    main()
