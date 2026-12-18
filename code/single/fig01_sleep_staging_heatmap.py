# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 01：睡眠分期热力图
# ------------------------------------------------------------
# 正文对应：Methods §2.4（睡眠期规则）、Results §3.1–3.2（Table 1 口径）
# 图样式沿用：code/fig01_single_channel_structure.py 的图 1
#
# 与母脚本唯一的实质性差别：
#   起始点判据由 6 个连续非清醒 epoch（3 min）改为 10 个（5 min），
#   与 Methods §2.4 的表述一致。
# 另按 Methods §3.1 增加"末端裁剪到最后一个非清醒 epoch"
#   （TRIM_END = True，可关掉以复现旧图口径）。
#
# 输出：fig/01_sleep_staging_heatmap.png
# 运行：conda activate eeg_101night && python fig01_sleep_staging_heatmap.py
# 说明：会覆盖同名旧图；旧图可由 code/fig01_single_channel_structure.py 复现。
# ============================================================
from __future__ import annotations

import pickle
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

warnings.filterwarnings("ignore")

# ============================================================
# 路径：本文件位于 paper/code/single/，数据在 paper/data/，图在 paper/fig/
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
PKL_DIR = DATA / "pkl" / "features_pkl_3"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)

# ============================================================
# 参数
# ============================================================
EPOCH_SEC = 30
MIN_NONWAKE = 10          # ★ 起始点规则：连续 10 个非清醒 epoch = 5 min
TRIM_END = True           # 末端裁剪到最后一个非清醒 epoch（Methods §3.1）
NIGHTS = None             # 如需限定夜晚，例如 [1, 2, 3]；None = 全部
OUT_NAME = "01_sleep_staging_heatmap.png"

STAGE_ORDER = ["W", "N1", "N2", "N3", "R"]
STAGE_FULL = {"W": "Wake", "N1": "N1", "N2": "N2", "N3": "N3", "R": "REM"}
STAGE_COLORS = {"W": "#d62728",    # 清醒 = 红
                "N1": "#9ecae1",   # 浅蓝
                "N2": "#3182bd",   # 中蓝
                "N3": "#08306b",   # 深蓝
                "R": "#ffd92f"}    # REM = 黄
STAGE_CODE = {"W": 0, "N1": 1, "N2": 2, "N3": 3, "R": 4}

# 原始标签 -> 统一代码；未识别（ART / UNS 等）记为 -1
_STAGE_MAP = {"WAKE": "W", "W": "W", "N1": "N1", "N2": "N2", "N3": "N3",
              "REM": "R", "R": "R"}
NON_WAKE_CODES = (1, 2, 3, 4)

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 12, "axes.titlesize": 13,
    "xtick.labelsize": 9, "ytick.labelsize": 9,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


# ============================================================
# 起始点：第一个"连续 min_nonwake 个非清醒 epoch"的起点
#   未识别标签(-1)不算作非清醒，会打断连续段（保守处理）
# ============================================================
def find_sleep_onset(codes: np.ndarray, min_nonwake: int = MIN_NONWAKE) -> int:
    run = 0
    for i, c in enumerate(codes):
        run = run + 1 if c in NON_WAKE_CODES else 0
        if run >= min_nonwake:
            return i - min_nonwake + 1
    return 0


def find_sleep_end(codes: np.ndarray) -> int:
    """最后一个非清醒 epoch 的下标；若没有则返回最后一个下标"""
    idx = np.where(np.isin(codes, NON_WAKE_CODES))[0]
    return int(idx[-1]) if idx.size else len(codes) - 1


# ============================================================
# 读取并拼接
# ============================================================
def load_nights():
    night_files: dict[int, list[dict]] = {}
    for pkl_path in sorted(PKL_DIR.glob("features_night*.pkl")):
        m = re.search(r"night(\d+)(?:_([a-z]))?\.pkl$", pkl_path.name)
        if not m:
            continue
        night, suffix = int(m.group(1)), (m.group(2) or "")
        with open(pkl_path, "rb") as fh:
            feats = pickle.load(fh)

        dt = pd.Timestamp(feats["recording_date"]["datetime"]).tz_localize(None)
        raw = [str(s).upper() for s in feats["sleep_stages"]["stages"].values]
        codes = np.array([STAGE_CODE.get(_STAGE_MAP.get(s, ""), -1) for s in raw],
                         dtype=np.int8)

        night_files.setdefault(night, []).append({
            "suffix": suffix, "datetime": dt, "codes": codes, "n_epochs": len(codes),
        })
        del feats

    records = []
    for night, files in sorted(night_files.items()):
        if NIGHTS is not None and night not in NIGHTS:
            continue
        files.sort(key=lambda x: x["datetime"])

        seq, prev_end = [], None
        gap_epochs = 0
        for f in files:
            if prev_end is not None:
                gap = (f["datetime"] - prev_end).total_seconds()
                if gap > 0:
                    gap_ep = int(np.ceil(gap / EPOCH_SEC))
                    seq.extend([0] * gap_ep)          # 段间空白按清醒
                    gap_epochs += gap_ep
            seq.extend(f["codes"].tolist())
            prev_end = f["datetime"] + pd.Timedelta(seconds=f["n_epochs"] * EPOCH_SEC)

        codes = np.array(seq, dtype=np.int8)
        onset = find_sleep_onset(codes)
        end = find_sleep_end(codes) if TRIM_END else len(codes) - 1
        keep = codes[onset: end + 1]                  # 睡眠期

        n_all, n_keep = len(codes), len(keep)
        sleep_ep = int(np.sum(np.isin(keep, NON_WAKE_CODES)))
        records.append({
            "night": night,
            "date": files[0]["datetime"].normalize(),
            "n_segments": len(files),
            "gap_epochs": gap_epochs,
            "onset_epoch": onset,
            "end_trim_epoch": n_all - 1 - end,
            "total_epochs": n_keep,
            "unscored_epochs": int(np.sum(keep < 0)),
            "sleep_epochs": sleep_ep,
            "sleep_hours": sleep_ep * EPOCH_SEC / 3600,
            "period_hours": n_keep * EPOCH_SEC / 3600,
            "codes": keep,
        })

    df = pd.DataFrame([{k: v for k, v in r.items() if k != "codes"} for r in records])
    df = df.sort_values("date").reset_index(drop=True)
    seqs = {r["night"]: r["codes"] for r in records}
    return df, seqs


# ============================================================
# 主流程
# ============================================================
def main():
    df, seqs = load_nights()
    if df.empty:
        raise SystemExit("未读到任何夜晚，请检查 PKL_DIR")

    # ---- 质控与口径摘要（便于与正文 74,752 epochs / 7.24 h / 6.45 h 对照）----
    print("=" * 72)
    print(f"数据源      : {PKL_DIR}")
    print(f"起始点规则  : 连续 {MIN_NONWAKE} 个非清醒 epoch "
          f"({MIN_NONWAKE * EPOCH_SEC / 60:.0f} min)")
    print(f"末端裁剪    : {'是' if TRIM_END else '否'}")
    print(f"夜晚数      : {len(df)}（多段夜: "
          + ", ".join(f"N{r.night}({r.n_segments})" for r in df.itertuples()
                      if r.n_segments > 1) + "）")
    missing = sorted(set(range(1, 102)) - set(df["night"].astype(int)))
    print(f"缺失夜号    : {missing if missing else '无'}")
    print(f"总 epoch    : {int(df['total_epochs'].sum()):,}"
          f"（起点共裁 {int(df['onset_epoch'].sum()):,}，"
          f"末端共裁 {int(df['end_trim_epoch'].sum()):,}）")
    print(f"未识别 epoch: {int(df['unscored_epochs'].sum()):,}")
    print(f"睡眠期      : {df['period_hours'].mean():.2f} ± {df['period_hours'].std(ddof=1):.2f} h"
          f"（范围 {df['period_hours'].min():.2f}–{df['period_hours'].max():.2f}）")
    print(f"TST         : {df['sleep_hours'].mean():.2f} ± {df['sleep_hours'].std(ddof=1):.2f} h")
    print("-" * 72)
    for _s in STAGE_ORDER:
        pct = np.mean([np.mean(seqs[n] == STAGE_CODE[_s]) * 100 for n in df["night"]])
        print(f"  {STAGE_FULL[_s]:>5}: {pct:5.1f}%", end="")
    print("\n" + "=" * 72)

    # ---- 热力图 ----
    mat = np.full((len(df), int(df["total_epochs"].max())), np.nan)
    for i, r in enumerate(df.itertuples()):
        codes = seqs[int(r.night)]
        mat[i, :len(codes)] = codes

    has_unscored = np.nanmin(mat) < 0
    if has_unscored:
        cmap = ListedColormap(["#bdbdbd"] + [STAGE_COLORS[s] for s in STAGE_ORDER])
        ticks = [-1, 0, 1, 2, 3, 4]
        tick_labels = ["Unscored"] + [STAGE_FULL[s] for s in STAGE_ORDER]
        vmin, vmax = -1, 4
    else:
        cmap = ListedColormap([STAGE_COLORS[s] for s in STAGE_ORDER])
        ticks = [0, 1, 2, 3, 4]
        tick_labels = [STAGE_FULL[s] for s in STAGE_ORDER]
        vmin, vmax = 0, 4

    fig, ax = plt.subplots(figsize=(24, 0.22 * len(df) + 2))
    im = ax.imshow(mat, cmap=cmap, aspect="auto", interpolation="none",
                   vmin=vmin, vmax=vmax)

    ax.set_yticks(range(len(df)))
    ax.set_yticklabels([f"{r.date:%m-%d} N{r.night}"
                        + (f" [{r.n_segments}seg]" if r.n_segments > 1 else "")
                        for r in df.itertuples()], fontsize=6)

    ncol = mat.shape[1]
    th = np.arange(0, ncol * EPOCH_SEC / 3600 + 1, 2)
    ax.set_xticks((th * 3600 / EPOCH_SEC).astype(int))
    ax.set_xticklabels([f"{int(h)}h" for h in th])
    ax.set_xlabel("Time from sleep onset")
    ax.set_ylabel("Recording date")
    # 图内不放标题（投稿体例）；图注建议：
    # "Fig. 1 | Sleep staging across 88 nights. Each row is one night, ordered by
    #  recording date; each column is one 30-s epoch relative to the first epoch of
    #  the sleep period (onset = ten consecutive non-wake epochs, 5 min). Colour
    #  denotes the YASA stage assigned to E21 (Fz) and E248 (EOG). White areas
    #  indicate no data."

    cb = plt.colorbar(im, ax=ax, ticks=ticks)
    cb.ax.set_yticklabels(tick_labels)
    cb.set_label("Stage")

    out_path = OUT / OUT_NAME
    for _ext in (".png", ".pdf"):          # pdf 为矢量版，便于后期编辑
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
