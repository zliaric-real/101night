# -*- coding: utf-8 -*-
"""Aggregate epoch-level stage-stratified PAC results.

Input dir: {night}_pac_ep.npz (mi_epoch, mi_surr_epoch, mi_surr_std, stage, ch_names)
Outputs:
  - console summary by stage
  - optional --npz (compact arrays: obs/sur per stage [night, ch], ch_names, nights, etc.)
  - optional --csv (long summary table)
"""
import os, re, glob, argparse
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

MIN_EPOCH = 10
STAGE_DEFS = {
    "Wake": [0],
    "N1": [1],
    "N2": [2],
    "N3": [3],
    "REM": [4],
    "NREM": [1, 2, 3],
}


def load_nights(src_dir):
    out = {}
    for f in sorted(glob.glob(os.path.join(src_dir, "*_pac_ep.npz"))):
        base = os.path.basename(f).replace("_pac_ep.npz", "")
        if "Nathalie-3_" in base:
            continue
        z = np.load(f, allow_pickle=True)
        out[base] = z
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--npz", default="")
    ap.add_argument("--csv", default="")
    args = ap.parse_args()

    data = load_nights(args.dir)
    nights = sorted(data.keys())
    ch_names = None
    for z in data.values():
        ch_names = [str(x) for x in z["ch_names"]]
        break
    n_ch = len(ch_names)
    print(f"nights: {len(nights)}  n_ch: {n_ch}")

    store = {"nights": np.array(nights), "ch_names": np.array(ch_names)}
    rows = []
    for name, labs in STAGE_DEFS.items():
        obs_list, sur_list, night_list, n_ep_list = [], [], [], []
        per_night_excess_med = []
        per_night_excess_mean = []
        per_night_z = []
        for n in nights:
            z = data[n]
            mi = z["mi_epoch"]; sur = z["mi_surr_epoch"]; sd = z["mi_surr_std"]; st = z["stage"]
            m = np.isin(st, labs)
            ne = int(m.sum())
            if ne < MIN_EPOCH:
                continue
            o = np.median(mi[m], axis=0).astype(np.float32)
            s = np.median(sur[m], axis=0).astype(np.float32)
            zz = (mi[m] - sur[m]) / np.maximum(sd[m], 1e-12)
            zmed = np.median(zz, axis=0).astype(np.float32)
            obs_list.append(o); sur_list.append(s); night_list.append(n); n_ep_list.append(ne)
            per_night_excess_med.append(float(np.median(o - s)))
            per_night_excess_mean.append(float(np.mean(o - s)))
            per_night_z.append(float(np.median(zmed)))
        if not obs_list:
            print(f"{name}: no nights")
            continue
        O = np.stack(obs_list)  # (n_night, n_ch)
        S = np.stack(sur_list)
        E = O - S
        nn = len(night_list)
        # typical electrode: per-channel cross-night mean/SD -> median across channels
        ch_mean = O.mean(axis=0); ch_sd = O.std(axis=0, ddof=1)
        ch_cv = ch_sd / np.maximum(ch_mean, 1e-12)
        sur_mean = S.mean(axis=0); sur_sd = S.std(axis=0, ddof=1)
        # excess stats per channel (across nights)
        ex_ch_mean = E.mean(axis=0); ex_ch_med = np.median(E, axis=0)
        # night-level channel-median obs/sur
        night_med_obs = np.median(O, axis=1)
        night_med_sur = np.median(S, axis=1)
        ex_med = per_night_excess_med
        ex_mean = per_night_excess_mean
        try:
            w = wilcoxon(ex_med)
            p_med = float(w.pvalue)
        except Exception:
            p_med = np.nan
        try:
            w2 = wilcoxon(ex_mean)
            p_mean = float(w2.pvalue)
        except Exception:
            p_mean = np.nan
        print("=" * 100)
        print(f"{name}: nights={nn}, epochs/night median={int(np.median(n_ep_list))} range=[{min(n_ep_list)},{max(n_ep_list)}]")
        print(f"  obs: typical-electrode mean={np.median(ch_mean):.6f} SD={np.median(ch_sd):.6f} | median CV={np.median(ch_cv):.4f} max CV={np.max(ch_cv):.4f}")
        print(f"  sur: typical-electrode mean={np.median(sur_mean):.6f} SD={np.median(sur_sd):.6f}")
        print(f"  excess (obs-sur): ch-mean median={np.median(ex_ch_mean):.3e}; ch-median median={np.median(ex_ch_med):.3e}; frac ch>0={(ex_ch_mean>0).mean():.2f}")
        print(f"  night-level channel-median: obs={np.median(night_med_obs):.6f} sur={np.median(night_med_sur):.6f} | excess median={np.median(ex_med):.3e} mean={np.mean(ex_med):.3e} | nights excess>0={(np.array(ex_med)>0).mean():.2f} | Wilcoxon p(med)={p_med:.2e} p(mean)={p_mean:.2e}")
        print(f"  per-epoch median z: median across nights={np.median(per_night_z):.3f}; frac nights z>0={(np.array(per_night_z)>0).mean():.2f}")
        store[f"obs_{name}"] = O
        store[f"sur_{name}"] = S
        store[f"night_{name}"] = np.array(night_list)
        store[f"nep_{name}"] = np.array(n_ep_list)
        rows.append(dict(stage=name, n_nights=nn, n_ep_median=float(np.median(n_ep_list)),
                         obs_mean_typical=float(np.median(ch_mean)), obs_sd_typical=float(np.median(ch_sd)),
                         obs_cv_median=float(np.median(ch_cv)), obs_cv_max=float(np.max(ch_cv)),
                         sur_mean_typical=float(np.median(sur_mean)),
                         excess_ch_mean=float(np.median(ex_ch_mean)),
                         excess_ch_median=float(np.median(ex_ch_med)),
                         excess_frac_ch_pos=float((ex_ch_mean > 0).mean()),
                         excess_night_med=float(np.median(ex_med)),
                         excess_night_mean=float(np.mean(ex_med)),
                         frac_nights_pos=float((np.array(ex_med) > 0).mean()),
                         p_wilcoxon_med=p_med, p_wilcoxon_mean=p_mean,
                         z_epoch_median=float(np.median(per_night_z))))

    # whole-night (all 30-s epochs, matching the original whole-night PAC definition)
    obs_list, sur_list, night_list, n_ep_list = [], [], [], []
    for n in nights:
        z = data[n]
        mi = z["mi_epoch"]; sur = z["mi_surr_epoch"]
        m = np.ones(mi.shape[0], dtype=bool)
        if m.sum() < MIN_EPOCH:
            continue
        obs_list.append(np.median(mi[m], axis=0).astype(np.float32))
        sur_list.append(np.median(sur[m], axis=0).astype(np.float32))
        night_list.append(n); n_ep_list.append(int(m.sum()))
    O = np.stack(obs_list); S = np.stack(sur_list); E = O - S
    ch_mean = O.mean(0); ch_sd = O.std(0, ddof=1); ch_cv = ch_sd / np.maximum(ch_mean, 1e-12)
    ex_med = np.median(O, axis=1) - np.median(S, axis=1)
    try:
        p_med = float(wilcoxon(ex_med).pvalue)
    except Exception:
        p_med = np.nan
    from scipy.stats import spearmanr
    rho_cv_mi = spearmanr(ch_mean, ch_cv)
    allvals = O.ravel()
    print("=" * 100)
    print(f"ALL(all epochs): nights={len(night_list)} | obs mean={np.median(ch_mean):.6f} SD={np.median(ch_sd):.6f} | CV med={np.median(ch_cv):.4f} max={np.max(ch_cv):.4f} | sur mean={np.median(S.mean(0)):.6f} | night-med obs={np.median(np.median(O,1)):.6f} sur={np.median(np.median(S,1)):.6f} | excess med={np.median(ex_med):.3e} frac nights>0={(ex_med>0).mean():.2f} p={p_med:.2e}")
    print(f"  whole-night distribution across nights x channels: median={np.median(allvals):.6f} IQR=[{np.percentile(allvals,25):.6f},{np.percentile(allvals,75):.6f}] max={allvals.max():.6f} range_ratio={allvals.max()/np.median(allvals):.2f} | Spearman MI-mean vs CV rho={rho_cv_mi.statistic:.3f} p={rho_cv_mi.pvalue:.2e}")
    store["obs_ALL"] = O; store["sur_ALL"] = S; store["night_ALL"] = np.array(night_list)

    # paired stage comparisons of night-level excess
    def night_ex(name):
        return {n: e for n, e in zip(store[f"night_{name}"], np.median(store[f"obs_{name}"], axis=1) - np.median(store[f"sur_{name}"], axis=1))}
    for a, b in [("N3", "Wake"), ("N3", "REM"), ("N3", "N1"), ("N3", "N2"), ("N2", "Wake"), ("NREM", "Wake"), ("NREM", "REM"), ("N2", "REM")]:
        ea, eb = night_ex(a), night_ex(b)
        common = sorted(set(ea) & set(eb))
        if len(common) < 10:
            continue
        da = np.array([ea[n] for n in common]); db = np.array([eb[n] for n in common])
        try:
            p = float(wilcoxon(da - db).pvalue)
        except Exception:
            p = np.nan
        print(f"paired excess {a} vs {b} (n={len(common)}): {a} med={np.median(da):.3e}, {b} med={np.median(db):.3e}, diff med={np.median(da-db):.3e}, p={p:.2e}")

    if args.npz:
        np.savez_compressed(args.npz, **store)
        print("saved npz:", args.npz)
    if args.csv:
        pd.DataFrame(rows).to_csv(args.csv, index=False)
        print("saved csv:", args.csv)


if __name__ == "__main__":
    main()
