# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 11：跨夜 CV 的累积收敛轨迹
# ------------------------------------------------------------
# 正文对应：Results §3.11（"几晚才稳"）/ Methods §2.11
#
# 每个指标：从第 2 晚开始，按录音日期顺序逐晚增加窗口，
#   CV(k) = |SD(x_1..x_k, ddof=1) / mean(x_1..x_k)|,  k = 2..N
# 图中每一行 = 一个指标；散点按 k 着色（窗口包含的夜数）；
#   灰竖线 = 该指标 CV 轨迹的中位数；红竖线 = k = N 时的 CV。
#
# 口径与其他单图脚本一致：起始点 = 连续 10 个非清醒 epoch（5 min）+ 末端裁剪
#
# 输出：fig/11_cv_cumulative_convergence.png
# 运行：python fig11_cv_cumulative_convergence.py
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

from _fig_shared import X_MIN, X_MAX, SYMLOG_LINTHRESH, ALPHA_BG, BINS_BG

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
OUT_NAME = "11_cv_cumulative_convergence.png"
CV_MODE = "sliding"       # "sliding" = 对全部 N-k+1 个连续窗取平均（与 Results §3.11 一致）
                          # "cumulative" = 只用从第 1 晚起的单个嵌套窗

STAGE_ORDER = ["W", "N1", "N2", "N3", "R"]
STAGE_FULL = {"W": "Wake", "N1": "N1", "N2": "N2", "N3": "N3", "R": "REM"}
STAGE_CODE = {"W": 0, "N1": 1, "N2": 2, "N3": 3, "R": 4}
_STAGE_MAP = {"WAKE": "W", "W": "W", "N1": "N1", "N2": "N2", "N3": "N3",
              "REM": "R", "R": "R"}
NON_WAKE_CODES = (1, 2, 3, 4)

# SSSM 特征波（模型自身类别顺序）
WINDOWS_PER_EPOCH = 10
WAVE_LABELS = {0: "Spindle", 1: "K-complex", 2: "Slow wave",
               3: "Sawtooth", 4: "Vertex Sharp", 5: "Background", 6: "Arousal"}
WAVES_PLOT = ["Spindle", "Slow wave", "K-complex", "Sawtooth", "Vertex Sharp", "Arousal"]
NAME_TO_CODE = {v: k for k, v in WAVE_LABELS.items()}

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 12, "legend.fontsize": 9,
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
        keep = codes[onset: end + 1]
        waves_keep = waves[onset * WINDOWS_PER_EPOCH:(end + 1) * WINDOWS_PER_EPOCH]

        rec = {"night": night, "date": files[0]["datetime"].normalize()}
        rec["tst"] = float(np.sum(np.isin(keep, NON_WAKE_CODES)) * EPOCH_SEC / 3600)
        for s in STAGE_ORDER:
            n_ep = float(np.sum(keep == STAGE_CODE[s]))
            rec[f"{s}_pct"] = n_ep / len(keep) * 100
            rec[f"{s}_min"] = n_ep * EPOCH_SEC / 60.0      # 绝对时长（分钟）
        for w in WAVES_PLOT:
            rec[w] = int(np.sum(waves_keep == NAME_TO_CODE[w]))
        rows.append(rec)

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    # 经典睡眠周期特征（cycle_features.py 产出；仅 84 夜，其余为 NaN）
    cyc_file = DATA / "cycles" / "per_night.csv"
    if cyc_file.exists():
        cyc = pd.read_csv(cyc_file)[["night", "n_cycles", "dur_mean"]]
        df = df.merge(cyc, on="night", how="left")
    else:
        df["n_cycles"] = np.nan
        df["dur_mean"] = np.nan
    return df


def sliding_cv(y: np.ndarray):
    """对每个 k，在所有 N-k+1 个连续窗上计算 CV 再取平均"""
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


def cumulative_cv(y: np.ndarray):
    n = len(y)
    ks = np.arange(2, n + 1)
    out = np.empty(len(ks))
    for i, k in enumerate(ks):
        w = y[:k]
        mu = w.mean()
        out[i] = abs(w.std(ddof=1) / mu) if mu else np.nan
    return ks, out


def main():
    df = load_nights()
    if df.empty:
        raise SystemExit("未读到任何夜晚，请检查 PKL_DIR")

    metrics = [("tst", "Total sleep time (h)")] + \
              [(f"{s}_min", f"{STAGE_FULL[s]} (min)") for s in STAGE_ORDER] + \
              [(f"{s}_pct", f"{STAGE_FULL[s]} (%)") for s in STAGE_ORDER] + \
              [("n_cycles", "Cycles per night"),
               ("dur_mean", "Cycle duration (min)")] + \
              [(w, f"{w} (count)") for w in WAVES_PLOT]

    fn = sliding_cv if CV_MODE == "sliding" else cumulative_cv
    recs = []
    for col, label in metrics:
        y = df[col].to_numpy(dtype=float)
        y = y[np.isfinite(y)]
        if len(y) < 3:
            continue
        ks, cvs = fn(y)
        k2, c2 = cumulative_cv(y)
        recs.append({"col": col, "label": label, "ks": ks, "cvs": cvs,
                     "n": len(y),
                     "final": cvs[-1], "median": np.nanmedian(cvs),
                     "cum_k2": c2[0], "cum_kN": c2[-1]})
    R = pd.DataFrame(recs).sort_values("final").reset_index(drop=True)

    print("=" * 78)
    print(f"夜晚数 N = {len(df)}   CV 定义 = {CV_MODE}")
    print(f"{'metric':24s} {'CV(k=2)':>9s} {'CV(k=N)':>9s} | {'嵌套窗 k=2':>10s} {'嵌套窗 k=N':>10s}")
    print("-" * 78)
    for r in R.itertuples():
        print(f"{r.label:24s} {r.cvs[0]:9.3f} {r.final:9.3f} | {r.cum_k2:10.3f} {r.cum_kN:10.3f}")
    rose = sum(1 for r in R.itertuples() if r.final > r.cvs[0])
    print("-" * 78)
    print(f"CV 随 k 上升的指标: {rose} / {len(R)}")
    print("=" * 78)

    fig, ax = plt.subplots(figsize=(12, max(5.6, 0.40 * len(R) + 1.6)))
    rng = np.random.default_rng(0)
    cmap = plt.get_cmap("viridis")
    kmin, kmax = 2, len(df)
    yj = 0.18

    allv = np.concatenate([r.cvs for r in R.itertuples()])
    # 全局统一坐标（与 fig12 完全一致）
    ax.set_xlim(X_MIN, X_MAX)
    ax.set_xscale("symlog", linthresh=SYMLOG_LINTHRESH, linscale=1.0)

    # --- CV 分档背景带：黄→橙→红，alpha 相同 ---
    for color, x0, x1 in BINS_BG:
        x0c = max(X_MIN, x0); x1c = min(X_MAX, x1)
        if x1c > x0c:
            ax.axvspan(x0c, x1c, color=color, alpha=ALPHA_BG, zorder=0)

    sc = None
    for yi, r in enumerate(R.itertuples()):
        jit = rng.uniform(-yj, yj, len(r.ks))
        sc = ax.scatter(r.cvs, yi + jit, c=r.ks, cmap=cmap, vmin=kmin, vmax=kmax,
                        s=14, alpha=0.8, edgecolors="none", zorder=3)
        ax.plot([np.nanmedian(r.cvs)] * 2, [yi - 0.3, yi + 0.3],
                color="#333", lw=1.5, zorder=4, solid_capstyle="butt")
        ax.plot([r.final] * 2, [yi - 0.3, yi + 0.3],
                color="crimson", lw=2.0, zorder=5, solid_capstyle="butt")
        ax.text(r.final, yi + 0.36, f"{r.final:.2f}", color="crimson",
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
    cb.set_label(f"Window length k (nights), k = 2…{len(df)}")

    leg = [Line2D([0], [0], color="crimson", lw=2, label="CV at k = N"),
           Line2D([0], [0], color="#333", lw=1.5, label="median of the CV trajectory")]
    ax.legend(handles=leg, loc="lower right", frameon=False)

    # 图内不放标题（投稿体例）；图注建议：
    # "Fig. 11 | Cross-night coefficient of variation as a function of window length.
    #  For each k, the CV is computed over every run of k consecutive nights and
    #  averaged across all N-k+1 windows; each point is one such window length,
    #  coloured by k. The red line marks CV at k = N, the grey line the median of
    #  the trajectory. CV increases with k for all six metrics, so the dispersion is
    #  not averaged away by adding nights."

    out_path = OUT / OUT_NAME
    fig.tight_layout()
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
