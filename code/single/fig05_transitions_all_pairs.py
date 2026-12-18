# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 05：全部 25 个分期转换的逐夜走势
# ------------------------------------------------------------
# 正文对应：Results §3.3（转换结构）
# 图样式沿用：code/fig01_single_channel_structure.py 的图 5
#
# 每个子图 = 一个转换（行=当前期，列=下一期），纵轴为该转换在当夜的
# 条件概率（%）= n(该转换) / n(当前期出现次数)。
# 黑色细线 = 7 夜居中滚动均值；红虚线 = 全期均值。
#
# 口径与其他单图脚本一致：
#   起始点 = 连续 10 个非清醒 epoch（5 min）；末端裁剪；转换不跨夜
#
# 输出：fig/05_transitions_all_pairs.png
# 运行：python fig05_transitions_all_pairs.py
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
MIN_NONWAKE = 10          # 起始点：连续 10 个非清醒 epoch = 5 min
TRIM_END = True           # 末端裁剪到最后一个非清醒 epoch
NIGHTS = None             # 如需限定夜晚，例如 [1, 2, 3]；None = 全部
OUT_NAME = "05_transitions_all_pairs.png"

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
    "font.size": 9, "font.family": "sans-serif",
    "axes.labelsize": 10, "axes.titlesize": 11,
    "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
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

    rows = []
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
        rows.append({"night": night, "date": files[0]["datetime"].normalize(),
                     "codes": codes[onset: end + 1]})

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df["night_index"] = np.arange(1, len(df) + 1)
    return df


def transition_pct(codes: np.ndarray, fi: int, ti: int) -> float:
    a, b = codes[:-1], codes[1:]
    ok = (a >= 0) & (b >= 0)
    a, b = a[ok], b[ok]
    denom = int(np.sum(a == fi))
    return float(np.sum((a == fi) & (b == ti)) / denom * 100) if denom else np.nan


def main():
    df = load_nights()
    if df.empty:
        raise SystemExit("未读到任何夜晚，请检查 PKL_DIR")

    print("=" * 60)
    print(f"夜晚数 : {len(df)}")
    print(f"睡眠期 : {df['codes'].map(len).mul(EPOCH_SEC / 3600).mean():.2f} h (平均)")
    print("=" * 60)

    x = df["night_index"].values
    fig, axes = plt.subplots(5, 5, figsize=(16, 13), sharex=True)
    axes = axes.ravel()

    idx = 0
    for fi, fname in enumerate(STAGE_ORDER):
        for ti, tname in enumerate(STAGE_ORDER):
            ax = axes[idx]
            vals = np.array([transition_pct(c, fi, ti) for c in df["codes"]])
            color = STAGE_COLORS[fname]

            if fi == ti:
                ax.fill_between(x, vals, alpha=0.45, color=color)
                ax.plot(x, vals, "-", color=color, lw=1)
            else:
                ax.bar(x, vals, color=color, alpha=0.85, width=0.85)

            roll = pd.Series(vals).rolling(7, center=True, min_periods=1).mean()
            ax.plot(x, roll, "k-", lw=1.1)
            ax.axhline(np.nanmean(vals), color="crimson", ls="--", lw=0.7, alpha=0.8)

            ax.set_title(f"{STAGE_FULL[fname]} → {STAGE_FULL[tname]}", fontsize=9)
            ax.text(0.02, 0.92, f"{np.nanmean(vals):.1f}%", transform=ax.transAxes,
                    fontsize=7, color="crimson", va="top")
            ax.grid(axis="y", alpha=0.2, lw=0.4)
            ax.tick_params(labelsize=6)
            ax.margins(x=0.01, y=0.15)
            idx += 1

    for ax in axes[-5:]:
        ax.set_xlabel("Night index")

    leg = [Line2D([0], [0], color="k", lw=1.2, label="7-night running mean"),
           Line2D([0], [0], color="crimson", ls="--", lw=0.9, label="overall mean")]
    fig.legend(handles=leg, loc="upper right", ncol=2, frameon=False, fontsize=9)

    # 图内不放总标题（投稿体例）；图注建议：
    # "Fig. 5 | Night-by-night probability of each of the 25 stage transitions.
    #  Each panel is one transition (row = current stage, column = next stage);
    #  the y axis is the conditional probability (%) for that night. Black lines
    #  are 7-night running means; red dashed lines are overall means."

    out_path = OUT / OUT_NAME
    fig.tight_layout(rect=(0, 0, 0.92, 0.97))
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
