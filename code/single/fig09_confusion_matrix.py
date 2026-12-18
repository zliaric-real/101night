# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 9.1：K-means(k=5) 与 YASA 分期的混淆矩阵
# ------------------------------------------------------------
# 正文对应：Results §3.5 / Table 4（但本图用的是数据文件里的全部 epoch，
#           不做睡眠期裁剪——与 notebook 原始输出同口径）
#
# 数据源：data/epoch_labels_kmeans_k5.csv
#   列：night, epoch, yasa_label(0-4), cluster(0-4), file
#
# 输出两张图（同一份数据、两种呈现）：
#   9.1_confusion_matrix_counts.png       —— 原始计数
#   9.1_confusion_matrix_normalized.png   —— 行归一化（每行 = 给定参考分期
#                                            时落入各簇的比例，行和 = 1）
#
# 列的排列：用匈牙利算法做一对一匹配，再按匹配结果重排列序，
#           使主对角线对应"簇 ↔ 分期"的最佳对应关系。
#
# 运行：python fig09_confusion_matrix.py
# ============================================================
from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import linear_sum_assignment

warnings.filterwarnings("ignore")

# ============================================================
# 路径
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)

LABEL_CSV = DATA / "epoch_labels_kmeans_k5.csv"
OUT_COUNTS = OUT / "9.1_confusion_matrix_counts.png"
OUT_NORM = OUT / "9.1_confusion_matrix_normalized.png"

STAGE_NAMES = ["Wake", "N1", "N2", "N3", "REM"]

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 11, "axes.titlesize": 12,
    "xtick.labelsize": 10, "ytick.labelsize": 10,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def draw(mat, fmt, cmap, cbar_label, out_path, footer, col_labels):
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    im = ax.imshow(mat, cmap=cmap)
    vmax = np.nanmax(mat) if np.nanmax(mat) > 0 else 1.0

    for i in range(5):
        for j in range(5):
            v = mat[i, j]
            ax.text(j, i, format(v, fmt), ha="center", va="center", fontsize=10,
                    color="white" if v > 0.6 * vmax else "black")

    ax.set_xticks(range(5))
    ax.set_yticks(range(5))
    ax.set_xticklabels(col_labels)
    ax.set_yticklabels(STAGE_NAMES)
    ax.set_xlabel("K-means cluster")
    ax.set_ylabel("Reference stage (YASA)")
    ax.set_xticks(np.arange(-0.5, 5, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 5, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.2)
    ax.tick_params(which="minor", length=0)

    cb = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.set_label(cbar_label)

    # 图内不放标题（投稿体例）；图注建议见脚本末尾
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")
    print(f"        {footer}")


def main():
    lab = pd.read_csv(LABEL_CSV)
    lab = lab[(lab["yasa_label"] >= 0) & (lab["cluster"] >= 0)]
    n = len(lab)
    print("=" * 68)
    print(f"epoch 数 : {n:,}   （来自 {lab['night'].nunique()} 夜；未做睡眠期裁剪）")

    # 计数矩阵：行 = 参考分期，列 = 原始簇编号
    conf = np.zeros((5, 5), dtype=int)
    for s, c in zip(lab["yasa_label"].astype(int), lab["cluster"].astype(int)):
        conf[s, c] += 1

    # 匈牙利一对一匹配 -> 重排列序
    row, col = linear_sum_assignment(-conf)
    order = list(col)                      # order[k] = 与第 k 个分期匹配的原始簇号
    mapping = {int(s): int(c) for s, c in zip(row, col)}

    col_labels = [f"C{c}" for c in order]
    conf_ord = conf[:, order]

    acc = float(np.trace(conf_ord) / n)
    print(f"匹配映射 : {mapping}   （分期 -> 原始簇号）")
    print(f"列显示序 : {col_labels}")
    print(f"总体一致 : {acc:.3f}")

    # ---- 归一化：按行（每个参考分期）----
    row_sum = conf_ord.sum(axis=1, keepdims=True)
    norm = conf_ord / np.maximum(row_sum, 1)

    print("-" * 68)
    print("行归一化后：")
    print("  行和 :", np.round(norm.sum(axis=1), 6).tolist(), "（按定义应为 1）")
    print("  列和 :", np.round(norm.sum(axis=0), 6).tolist(),
          "（= Σ_分期 P(簇|分期)：该簇只来自 1 个分期时约为 1，"
          "均匀来自 5 个分期时约为 5）")
    print("  簇占比:", np.round(conf_ord.sum(axis=0) / n, 3).tolist(),
          "（该列合计 / 全部 epoch）")
    print("=" * 68)

    draw(conf_ord, "d", "Blues", "Number of epochs", OUT_COUNTS,
         "counts: cell = number of epochs", col_labels)
    draw(norm, ".2f", "Reds",
         "Fraction of the reference stage (row-normalised)", OUT_NORM,
         "row-normalised: each row sums to 1; columns do not",
         col_labels)

    # 图注建议：
    # Fig. 9.1 (a) | Confusion matrix between YASA stages and K-means clusters,
    #   unnormalised counts. Columns are clusters, reordered so that column k is
    #   the cluster matched to stage k by the Hungarian algorithm.
    # Fig. 9.1 (b) | The same matrix normalised within each reference stage:
    #   each row sums to 1, so a cell gives the fraction of epochs of that stage
    #   assigned to each cluster. Columns do not sum to 1: the column sum is
    #   sum_s P(cluster | stage_s), which is close to 1 when the cluster draws from
    #   a single stage and approaches 5 when it draws equally from all five.


if __name__ == "__main__":
    main()
