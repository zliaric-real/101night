# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 03：各分期绝对时长（分钟）逐夜堆叠图
# ------------------------------------------------------------
# 正文对应：Results §3.2 / Table 1（睡眠期口径）
# 图样式沿用：code/fig01_single_channel_structure.py 的图 3
#
# 口径与 fig01_sleep_staging_heatmap.py 完全一致：
#   起始点 = 连续 10 个非清醒 epoch（5 min）；末端裁剪到最后 1 个非清醒 epoch
# 配色与分期热力图一致：Wake 红 / N1 浅蓝 / N2 中蓝 / N3 深蓝 / REM 黄
#
# 输出：fig/03_stage_duration_absolute.png
# 运行：python fig03_stage_duration_absolute.py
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

warnings.filterwarnings("ignore")

# ============================================================
# 路径：本文件位于 paper/code/single/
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
MIN_NONWAKE = 10          # 起始点：连续 10 个非清醒 epoch = 5 min
TRIM_END = True           # 末端裁剪到最后一个非清醒 epoch
NIGHTS = None             # 如需限定夜晚，例如 [1, 2, 3]；None = 全部
OUT_NAME = "03_stage_duration_absolute.png"

STAGE_ORDER = ["W", "N1", "N2", "N3", "R"]
STAGE_FULL = {"W": "Wake", "N1": "N1", "N2": "N2", "N3": "N3", "R": "REM"}
STAGE_COLORS = {"W": "#d62728",    # 清醒 = 红
                "N1": "#9ecae1",   # 浅蓝
                "N2": "#3182bd",   # 中蓝
                "N3": "#08306b",   # 深蓝
                "R": "#ffd92f"}    # REM = 黄
STAGE_CODE = {"W": 0, "N1": 1, "N2": 2, "N3": 3, "R": 4}
_STAGE_MAP = {"WAKE": "W", "W": "W", "N1": "N1", "N2": "N2", "N3": "N3",
              "REM": "R", "R": "R"}
NON_WAKE_CODES = (1, 2, 3, 4)

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 12, "axes.titlesize": 13,
    "legend.fontsize": 9, "xtick.labelsize": 9, "ytick.labelsize": 9,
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
        for f in files:
            if prev_end is not None:
                gap = (f["datetime"] - prev_end).total_seconds()
                if gap > 0:
                    seq.extend([0] * int(np.ceil(gap / EPOCH_SEC)))   # 段间空白按清醒
            seq.extend(f["codes"].tolist())
            prev_end = f["datetime"] + pd.Timedelta(seconds=f["n_epochs"] * EPOCH_SEC)

        codes = np.array(seq, dtype=np.int8)
        onset = find_sleep_onset(codes)
        end = find_sleep_end(codes) if TRIM_END else len(codes) - 1
        keep = codes[onset: end + 1]

        rec = {"night": night, "date": files[0]["datetime"].normalize(),
               "n_segments": len(files), "total_epochs": len(keep),
               "full_epochs": len(codes)}
        for s in STAGE_ORDER:
            rec[f"{s}_epochs"] = int(np.sum(keep == STAGE_CODE[s]))
        records.append(rec)

    df = pd.DataFrame(records).sort_values("date").reset_index(drop=True)
    df["night_index"] = np.arange(1, len(df) + 1)
    return df


def main():
    df = load_nights()
    if df.empty:
        raise SystemExit("未读到任何夜晚，请检查 PKL_DIR")

    print("=" * 64)
    print(f"夜晚数   : {len(df)}")
    print(f"总 epoch : {int(df['total_epochs'].sum()):,}")
    print(f"睡眠期   : {df['total_epochs'].mul(EPOCH_SEC / 3600).mean():.2f} h")
    print("=" * 64)

    x = df["night_index"].values
    fig, ax = plt.subplots(figsize=(12, 4.5))

    bot = np.zeros(len(x))
    for s in STAGE_ORDER:
        v = df[f"{s}_epochs"].values * EPOCH_SEC / 60.0
        ax.fill_between(x, bot, bot + v, alpha=0.9, color=STAGE_COLORS[s],
                        label=STAGE_FULL[s], edgecolor="white", linewidth=0.3)
        bot += v

    ax.set_xlabel("Night index")
    ax.set_ylabel("Duration (min)")
    ax.set_xlim(1, len(x))
    y_top = bot.max() * 1.05
    ax.set_ylim(0, y_top)
    ax.legend(loc="upper right", ncol=5, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)

    # 图内不放标题（投稿体例）；图注建议：
    # "Fig. 3 | Absolute time spent in each sleep stage per night. Stacked bars sum
    #  to the sleep period of that night, which begins at the first run of ten
    #  consecutive non-wake epochs (5 min) and ends at the last non-wake epoch."

    out_path = OUT / OUT_NAME
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
