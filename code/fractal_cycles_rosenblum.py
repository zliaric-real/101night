# -*- coding: utf-8 -*-
# ============================================================
# 分型周期：按 Rosenblum et al. (2025) 原始参数复现
# ------------------------------------------------------------
# 与上一版（图 11 / aperiodic_cycles_analysis.py）的差别全部来自原文设定：
#   1) 斜率：现成的 0.3–35 Hz IRASA 斜率（原文 0.3–30，此处无法重算）
#   2) 符号：用 beta = −slope（原文作图量；峰对应 REM）
#   3) z 化：逐夜（原文数据集中每人一夜，"within participant"即"within night"）
#      跨夜拼接 z 仅作敏感性列保留（已知退化）
#   3) 平滑：Savitzky–Golay，多项式阶 5、帧长 101（约 50 min）
#   4) 寻峰：最小峰距 40 epoch（20 min）、最小突出度 0.9 z
#      —— 原文不要求峰位于均值之上，故不加 height 限制
#   5) 周期 = 相邻两峰之间，不要求中间存在谷
#   6) 睡眠期内的清醒**保留**（原文指出清醒也会产生峰）
#
# 另外补两项原文没有的检验：
#   * 峰是否落在 REM 附近（原文的面子效度，用于对照）
#   * 相位随机化零模型（保留功率谱，逐夜 200 次）
#
# 输出：data/aperiodic_rosenblum/{cycles.csv, per_night.csv, summary.json}
# 运行：python fractal_cycles_rosenblum.py
# ============================================================
from __future__ import annotations

import glob
import json
import pickle
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as ss
from scipy.signal import find_peaks, savgol_filter

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
DATA = _PAPER / "data"
PDIR = DATA / "pkl" / "features_pkl_3"
OUT = DATA / "aperiodic_rosenblum"
CYC_CLASSIC = DATA / "cycles" / "per_night.csv"
OUT.mkdir(parents=True, exist_ok=True)

EPOCH_S = 30.0
RUN_ONSET = 10
SG_ORDER = 5
SG_FRAME = 101          # 约 50 min
MIN_PEAK_DIST = 40      # 20 min
MIN_PROM = 0.9          # z
N_SURR = 200
SEED = 0
REM_TOL_EP = 10         # 峰与 REM 的容差：±5 min
WAKE_LIKE = ("WAKE", "ART", "UNS")
STITCHED = (27, 34, 95)


def load_one(path):
    with open(path, "rb") as f:
        d = pickle.load(f)
    s = np.asarray(d["aperiodic"]["slope_per_epoch"], dtype=float).ravel()
    if np.isnan(s).any():
        ok = np.isfinite(s)
        if ok.sum() > 10:
            s = np.interp(np.arange(len(s)), np.flatnonzero(ok), s[ok])
    raw = d["sleep_stages"]
    if isinstance(raw, dict):
        raw = raw["stages"]
    st = np.array([str(v).upper() for v in np.asarray(raw).ravel()])
    n = min(len(s), len(st))
    return s[:n], st[:n]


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


def detect(z):
    zs = savgol_filter(z, SG_FRAME, SG_ORDER)
    pk, _ = find_peaks(zs, distance=MIN_PEAK_DIST, prominence=MIN_PROM)
    return zs, pk


def troughs_of(z):
    zs = savgol_filter(z, SG_FRAME, SG_ORDER)
    tr, _ = find_peaks(-zs, distance=MIN_PEAK_DIST, prominence=MIN_PROM)
    return tr


def phase_randomize(x, rng):
    f = np.fft.rfft(x)
    ph = rng.uniform(0, 2 * np.pi, len(f))
    ph[0] = 0.0
    if len(x) % 2 == 0:
        ph[-1] = 0.0
    return np.fft.irfft(np.abs(f) * np.exp(1j * ph), n=len(x))


def main():
    files = sorted(glob.glob(str(PDIR / "features_night*.pkl")))
    groups = {}
    for p in files:
        m = re.search(r"night(\d+)", Path(p).name)
        if m:
            groups.setdefault(int(m.group(1)), []).append(p)
    for n in STITCHED:
        groups.pop(n, None)

    # ---- 第一遍：取睡眠期序列，拼接后统一 z 化 ----
    night_data = {}
    for night in sorted(groups):
        s, st = load_one(sorted(groups[night])[0])
        a, b = sleep_window(st)
        s, st = s[a:b], st[a:b]
        if len(s) < SG_FRAME + 20:
            continue
        night_data[night] = (s, st)

    beta_all = np.concatenate([-v[0] for v in night_data.values()])
    mu, sd = float(beta_all.mean()), float(beta_all.std(ddof=1))
    print(f"[数据] {len(night_data)} 夜 | 睡眠期 epoch {len(beta_all)} | "
          f"beta 全被试 mean={mu:.3f}, sd={sd:.3f}")

    rng = np.random.default_rng(SEED)
    rows, cyc_rows = [], []
    for night, (s, st) in sorted(night_data.items()):
        beta = -s                                   # 原文用负斜率（beta），峰对应 REM
        z = (beta - beta.mean()) / (beta.std() or 1.0)   # 逐夜 z（主口径）
        zs, pk = detect(z)
        durs = np.diff(pk) * EPOCH_S / 60.0

        for k in range(len(pk) - 1):
            cyc_rows.append({"night": night, "idx": k + 1,
                             "start_min": pk[k] * EPOCH_S / 60.0,
                             "end_min": pk[k + 1] * EPOCH_S / 60.0,
                             "dur_min": (pk[k + 1] - pk[k]) * EPOCH_S / 60.0,
                             "peak_z": float(zs[pk[k]])})

        rem = st == "REM"
        near = np.array([rem[max(0, i - REM_TOL_EP):i + REM_TOL_EP + 1].any()
                         for i in pk], float) if len(pk) else np.array([])
        base = float(rem.mean())

        # 零模型：相位随机化（保留功率谱）
        null_n = []
        for _ in range(N_SURR):
            _, pkr = detect(phase_randomize(z, rng))
            null_n.append(len(pkr))
        null_n = np.array(null_n, float)
        p_val = float((1 + np.sum(null_n >= len(pk))) / (N_SURR + 1))

        # 敏感性：跨夜拼接 z（已知退化，仅留档）
        zp = (beta - mu) / sd
        _, pk_p = detect(zp)

        rows.append({
            "night": night, "n_epoch": len(s),
            "sleep_period_h": len(s) * EPOCH_S / 3600.0,
            "n_cycles": int(len(pk) - 1) if len(pk) > 1 else 0,
            "dur_mean": float(durs.mean()) if durs.size else np.nan,
            "dur_first": float(durs[0]) if durs.size else np.nan,
            "peak_rem_frac": float(near.mean()) if near.size else np.nan,
            "rem_base_frac": base,
            "null_n_mean": float(null_n.mean()),
            "p_n_cycles": p_val,
            "n_cycles_pooled_z": int(len(pk_p) - 1) if len(pk_p) > 1 else 0,
        })

    pn = pd.DataFrame(rows)
    cc = pd.read_csv(CYC_CLASSIC)[["night", "n_cycles", "dur_mean"]]
    cc = cc.rename(columns={"n_cycles": "classic_n", "dur_mean": "classic_dur"})
    pn = pn.merge(cc, on="night", how="left")

    sub = pn.dropna(subset=["dur_mean", "classic_dur"])
    r_dur = ss.spearmanr(sub.dur_mean, sub.classic_dur)
    sub_n = pn.dropna(subset=["n_cycles", "classic_n"])
    r_n = ss.spearmanr(sub_n.n_cycles, sub_n.classic_n)
    wil = ss.wilcoxon(pn.n_cycles, pn.null_n_mean)

    cyc = pd.DataFrame(cyc_rows)
    cyc.to_csv(OUT / "cycles.csv", index=False, encoding="utf-8-sig")
    pn.to_csv(OUT / "per_night.csv", index=False, encoding="utf-8-sig")

    summary = {
        "n_nights": int(len(pn)),
        "n_cycles": int(cyc.shape[0]),
        "cycles_per_night_mean": float(pn.n_cycles.mean()),
        "dur_median_min": float(cyc.dur_min.median()) if len(cyc) else np.nan,
        "dur_mean_min": float(cyc.dur_min.mean()) if len(cyc) else np.nan,
        "r_dur_vs_classical": float(r_dur.statistic),
        "p_dur_vs_classical": float(r_dur.pvalue),
        "n_dur_pairs": int(len(sub)),
        "r_n_vs_classical": float(r_n.statistic),
        "p_n_vs_classical": float(r_n.pvalue),
        "peak_rem_frac_mean": float(pn.peak_rem_frac.mean()),
        "rem_base_frac_mean": float(pn.rem_base_frac.mean()),
        "null_n_mean": float(pn.null_n_mean.mean()),
        "wilcoxon_p": float(wil.pvalue),
        "frac_nights_p_lt_05": float(np.mean(pn.p_n_cycles < 0.05)),
        "sensitivity_pooled_z_cycles_per_night": float(pn.n_cycles_pooled_z.mean()),
        "params": {"slope_band": "0.3-35 Hz (stored)", "sg_order": SG_ORDER,
                   "sg_frame": SG_FRAME, "min_peak_dist_ep": MIN_PEAK_DIST,
                   "min_prom": MIN_PROM, "z_scope": "per night",
                   "sign": "beta = -slope",
                   "keep_wake": True, "n_surrogates": N_SURR},
    }
    with open(OUT / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"\n周期 {len(cyc)} 个 / {len(pn)} 夜 = {pn.n_cycles.mean():.2f} 个/夜")
    print(f"时长 中位 {cyc.dur_min.median():.1f} min (均值 {cyc.dur_min.mean():.1f})")
    print(f"[面子效度] 峰落在 REM±5min 的比例 {pn.peak_rem_frac.mean():.2f} "
          f"vs REM 基础比例 {pn.rem_base_frac.mean():.2f}")
    print(f"[汇聚效度] 与经典周期: 时长 r={r_dur.statistic:+.3f} (p={r_dur.pvalue:.3f}, "
          f"n={len(sub)}); 周期数 r={r_n.statistic:+.3f} (p={r_n.pvalue:.3f})")
    print(f"[零模型] 观测 {pn.n_cycles.mean():.2f} vs 替代 {pn.null_n_mean.mean():.2f}, "
          f"Wilcoxon p={wil.pvalue:.4f}, p<0.05 的夜 {100*summary['frac_nights_p_lt_05']:.0f}%")
    print(f"[敏感性] 跨夜拼接 z: {pn.n_cycles_pooled_z.mean():.2f} 个/夜（已知退化）")
    print(f"[saved] {OUT}")


if __name__ == "__main__":
    main()
