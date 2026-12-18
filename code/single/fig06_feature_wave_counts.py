# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 06：SSSM 特征波逐夜计数
# ------------------------------------------------------------
# 正文对应：Results §3.4 / Table 3
# 图样式沿用：code/fig01_single_channel_structure.py 的图 6
#
# 每个子图 = 一类特征波（3-s 窗口计数），纵轴为该夜计数。
# 柱 = 当夜计数；黑线 = 7 夜居中滚动均值；红虚线 = 全期均值；
# 右上角标注跨夜 CV。
#
# 图例：全图只设一个，置于图顶外侧（不在各子图重复）
#
# 口径与其他单图脚本一致：
#   起始点 = 连续 10 个非清醒 epoch（5 min）；末端裁剪；
#   段间空白窗按 Background(5) 填充，不计入这六类
#
# 输出：fig/06_feature_wave_counts.png
# 运行：python fig06_feature_wave_counts.py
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
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

warnings.filterwarnings("ignore")

# ============================================================
# 路径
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
WINDOWS_PER_EPOCH = 10    # 30 s / 3 s
MIN_NONWAKE = 10          # 起始点：连续 10 个非清醒 epoch = 5 min
TRIM_END = True           # 末端裁剪到最后一个非清醒 epoch
NIGHTS = None             # 如需限定夜晚，例如 [1, 2, 3]；None = 全部
OUT_NAME = "06_feature_wave_counts.png"

STAGE_ORDER = ["W", "N1", "N2", "N3", "R"]
STAGE_CODE = {"W": 0, "N1": 1, "N2": 2, "N3": 3, "R": 4}
_STAGE_MAP = {"WAKE": "W", "W": "W", "N1": "N1", "N2": "N2", "N3": "N3",
              "REM": "R", "R": "R"}
NON_WAKE_CODES = (1, 2, 3, 4)

# SSSM 类别顺序（模型自身顺序）
WAVE_LABELS = {0: "Spindle", 1: "K-complex", 2: "Slow wave",
               3: "Sawtooth", 4: "Vertex Sharp", 5: "Background", 6: "Arousal"}
WAVES_PLOT = ["Spindle", "Slow wave", "K-complex", "Sawtooth", "Vertex Sharp", "Arousal"]
WAVE_COLORS = {"Spindle": "#377eb8", "Slow wave": "#4daf4a", "K-complex": "#984ea3",
               "Sawtooth": "#ff7f00", "Vertex Sharp": "#a65628", "Arousal": "#f781bf"}
NAME_TO_CODE = {v: k for k, v in WAVE_LABELS.items()}

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 11, "axes.titlesize": 11,
    "legend.fontsize": 10, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def find_sleep_onset(codes: np.ndarray, min_nonwake: int = MIN_NONWAKE) -> int:
    run = 0
    for i, c in enumerate(codes):
        run = run + 1 if c in NON_WAKE_CODES else 0
        if run >= min_nonwake:
            return i - min_nonwake + 1
    return 0


def find_sleep_end(codes: np.ndarray) -> int:
    idx = np.where(np.isin(codes, NON_WAKE_CODES))[0]
    return int(idx[-1]) if idx.size else len(codes) - 1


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
        waves = np.asarray(feats["feature_waves"]).ravel().astype(np.int8)

        night_files.setdefault(night, []).append({
            "suffix": suffix, "datetime": dt, "codes": codes, "waves": waves,
            "n_epochs": len(codes),
        })
        del feats

    rows = []
    for night, files in sorted(night_files.items()):
        if NIGHTS is not None and night not in NIGHTS:
            continue
        files.sort(key=lambda x: x["datetime"])

        seq, wseq, prev_end = [], [], None
        for f in files:
            if prev_end is not None:
                gap = (f["datetime"] - prev_end).total_seconds()
                if gap > 0:
                    gap_ep = int(np.ceil(gap / EPOCH_SEC))
                    seq.extend([0] * gap_ep)                       # 段间空白按清醒
                    wseq.append(np.full(gap_ep * WINDOWS_PER_EPOCH, 5, dtype=np.int8))
            seq.extend(f["codes"].tolist())
            wseq.append(f["waves"])
            prev_end = f["datetime"] + pd.Timedelta(seconds=f["n_epochs"] * EPOCH_SEC)

        codes = np.array(seq, dtype=np.int8)
        waves = np.concatenate(wseq)
        onset = find_sleep_onset(codes)
        end = find_sleep_end(codes) if TRIM_END else len(codes) - 1
        waves_keep = waves[onset * WINDOWS_PER_EPOCH:(end + 1) * WINDOWS_PER_EPOCH]

        rec = {"night": night, "date": files[0]["datetime"].normalize()}
        for w in WAVES_PLOT:
            rec[w] = int(np.sum(waves_keep == NAME_TO_CODE[w]))
        rows.append(rec)

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df["night_index"] = np.arange(1, len(df) + 1)
    return df


def main():
    df = load_nights()
    if df.empty:
        raise SystemExit("未读到任何夜晚，请检查 PKL_DIR")

    print("=" * 60)
    print(f"夜晚数 : {len(df)}")
    for w in WAVES_PLOT:
        v = df[w].values.astype(float)
        print(f"  {w:<14s} mean={v.mean():8.1f}  CV={v.std(ddof=1) / v.mean():.3f}")
    print("=" * 60)

    x = df["night_index"].values
    fig, axes = plt.subplots(3, 2, figsize=(13, 9.5), sharex=True)
    axes = axes.ravel()

    for ax, w in zip(axes, WAVES_PLOT):
        vals = df[w].values.astype(float)
        ax.bar(x, vals, color=WAVE_COLORS[w], alpha=0.85, width=0.85)
        ax.plot(x, pd.Series(vals).rolling(7, center=True, min_periods=1).mean(),
                color="k", lw=1.2)
        ax.axhline(vals.mean(), color="crimson", ls="--", lw=0.8, alpha=0.85)

        cv = vals.std(ddof=1) / vals.mean() if vals.mean() else np.nan
        ax.text(0.98, 0.93, f"CV = {cv:.2f}", transform=ax.transAxes,
                ha="right", va="top", fontsize=9, color="#333")
        ax.set_title(w, fontweight="bold")
        ax.set_ylabel("Window count")
        ax.set_xlim(0.5, len(x) + 0.5)
        ax.margins(y=0.18)
        ax.grid(axis="y", alpha=0.2, lw=0.4)
        ax.spines[["top", "right"]].set_visible(False)

    for ax in axes[-2:]:
        ax.set_xlabel("Night index")

    # 全图唯一图例：置于图顶外侧，不占用任何子图空间
    handles = [Patch(facecolor="#9e9e9e", alpha=0.85, label="Count per night"),
               Line2D([0], [0], color="k", lw=1.2, label="7-night running mean"),
               Line2D([0], [0], color="crimson", ls="--", lw=0.9, label="Overall mean")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.985),
               ncol=3, frameon=False)

    # 图内不放总标题（投稿体例）；图注建议：
    # "Fig. 6 | Night-by-night counts of SSSM-detected characteristic waves.
    #  Counts are 3-s windows assigned to each class within the sleep period.
    #  Black lines are 7-night running means; red dashed lines are overall means;
    #  CV is the cross-night coefficient of variation."

    out_path = OUT / OUT_NAME
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
