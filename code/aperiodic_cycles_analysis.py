# -*- coding: utf-8 -*-
# ============================================================
# 分型周期（fractal cycle）分析 —— 改进版
# ------------------------------------------------------------
# 相对原版的改动：
#   1) 频谱单位修正：periodogram 用 fs = 2 cycles/min（1 epoch = 0.5 min），
#      周期 = 1/f 直接得到分钟；原版 fs=1/30 Hz 却按分钟解释，量纲错 3600 倍
#   2) 删除"调平滑窗去凑文献 4–6 周期/夜"的做法，改为参数敏感性网格并如实报告
#   3) 新增替代数据检验（相位随机化，保留功率谱）：判断观测周期数是否超过
#      1/f 过程的期望，这是"是否存在周期性"的关键判据
#   4) 经典周期不再在本脚本重算，直接读 data/cycles/cycles.csv（Feinberg 口径），
#      保证两种定义同源、可比
#   5) 夜数、NaN 比例等如实记录到 summary.json，不再硬编码
#
# 输入：data/pkl/features_pkl_3/features_night*.pkl
#       data/cycles/cycles.csv（可选，缺失则跳过经典周期对照）
# 输出：data/aperiodic/{cycles.csv, per_night.csv, stage_slope.csv,
#                       sensitivity.csv, spectrum.csv, summary.json}
#
# 运行：python aperiodic_cycles_analysis.py
# ============================================================
from __future__ import annotations

import glob
import json
import os
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as ss
from scipy.signal import find_peaks, periodogram

# ============================================================
# 路径与参数
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
DATA = _PAPER / "data"
PDIR = DATA / "pkl" / "features_pkl_3"
OUT = DATA / "aperiodic"
CYC_CLASSIC = DATA / "cycles" / "cycles.csv"
OUT.mkdir(parents=True, exist_ok=True)

EPOCH_S = 30.0
RUN = 10                 # 5 min 入睡判据
SMOOTH_W = 40            # 20 min 平滑（主参数）
PROM = 0.6               # 峰突出度（z 单位）
N_SURR = 200             # 每夜替代数据个数
SEED = 0
BAND_MIN = (30.0, 300.0)  # 频谱考察的周期范围（分钟）
WAKE_LIKE = ("WAKE", "ART", "UNS")
STITCHED = (27, 34, 95)

fails = []


def ck(label, ok, extra=""):
    print(f"  {'OK  ' if ok else 'FAIL'} {label}" + (f"   [{extra}]" if extra else ""))
    if not ok:
        fails.append(label)


# ============================================================
# 载入与口径
# ============================================================
def load_one(path):
    with open(path, "rb") as f:
        d = pickle.load(f)
    s = np.asarray(d["aperiodic"]["slope_per_epoch"], dtype=float).ravel()
    nan_frac = float(np.isnan(s).mean())
    if np.isnan(s).any():
        ok = np.isfinite(s)
        if ok.sum() > 10:
            s = np.interp(np.arange(len(s)), np.flatnonzero(ok), s[ok])
    raw = d["sleep_stages"]
    if isinstance(raw, dict):
        raw = raw["stages"]
    st = np.array([str(v).upper() for v in np.asarray(raw).ravel()])
    n = min(len(s), len(st))
    return s[:n], st[:n], nan_frac


def sleep_window(st):
    nz = ~np.isin(st, WAKE_LIKE)
    run, onset = 0, None
    for i, v in enumerate(nz):
        run = run + 1 if v else 0
        if run >= RUN:
            onset = i - RUN + 1
            break
    if onset is None:
        return 0, len(st)
    idx = np.flatnonzero(nz[onset:])
    end = onset + int(idx[-1]) + 1 if idx.size else len(st)
    return onset, end


# ============================================================
# 检测与替代数据
# ============================================================
def smooth(x, w):
    return np.convolve(x, np.ones(w) / w, mode="same") if w > 1 else x


def cycles_of(z, prom=PROM):
    pk, _ = find_peaks(z, prominence=prom, height=0.0)
    tr, _ = find_peaks(-z, prominence=prom, height=0.0)
    out = []
    for i in range(len(pk) - 1):
        a, b = int(pk[i]), int(pk[i + 1])
        mid = tr[(tr > a) & (tr < b)]
        if mid.size:
            t = int(mid[np.argmin(z[mid])])
            out.append((a, t, b, float(z[a]), float(z[t]), float(z[b])))
    return out


def phase_randomize(x, rng):
    """相位随机化：保留功率谱（因而保留 1/f 结构），破坏相位关系"""
    f = np.fft.rfft(x)
    ph = rng.uniform(0, 2 * np.pi, len(f))
    ph[0] = 0.0
    if len(x) % 2 == 0:
        ph[-1] = 0.0
    return np.fft.irfft(np.abs(f) * np.exp(1j * ph), n=len(x))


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

    rng = np.random.default_rng(SEED)
    cyc_rows, night_rows, stage_rows, spec_rows = [], [], [], []
    nan_fracs = []
    used = 0

    for night in sorted(groups):
        ps = sorted(groups[night])
        sts, srs = [], []
        for p in ps:                       # 拼接夜已排除，此处通常只有一个文件
            s, st, nf = load_one(p)
            srs.append(s)
            sts.append(st)
            nan_fracs.append(nf)
        s = np.concatenate(srs)
        st = np.concatenate(sts)

        a, b = sleep_window(st)
        s, st = s[a:b], st[a:b]
        if len(s) < 100:
            continue
        used += 1

        z = (s - s.mean()) / (s.std() or 1.0)
        zs = smooth(z, SMOOTH_W)
        fc = cycles_of(zs)
        durs = np.array([(e - s0) * EPOCH_S / 60.0 for (s0, _t, e, *_r) in fc])

        # ---- 替代数据：同一套平滑 + 检测 ----
        null_n, null_dur = [], []
        for _ in range(N_SURR):
            zr = phase_randomize(z, rng)
            fr = cycles_of(smooth(zr, SMOOTH_W))
            null_n.append(len(fr))
            if fr:
                null_dur.append(np.mean([(e - s0) * EPOCH_S / 60.0
                                         for (s0, _t, e, *_r) in fr]))
        null_n = np.array(null_n, float)
        p_n = float((1 + np.sum(null_n >= len(fc))) / (N_SURR + 1))
        p_d = (float((1 + np.sum(np.array(null_dur) >= durs.mean())) / (N_SURR + 1))
               if durs.size and len(null_dur) else np.nan)

        for k, (s0, t, e, za, zt, zb) in enumerate(fc):
            cyc_rows.append({"night": night, "kind": "fractal", "idx": k + 1,
                             "dur_min": (e - s0) * EPOCH_S / 60.0,
                             "peak_z": za, "trough_z": zt, "next_peak_z": zb})

        # ---- 频谱：fs = 2 cycles/min -> 周期直接是分钟 ----
        fr_, P_ = periodogram(z, fs=2.0, detrend="linear")
        m = (fr_ > 0) & (1.0 / np.where(fr_ > 0, fr_, np.nan) >= BAND_MIN[0]) & \
            (1.0 / np.where(fr_ > 0, fr_, np.nan) <= BAND_MIN[1])
        dom = np.nan
        if m.sum() >= 5:
            ff, PP = fr_[m], P_[m]
            ok = PP > 0
            sl, ic = np.polyfit(np.log10(ff[ok]), np.log10(PP[ok]), 1)
            resid = np.log10(PP[ok]) - (sl * np.log10(ff[ok]) + ic)
            dom = 1.0 / ff[ok][np.argmax(resid)]
            spec_rows.append({"night": night, "dom_period_min": float(dom),
                              "n_bins": int(m.sum()),
                              "loglog_slope": float(sl)})

        night_rows.append({
            "night": night, "n_epoch": len(s),
            "sleep_period_h": len(s) * EPOCH_S / 3600.0,
            "n_fractal": len(fc),
            "fractal_dur_mean": float(durs.mean()) if durs.size else np.nan,
            "fractal_dur_sd": float(durs.std(ddof=1)) if durs.size > 1 else np.nan,
            "null_n_mean": float(null_n.mean()),
            "null_n_sd": float(null_n.std(ddof=1)),
            "p_n_cycles": p_n,
            "null_dur_mean": float(np.mean(null_dur)) if null_dur else np.nan,
            "p_dur": p_d,
            "dom_period_min": float(dom) if np.isfinite(dom) else np.nan,
        })

        for sname in ("WAKE", "N1", "N2", "N3", "REM"):
            v = s[st == sname]
            if v.size >= 10:
                stage_rows.append({"night": night, "stage": sname,
                                   "slope": float(np.median(v)), "n_epoch": int(v.size)})

    pn = pd.DataFrame(night_rows)
    f = pd.DataFrame(cyc_rows)

    # ---- 经典周期：直接读 Feinberg 口径的产物 ----
    c = pd.DataFrame()
    if CYC_CLASSIC.exists():
        cc = pd.read_csv(CYC_CLASSIC)
        cc = cc[["night", "cycle_idx", "dur_min", "complete"]].copy()
        cc["kind"] = "classical"
        cc["idx"] = cc["cycle_idx"]
        cc["rem_len_min"] = np.nan
        c = cc[["night", "kind", "idx", "dur_min", "rem_len_min"]]
        pn = pn.merge(
            cc.groupby("night").dur_min.agg(classical_n="count",
                                            classical_dur_mean="mean"),
            on="night", how="left").rename(columns={"classical_n": "n_classical"})
        allc = pd.concat([f, c], ignore_index=True)
    else:
        print("  [提示] 未找到 data/cycles/cycles.csv，跳过经典周期对照")
        pn["n_classical"] = np.nan
        pn["classical_dur_mean"] = np.nan
        allc = f

    allc.to_csv(OUT / "cycles.csv", index=False, encoding="utf-8-sig")
    pn.to_csv(OUT / "per_night.csv", index=False, encoding="utf-8-sig")
    sg = pd.DataFrame(stage_rows)
    if len(sg):
        sg.to_csv(OUT / "stage_slope.csv", index=False, encoding="utf-8-sig")
    sp = pd.DataFrame(spec_rows)
    if len(sp):
        sp.to_csv(OUT / "spectrum.csv", index=False, encoding="utf-8-sig")

    # ---- 参数敏感性：平滑窗 × 突出度 ----
    sens = []
    for w in (10, 20, 40, 60):
        for pr in (0.4, 0.6, 0.8):
            counts, dm = [], []
            for night in sorted(groups):
                s, st, _ = load_one(sorted(groups[night])[0])
                a, b = sleep_window(st)
                s = s[a:b]
                if len(s) < 100:
                    continue
                z = (s - s.mean()) / (s.std() or 1.0)
                fc = cycles_of(smooth(z, w), prom=pr)
                counts.append(len(fc))
                if fc:
                    dm.append(np.mean([(e - s0) * EPOCH_S / 60.0
                                       for (s0, _t, e, *_r) in fc]))
            sens.append({"smooth_w": w, "prom": pr,
                         "median_n": float(np.median(counts)),
                         "median_dur": float(np.median(dm)) if dm else np.nan})
    sens_df = pd.DataFrame(sens)
    sens_df.to_csv(OUT / "sensitivity.csv", index=False, encoding="utf-8-sig")

    # ---- 汇总 ----
    obs = pn.n_fractal.values.astype(float)
    null_n = pn.null_n_mean.values.astype(float)
    wil = ss.wilcoxon(obs, null_n) if len(obs) > 10 else None
    frac_sig = float(np.mean(pn.p_n_cycles < 0.05)) if len(pn) else np.nan

    summary = {
        "n_pkl": len(files),
        "n_nights_used": int(len(pn)),
        "n_fractal_cycles": int(len(f)),
        "fractal_per_night_mean": float(pn.n_fractal.mean()),
        "fractal_dur_mean_min": float(f.dur_min.mean()) if len(f) else np.nan,
        "fractal_dur_median_min": float(f.dur_min.median()) if len(f) else np.nan,
        "null_n_mean": float(null_n.mean()),
        "wilcoxon_obs_vs_null_p": float(wil.pvalue) if wil is not None else np.nan,
        "frac_nights_p_lt_0.05": frac_sig,
        "dom_period_median_min": float(sp.dom_period_min.median()) if len(sp) else np.nan,
        "nan_frac_median": float(np.median(nan_fracs)) if nan_fracs else 0.0,
        "params": {"smooth_w": SMOOTH_W, "prom": PROM, "n_surrogates": N_SURR,
                   "seed": SEED, "band_min": list(BAND_MIN),
                   "stitched_excluded": list(STITCHED)},
    }
    if len(c):
        sub = pn.dropna(subset=["fractal_dur_mean", "classical_dur_mean"])
        r = ss.spearmanr(sub.fractal_dur_mean, sub.classical_dur_mean)
        rho = ss.spearmanr(sub.night, sub.fractal_dur_mean)
        summary.update({
            "n_nights_both": int(len(sub)),
            "r_fractal_vs_classical": float(r.statistic),
            "p_fractal_vs_classical": float(r.pvalue),
            "drift_rho_fractal": float(rho.statistic),
            "drift_p_fractal": float(rho.pvalue),
        })
        print(f"\n[A] 两种周期时长相关 (n={len(sub)}): r={r.statistic:+.3f}, p={r.pvalue:.3f}")
        print(f"[B] fractal 时长对夜序号: rho={rho.statistic:+.3f}, p={rho.pvalue:.3f}")

    with open(OUT / "summary.json", "w", encoding="utf-8") as fp:
        json.dump(summary, fp, ensure_ascii=False, indent=2)

    print(f"\n夜数 {len(pn)} | fractal 周期 {len(f)} | 每夜 {pn.n_fractal.mean():.2f} "
          f"(替代数据期望 {null_n.mean():.2f})")
    print(f"周期时长 中位 {f.dur_min.median():.1f} min" if len(f) else "无周期")
    print(f"替代检验: Wilcoxon p={summary['wilcoxon_obs_vs_null_p']:.4f}; "
          f"p<0.05 的夜占 {100*summary['frac_nights_p_lt_0.05']:.0f}%")
    print(f"频谱主周期中位 {summary['dom_period_median_min']:.1f} min")
    print("\n" + "=" * 66)
    print("PASS" if not fails else f"FAIL ({len(fails)}): {fails}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
