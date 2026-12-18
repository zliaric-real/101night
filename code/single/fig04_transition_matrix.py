# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 04：睡眠分期转换矩阵（仅相对值 / 条件概率）
# ------------------------------------------------------------
# 正文对应：Results §3.3 / Table 2
# 图样式沿用：code/fig01_single_channel_structure.py 的图 4 右栏
#   （原图左栏为计数矩阵，本脚本按需求只保留相对值版本）
#
# 口径与前两个单图脚本一致：
#   起始点 = 连续 10 个非清醒 epoch（5 min）；末端裁剪到最后 1 个非清醒 epoch
#   转换只在同一夜晚内部统计，不跨夜
#
# 输出：fig/04_transition_matrix.png
# 运行：python fig04_transition_matrix.py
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
OUT_NAME = "04_transition_matrix.png"

STAGE_ORDER = ["W", "N1", "N2", "N3", "R"]
STAGE_FULL = {"W": "Wake", "N1": "N1", "N2": "N2", "N3": "N3", "R": "REM"}
STAGE_CODE = {"W": 0, "N1": 1, "N2": 2, "N3": 3, "R": 4}
_STAGE_MAP = {"WAKE": "W", "W": "W", "N1": "N1", "N2": "N2", "N3": "N3",
              "REM": "R", "R": "R"}
NON_WAKE_CODES = (1, 2, 3, 4)

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 12, "axes.titlesize": 13,
    "xtick.labelsize": 10, "ytick.labelsize": 10,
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

    seqs = {}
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
        seqs[night] = codes[onset: end + 1]
    return seqs


def main():
    seqs = load_nights()
    if not seqs:
        raise SystemExit("未读到任何夜晚，请检查 PKL_DIR")

    cnt = np.zeros((5, 5), dtype=int)
    for codes in seqs.values():
        a, b = codes[:-1], codes[1:]
        ok = (a >= 0) & (b >= 0)                  # 跳过未识别标签
        np.add.at(cnt, (a[ok], b[ok]), 1)

    n_pairs = int(cnt.sum())
    prop = cnt / np.maximum(cnt.sum(axis=1, keepdims=True), 1) * 100.0
    total_h = sum(len(c) for c in seqs.values()) * EPOCH_SEC / 3600
    n_change = int(n_pairs - np.trace(cnt))

    print("=" * 60)
    print(f"夜晚数     : {len(seqs)}")
    print(f"睡眠期总长 : {total_h:.1f} h")
    print(f"epoch 对   : {n_pairs:,}")
    print(f"阶段转换   : {n_change:,}  ({n_change / total_h:.1f} /h)")
    print("=" * 60)

    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    im = ax.imshow(prop, cmap="Reds", vmin=0, vmax=100)

    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{prop[i, j]:.1f}", ha="center", va="center",
                    fontsize=10,
                    color="white" if prop[i, j] > 60 else "black")

    labels = [STAGE_FULL[s] for s in STAGE_ORDER]
    ax.set_xticks(range(5)); ax.set_yticks(range(5))
    ax.set_xticklabels(labels); ax.set_yticklabels(labels)
    ax.set_xlabel("To")
    ax.set_ylabel("From")

    cb = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.set_label("Transition probability (%)")

    # 图内不放标题（投稿体例）；图注建议：
    # "Fig. 4 | Night-to-night stage-transition probabilities. Cell (i, j) is the
    #  probability that an epoch in stage i is followed by stage j, computed within
    #  the sleep period and pooled over all nights; rows sum to 100%."

    out_path = OUT / OUT_NAME
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
