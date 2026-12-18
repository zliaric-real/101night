# -*- coding: utf-8 -*-
# ============================================================
# 经典睡眠周期特征提取（Feinberg & Floyd 口径）
# ------------------------------------------------------------
# 定义：
#   * 分析窗口 = 睡眠期（首个连续 10 个非清醒 epoch 起，至最后一个非清醒 epoch）
#   * 一个周期 = 从一段 NREM 的第一个 N2/N3 epoch 起，
#                到其后第一个合格 REM 期的最后一个 REM epoch 止
#   * REM 期最短 2 min（4 epoch）；REM 内部允许被 <=5 min 的 NREM 打断后合并
#   * 末尾无合格 REM 的周期：截断到最后一个 NREM epoch，计为 incomplete 并**计入**
#   * 周期内遇到 >=10 min 的觉醒：在当前 NREM 处截断为 incomplete
#   * 周期最短 15 min，更短的视为碎片，丢弃并计数
#
# 输入：data/pkl/features_pkl_3/features_night{N}*.pkl
# 输出：data/cycles/{cycles.csv, per_night.csv, summary.json}
#
# 运行：python cycle_features.py
# ============================================================
from __future__ import annotations

import glob
import json
import os
import pickle
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as ss

warnings.filterwarnings("ignore")

# ============================================================
# 路径与参数
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
PDIR = DATA / "pkl" / "features_pkl_3"
OUT = DATA / "cycles"
OUT.mkdir(parents=True, exist_ok=True)

EPOCH_S = 30.0
RUN_ONSET = 10          # 5 min 入睡判据
REM_MIN = 4             # 2 min
BRIDGE = 10             # 5 min：REM 内部允许的 NREM 打断
WAKE_BREAK = 20         # 10 min：觉醒 >=10 min 终结当前周期
MIN_CYCLE = 30          # 15 min：更短的周期视为碎片
STITCHED = (27, 34, 95)
WAKE_LIKE = ("WAKE", "ART", "UNS")
NREM = ("N1", "N2", "N3")
STAGE_ORDER = ("WAKE", "N1", "N2", "N3", "REM")


# ============================================================
# 载入
# ============================================================
def load_stages(path):
    with open(path, "rb") as f:
        d = pickle.load(f)
    raw = d["sleep_stages"]
    if isinstance(raw, dict):
        raw = raw["stages"]
    st = np.array([str(v).upper() for v in np.asarray(raw).ravel()])
    date = str(d.get("recording_date", ""))
    return st, date


def sleep_window(st):
    nz = ~np.isin(st, WAKE_LIKE)
    run, onset = 0, None
    for i, v in enumerate(nz):
        run = run + 1 if v else 0
        if run >= RUN_ONSET:
            onset = i - RUN_ONSET + 1
            break
    if onset is None:
        return 0, len(st)
    idx = np.flatnonzero(nz[onset:])
    end = onset + int(idx[-1]) + 1 if idx.size else len(st)
    return onset, end


# ============================================================
# 周期检测
# ============================================================
def rem_period(st, j):
    """从 st[j]=='REM' 起，返回 (最后一个 REM 的索引, 该期内 REM epoch 数)"""
    last, k, gap = j, j, 0
    while k + 1 < len(st):
        nxt = st[k + 1]
        if nxt == "REM":
            k += 1
            last = k
            gap = 0
        elif nxt in NREM and gap < BRIDGE:
            k += 1
            gap += 1
        else:
            break
    n_rem = int(np.sum(st[j:last + 1] == "REM"))
    return last, n_rem


def detect_cycles(st):
    """返回 [(start, end, complete), ...]，索引相对传入序列"""
    n = len(st)
    out = []
    i = 0
    while i < n:
        if st[i] not in ("N2", "N3"):
            i += 1
            continue
        s = i
        last_nrem = s
        j = s
        end, complete = None, False
        while j < n:
            if st[j] in NREM:
                last_nrem = j
                j += 1
                continue
            if st[j] == "REM":
                r_end, n_rem = rem_period(st, j)
                if n_rem >= REM_MIN:
                    end, complete = r_end, True
                    break
                j = r_end + 1          # 过短的 REM 跳过，继续找
                continue
            # 觉醒段
            k = j
            while k < n and st[k] in WAKE_LIKE:
                k += 1
            if k - j >= WAKE_BREAK:
                end, complete = last_nrem, False
                break
            j = k
        if end is None:
            end, complete = last_nrem, False
        out.append((s, end, complete))
        i = end + 1
    return out


# ============================================================
# 主流程
# ============================================================
def main():
    files = sorted(glob.glob(str(PDIR / "features_night*.pkl")))
    groups = {}
    for p in files:
        m = re.search(r"night(\d+)", os.path.basename(p))
        if m:
            groups.setdefault(int(m.group(1)), []).append(p)
    for n in STITCHED:
        groups.pop(n, None)
    print(f"[载入] {len(files)} 个 pkl -> 分析 {len(groups)} 夜（排除拼接夜 {list(STITCHED)}）")

    rows, nightly, dropped = [], [], 0
    for night in sorted(groups):
        ps = sorted(groups[night], key=lambda x: os.path.basename(x))
        sts, dates = [], []
        for p in ps:
            st, dt = load_stages(p)
            sts.append(st)
            dates.append(dt)
        st = sts[0]
        if len(sts) > 1:
            order = np.argsort(dates) if all(dates) else np.arange(len(sts))
            st = np.concatenate([sts[i] for i in order])

        a, b = sleep_window(st)
        st = st[a:b]
        if len(st) < 60:
            continue

        cyc = detect_cycles(st)
        kept = []
        for (s0, e0, complete) in cyc:
            dur = (e0 - s0 + 1) * EPOCH_S / 60.0
            if dur < MIN_CYCLE:
                dropped += 1
                continue
            seg = st[s0:e0 + 1]
            cnt = {k: int(np.sum(seg == k)) for k in STAGE_ORDER}
            kept.append({
                "night": night, "cycle_idx": len(kept) + 1,
                "start_min": s0 * EPOCH_S / 60.0,
                "end_min": (e0 + 1) * EPOCH_S / 60.0,
                "dur_min": dur,
                "wake_min": cnt["WAKE"] * EPOCH_S / 60.0,
                "n1_min": cnt["N1"] * EPOCH_S / 60.0,
                "n2_min": cnt["N2"] * EPOCH_S / 60.0,
                "n3_min": cnt["N3"] * EPOCH_S / 60.0,
                "rem_min": cnt["REM"] * EPOCH_S / 60.0,
                "complete": bool(complete),
            })
            if complete is False:
                # REM 之前的 NREM 时长（对不完整周期无意义，记 NaN）
                kept[-1]["nrem_before_rem_min"] = np.nan
            else:
                first_rem = s0 + int(np.argmax(st[s0:e0 + 1] == "REM"))
                kept[-1]["nrem_before_rem_min"] = (first_rem - s0) * EPOCH_S / 60.0

        if not kept:
            continue
        rows.extend(kept)

        durs = np.array([c["dur_min"] for c in kept])
        idx = np.arange(1, len(durs) + 1)
        slope = (float(np.polyfit(idx, durs, 1)[0])
                 if len(durs) >= 3 else np.nan)
        nightly.append({
            "night": night,
            "sleep_period_h": len(st) * EPOCH_S / 3600.0,
            "n_cycles": len(kept),
            "n_complete": int(sum(c["complete"] for c in kept)),
            "dur_mean": float(durs.mean()),
            "dur_median": float(np.median(durs)),
            "dur_sd": float(durs.std(ddof=1)) if len(durs) > 1 else np.nan,
            "dur_first": float(durs[0]),
            "dur_last": float(durs[-1]),
            "dur_cv_within": float(durs.std(ddof=1) / durs.mean())
                              if len(durs) >= 3 else np.nan,
            "slope_dur_vs_idx": slope,
            "cycles_per_h": len(kept) / (len(st) * EPOCH_S / 3600.0),
            "rem_min_total": float(sum(c["rem_min"] for c in kept)),
        })

    cyc_df = pd.DataFrame(rows)
    pn = pd.DataFrame(nightly).sort_values("night").reset_index(drop=True)
    cyc_df.to_csv(OUT / "cycles.csv", index=False, encoding="utf-8-sig")
    pn.to_csv(OUT / "per_night.csv", index=False, encoding="utf-8-sig")

    # ---------------- 汇总 ----------------
    def cv(x):
        x = np.asarray(x, float)
        x = x[np.isfinite(x)]
        return float(x.std(ddof=1) / abs(x.mean())) if len(x) > 1 else np.nan

    def rho(x):
        d = pn.dropna(subset=[x])
        return ss.spearmanr(d.night.values.astype(float), d[x].values)

    out = {
        "n_nights": int(len(pn)),
        "n_cycles": int(len(cyc_df)),
        "n_incomplete": int((~cyc_df.complete).sum()),
        "dropped_short_cycles": int(dropped),
        "dur_mean_min": float(cyc_df.dur_min.mean()),
        "dur_sd_min": float(cyc_df.dur_min.std(ddof=1)),
        "dur_median_min": float(cyc_df.dur_min.median()),
        "cycles_per_night_mean": float(pn.n_cycles.mean()),
        "cv_n_cycles": cv(pn.n_cycles),
        "cv_dur_mean": cv(pn.dur_mean),
        "cv_dur_first": cv(pn.dur_first),
        "within_night_cv_median": float(np.nanmedian(pn.dur_cv_within)),
        "within_night_cv_n_nights": int(pn.dur_cv_within.notna().sum()),
        "slope_dur_vs_idx_median": float(np.nanmedian(pn.slope_dur_vs_idx)),
        "drift_rho_n_cycles": float(rho("n_cycles").statistic),
        "drift_p_n_cycles": float(rho("n_cycles").pvalue),
        "drift_rho_dur_mean": float(rho("dur_mean").statistic),
        "drift_p_dur_mean": float(rho("dur_mean").pvalue),
        "params": {"onset_run": RUN_ONSET, "rem_min_epoch": REM_MIN,
                   "bridge_epoch": BRIDGE, "wake_break_epoch": WAKE_BREAK,
                   "min_cycle_min": MIN_CYCLE * EPOCH_S / 60.0,
                   "stitched_excluded": list(STITCHED)},
    }
    with open(OUT / "summary.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"\n夜数 {len(pn)} | 周期 {len(cyc_df)}（完整 {len(cyc_df)-out['n_incomplete']}，"
          f"不完整 {out['n_incomplete']}）| 丢弃过短周期 {dropped}")
    print(f"周期时长 {out['dur_mean_min']:.1f} ± {out['dur_sd_min']:.1f} min "
          f"(中位 {out['dur_median_min']:.1f})")
    print(f"每夜周期数 {out['cycles_per_night_mean']:.2f} | 跨夜 CV: "
          f"n_cycles {out['cv_n_cycles']:.3f}, dur_mean {out['cv_dur_mean']:.3f}, "
          f"dur_first {out['cv_dur_first']:.3f}")
    print(f"夜内 CV 中位 {out['within_night_cv_median']:.3f} "
          f"({out['within_night_cv_n_nights']} 夜, >=3 周期)")
    print(f"漂移: n_cycles ρ={out['drift_rho_n_cycles']:+.3f} "
          f"(p={out['drift_p_n_cycles']:.3f}) | "
          f"dur_mean ρ={out['drift_rho_dur_mean']:+.3f} (p={out['drift_p_dur_mean']:.3f})")
    print(f"[saved] {OUT}\\cycles.csv / per_night.csv / summary.json")


if __name__ == "__main__":
    main()
