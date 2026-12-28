# -*- coding: utf-8 -*-
"""Residual-EMG sensitivity analyses for high-frequency (beta) markers.

Direct EMG measure: 30-45 Hz band power extracted from the *raw* 250-Hz EGI
recordings (before the 0.1-40 Hz low-pass used for Part II EEG analyses), median
across the 32 lateral temporal-facial electrodes used for the EMG correction
(LEFT_REF + RIGHT_REF, §2.12). Sensitivity values at the 30 excluded EMG-heavy
leads and in 30-40 / 40-45 Hz sub-bands are also stored.

Analyses:
  (1) Stage-stratified beta variability and spatial pattern (YASA Wake/N1/N2/N3/REM):
      per-state cross-night CV of absolute/relative power (all five bands),
      cross-night spatial similarity of state-conditioned relative maps, beta CV
      topographies, and direct 30-45 Hz EMG power by state.
  (2) Night-level direct EMG-band correlations:
      nightly 30-45 Hz EMG power vs nightly relative beta level, absolute beta,
      spatial spread, deviation from the 87-night median map; per-electrode
      across-night Spearman correlations; within-state night-level correlations.

Inputs (compute-e):
  heterogeneity_reg_epi_4hz/psd/{night}_psd.npz       power (n_ep, 5, 256)
  heterogeneity_reg_epi_4hz/raw_emg/{night}_raw_emg.npz  emg30_45_ref etc. (n_ep,)
  data/epoch_labels_kmeans_k5.csv                       night, file, epoch, yasa_label

Outputs (data/emg_sensitivity/):
  emg_stage_beta_summary.csv
  emg_stage_electrode_maps.csv
  emg_nightly_metrics.csv
  emg_electrode_beta_emg.csv
  emg_stage_correlations.csv
  emg_correlation_matrix.csv
"""
import os, re, glob
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata, wilcoxon

REPO = r"e:\zhaochenhao\101night_git"
PSD_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\psd"
RAW_EMG_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\raw_emg"
LABEL_CSV = os.path.join(REPO, "data", "epoch_labels_kmeans_k5.csv")
OUT_DIR = os.path.join(REPO, "data", "emg_sensitivity")
os.makedirs(OUT_DIR, exist_ok=True)

BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
HEAVY = ["E62", "E63", "E64", "E69", "E70", "E71", "E72", "E74", "E75", "E76",
         "E84", "E85", "E86", "E96", "E97", "E98", "E162", "E163", "E164",
         "E171", "E172", "E173", "E179", "E180", "E181", "E182", "E192", "E193",
         "E194", "E202"]
ALL_CH = [f"E{i}" for i in range(1, 257)]
KEEP_IDX = np.array([i for i, c in enumerate(ALL_CH) if c not in set(HEAVY)])
KEEP_NAMES = [ALL_CH[i] for i in KEEP_IDX]
STAGES = ["Wake", "N1", "N2", "N3", "REM"]
MIN_EPOCH = 10


def rel_power(P, eps_frac=1e-6):
    s = P.sum(axis=1, keepdims=True)
    pos = np.where(s > 0, s, np.nan)
    med = np.nanmedian(pos, axis=0, keepdims=True)
    med = np.nan_to_num(med, nan=1.0)
    eps = eps_frac * np.maximum(med, 1e-30)
    return np.clip(P / np.maximum(s, eps), 0.0, 1.0)


def load_labels():
    lab = pd.read_csv(LABEL_CSV)
    sizes = {}
    for (night, f), g in lab.groupby(["night", "file"]):
        sizes.setdefault(night, {})[f] = int(g["epoch"].max()) + 1
    offs = {}
    for night, files in sizes.items():
        acc = 0
        for f in sorted(files):
            offs[(night, f)] = acc
            acc += files[f]
    lab["gepoch"] = [e + offs[(n, f)] for n, e, f in zip(lab["night"], lab["epoch"], lab["file"])]
    return lab


def pairwise_spearman(maps):
    n = maps.shape[0]
    R = np.row_stack([rankdata(maps[i]) for i in range(n)])
    C = np.corrcoef(R)
    iu = np.triu_indices(n, k=1)
    return float(np.mean(C[iu]))


def vec_spearman(X, y):
    n = X.shape[0]
    Rx = np.empty_like(X, dtype=float)
    for j in range(X.shape[1]):
        Rx[:, j] = rankdata(X[:, j])
    ry = rankdata(y).astype(float)
    Rx -= Rx.mean(0, keepdims=True)
    ry -= ry.mean()
    num = (Rx * ry[:, None]).sum(0)
    den = np.sqrt((Rx ** 2).sum(0) * (ry ** 2).sum())
    rho = np.where(den > 0, num / den, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = rho * np.sqrt((n - 2) / np.maximum(1 - rho ** 2, 1e-30))
    from scipy.stats import t as tdist
    p = 2 * tdist.sf(np.abs(t), df=n - 2)
    return rho, p


def main():
    lab = load_labels()
    per = {int(n): (g["gepoch"].values.astype(int), g["yasa_label"].values.astype(int))
           for n, g in lab.groupby("night")}

    files = sorted(glob.glob(os.path.join(PSD_DIR, "*_psd.npz")))
    keep_nights, keep_files = [], []
    for f in files:
        n = os.path.basename(f).replace("_psd.npz", "")
        if n.startswith("Nathalie-3_"):
            continue
        keep_nights.append(n)
        keep_files.append(f)
    print("nights:", len(keep_nights))

    # ---------------- stage-stratified beta analysis + raw EMG loading ----------------
    rel_maps = {s: {} for s in range(5)}
    abs_state = {s: {} for s in range(5)}
    abs_beta = {s: {} for s in range(5)}
    state_ne = {s: {} for s in range(5)}
    stage_by_night = {}
    wn_rel_maps, wn_rel_table, wn_abs_beta = {}, {}, {}
    raw_emg = {}

    for n, f in zip(keep_nights, keep_files):
        num = int(re.match(r"Nathalie-(\d+)", n).group(1))
        epv, stv = per[num]
        z = np.load(f)
        P = z["power"].astype(np.float32)
        n_ep = P.shape[0]
        assert epv.max() < n_ep, (n, epv.max(), n_ep)
        stage = np.full(n_ep, -1, dtype=np.int8)
        stage[epv] = stv
        stage_by_night[n] = stage
        rel = rel_power(P)
        med_abs = np.median(P, axis=0)
        wn_rel_table[n] = (med_abs / (med_abs.sum(axis=0) + 1e-30))[4, KEEP_IDX].astype(np.float32)
        wn_abs_beta[n] = med_abs[4, KEEP_IDX].astype(np.float32)
        wn_rel_maps[n] = rel[:, 4, KEEP_IDX].mean(axis=0).astype(np.float32)
        for s in range(5):
            idx = np.where(stage == s)[0]
            if idx.size < MIN_EPOCH:
                continue
            rel_maps[s][n] = rel[idx][:, :, KEEP_IDX].mean(axis=0).astype(np.float32)
            absm = np.median(P[idx][:, :, KEEP_IDX], axis=0).astype(np.float32)
            abs_state[s][n] = absm
            abs_beta[s][n] = absm[4]
            state_ne[s][n] = int(idx.size)
        # raw EMG arrays (computed separately from raw 250-Hz .mff)
        rf = os.path.join(RAW_EMG_DIR, n + "_raw_emg.npz")
        if not os.path.exists(rf):
            raise FileNotFoundError(rf)
        zr = np.load(rf)
        assert int(zr["n_ep"]) == n_ep, (n, int(zr["n_ep"]), n_ep)
        raw_emg[n] = {k: zr[k].astype(np.float32) for k in
                      ["emg30_45_ref", "emg30_40_ref", "emg40_45_ref", "beta16_30_ref"]}
        del P, rel

    # ---------------- stage summary ----------------
    summary_rows = []
    map_rows = []
    wn_mat_rel_table = np.stack([wn_rel_table[n] for n in keep_nights])
    wn_mat_rel_epmean = np.stack([wn_rel_maps[n] for n in keep_nights])
    wn_mat_abs_beta = np.stack([wn_abs_beta[n] for n in keep_nights])

    def cv_summary(M):
        mu = np.nanmean(M, axis=0); sd = np.nanstd(M, axis=0, ddof=1)
        return float(np.median(np.abs(sd / np.maximum(mu, 1e-30)))), float(np.max(np.abs(sd / np.maximum(mu, 1e-30))))

    c_wn_rel_med, c_wn_rel_max = cv_summary(wn_mat_rel_table)
    c_wn_abs_med, c_wn_abs_max = cv_summary(wn_mat_abs_beta)
    r_wn_beta = pairwise_spearman(np.stack([wn_rel_maps[n] for n in keep_nights]))
    emg_wn_night = np.array([np.median(raw_emg[n]["emg30_45_ref"]) for n in keep_nights])
    print(f"Whole-night: rel_table CV {c_wn_rel_med:.3f}/{c_wn_rel_max:.3f}; abs_beta CV {c_wn_abs_med:.3f}/{c_wn_abs_max:.3f}; r={r_wn_beta:.3f}")
    print(f"Whole-night EMG30-45 ref median across nights: {np.median(emg_wn_night):.4g} uV2 (IQR {np.percentile(emg_wn_night,25):.4g}-{np.percentile(emg_wn_night,75):.4g})")

    summary_rows.append(dict(
        Stage="Whole-night", n_nights=len(keep_nights), n_ep_median=np.nan,
        rel_CV_median_delta=np.nan, rel_CV_median_theta=np.nan, rel_CV_median_alpha=np.nan,
        rel_CV_median_sigma=np.nan, rel_CV_median_beta=c_wn_rel_med, rel_CV_max_beta=c_wn_rel_max,
        relCV_table_median_delta=np.nan, relCV_table_median_theta=np.nan, relCV_table_median_alpha=np.nan,
        relCV_table_median_sigma=np.nan, relCV_table_median_beta=c_wn_rel_med, relCV_table_max_beta=c_wn_rel_max,
        abs_CV_median_beta=c_wn_abs_med, abs_CV_max_beta=c_wn_abs_max,
        spatial_r_beta=r_wn_beta, spatial_r_beta_common=r_wn_beta,
        emg30_45_ref_median_uV2=float(np.median(emg_wn_night)),
        emg30_45_ref_log10_median=float(np.median(np.log10(np.maximum(emg_wn_night, 1e-12)))),
        emg30_45_ref_n_nights=len(keep_nights),
    ))

    state_cv_maps = {}; state_mean_maps = {}; state_cv_maps_table = {}; state_mean_maps_table = {}
    common_nights = sorted(set.intersection(*[set(rel_maps[s].keys()) for s in range(5)]))
    state_emg_night = {}
    for s in range(5):
        nlist = sorted(rel_maps[s].keys())
        maps = np.stack([rel_maps[s][n] for n in nlist])
        absb = np.stack([abs_beta[s][n] for n in nlist])
        row = dict(Stage=STAGES[s], n_nights=len(nlist),
                   n_ep_median=float(np.median([state_ne[s][n] for n in nlist])))
        for bi, b in enumerate(BANDS):
            mu = np.nanmean(maps[:, bi, :], axis=0); sd = np.nanstd(maps[:, bi, :], axis=0, ddof=1)
            cv = np.abs(sd / np.maximum(mu, 1e-30))
            row[f"rel_CV_median_{b}"] = float(np.nanmedian(cv))
            if b == "beta":
                row["rel_CV_max_beta"] = float(np.nanmax(cv))
                state_cv_maps[s] = cv; state_mean_maps[s] = mu
        mu = np.nanmean(absb, axis=0); sd = np.nanstd(absb, axis=0, ddof=1)
        cvb = np.abs(sd / np.maximum(mu, 1e-30))
        row["abs_CV_median_beta"] = float(np.nanmedian(cvb)); row["abs_CV_max_beta"] = float(np.nanmax(cvb))
        absmaps = np.stack([abs_state[s][n] for n in nlist])
        reltab = absmaps / np.maximum(absmaps.sum(axis=1, keepdims=True), 1e-30)
        for bi, b in enumerate(BANDS):
            mu_t = np.nanmean(reltab[:, bi, :], axis=0); sd_t = np.nanstd(reltab[:, bi, :], axis=0, ddof=1)
            cvt = np.abs(sd_t / np.maximum(mu_t, 1e-30))
            row[f"relCV_table_median_{b}"] = float(np.nanmedian(cvt))
            if b == "beta":
                row["relCV_table_max_beta"] = float(np.nanmax(cvt))
                state_cv_maps_table[s] = cvt; state_mean_maps_table[s] = mu_t
        row["spatial_r_beta"] = pairwise_spearman(maps[:, 4, :])
        idx_c = [nlist.index(n) for n in common_nights]
        row["spatial_r_beta_common"] = pairwise_spearman(maps[idx_c, 4, :])
        mb = maps[:, 4, :]
        ch_mean = np.nanmean(mb, axis=0); ch_sd = np.nanstd(mb, axis=0, ddof=1)
        row["rel_beta_typical_mean"] = float(np.nanmedian(ch_mean))
        row["rel_beta_typical_sd"] = float(np.nanmedian(ch_sd))
        # direct EMG-band power within this state (median across valid nights of state-night median)
        vals = []
        for n in nlist:
            idx = np.where(stage_by_night[n] == s)[0]
            v = float(np.median(raw_emg[n]["emg30_45_ref"][idx]))
            state_emg_night.setdefault(s, {})[n] = v
            vals.append(v)
        vals = np.array(vals)
        row["emg30_45_ref_median_uV2"] = float(np.median(vals))
        row["emg30_45_ref_log10_median"] = float(np.median(np.log10(np.maximum(vals, 1e-12))))
        row["emg30_45_ref_q25_uV2"] = float(np.percentile(vals, 25))
        row["emg30_45_ref_q75_uV2"] = float(np.percentile(vals, 75))
        row["emg30_45_ref_n_nights"] = len(nlist)
        summary_rows.append(row)
        for j, c in enumerate(KEEP_NAMES):
            map_rows.append(dict(Stage=STAGES[s], Channel=c,
                                 mean_rel_beta_epochmean=float(state_mean_maps[s][j]),
                                 cv_rel_beta_epochmean=float(state_cv_maps[s][j]),
                                 mean_rel_beta_table=float(state_mean_maps_table[s][j]),
                                 cv_rel_beta_table=float(state_cv_maps_table[s][j])))
        print(f"{STAGES[s]:4s} n={len(nlist):2d} | emg30_45_ref med={row['emg30_45_ref_median_uV2']:.3g} uV2 "
              f"(IQR {row['emg30_45_ref_q25_uV2']:.3g}-{row['emg30_45_ref_q75_uV2']:.3g}) | "
              f"rel beta CV table={row['relCV_table_median_beta']:.3f} max={row['relCV_table_max_beta']:.2f} "
              f"abs beta CV={row['abs_CV_median_beta']:.3f} | spatial r beta={row['spatial_r_beta_common']:.3f}")
    pd.DataFrame(summary_rows).to_csv(os.path.join(OUT_DIR, "emg_stage_beta_summary.csv"), index=False)
    pd.DataFrame(map_rows).to_csv(os.path.join(OUT_DIR, "emg_stage_electrode_maps.csv"), index=False)

    # paired tests of state EMG power across common nights
    print("\nState EMG30-45 ref paired Wilcoxon (state-night medians, common nights):")
    for a, b in [("Wake", "N3"), ("Wake", "REM"), ("N1", "N3"), ("N1", "REM"), ("N2", "N3"), ("N3", "REM")]:
        ia, ib = STAGES.index(a), STAGES.index(b)
        common = sorted(set(state_emg_night.setdefault(ia, {})) & set(state_emg_night.setdefault(ib, {})))
        va = np.array([state_emg_night[ia][n] for n in common])
        vb = np.array([state_emg_night[ib][n] for n in common])
        p = wilcoxon(np.log10(np.maximum(va, 1e-12)) - np.log10(np.maximum(vb, 1e-12))).pvalue
        print(f"  {a} vs {b} (n={len(common)}): median {a}={np.median(va):.3g}, {b}={np.median(vb):.3g}, p={p:.2e}")

    # ---------------- night-level direct EMG metrics & beta metrics ----------------
    nightly_rows = []
    rel_table_mat = wn_mat_rel_table
    rel_ep_mat = wn_mat_rel_epmean
    abs_beta_mat = wn_mat_abs_beta
    med_map = np.nanmedian(rel_table_mat, axis=0)
    rel_dev = np.nanmedian(np.abs(rel_table_mat - med_map[None, :]) / np.maximum(med_map[None, :], 1e-30), axis=1)
    rel_ep_med = np.nanmedian(rel_ep_mat, axis=0)
    rel_dev_ep = np.nanmedian(np.abs(rel_ep_mat - rel_ep_med[None, :]) / np.maximum(rel_ep_med[None, :], 1e-30), axis=1)
    for i, n in enumerate(keep_nights):
        ref = raw_emg[n]["emg30_45_ref"]
        emg_ref = float(np.median(ref))
        rec = dict(
            Night=n,
            n_ep=int(ref.size),
            emg30_45_ref_median_uV2=emg_ref,
            emg30_45_ref_log10=float(np.log10(max(emg_ref, 1e-12))),
            emg30_40_ref_median_uV2=float(np.median(raw_emg[n]["emg30_40_ref"])),
            emg40_45_ref_median_uV2=float(np.median(raw_emg[n]["emg40_45_ref"])),
            raw_beta16_30_ref_median_uV2=float(np.median(raw_emg[n]["beta16_30_ref"])),
            beta_rel_level_median=float(np.nanmedian(rel_table_mat[i])),
            beta_rel_level_epochmean=float(np.nanmedian(rel_ep_mat[i])),
            beta_abs_level_median_uV2=float(np.nanmedian(abs_beta_mat[i])),
            beta_rel_deviation=float(rel_dev[i]),
            beta_rel_deviation_epochmean=float(rel_dev_ep[i]),
            beta_rel_spatial_cv=float(np.nanstd(rel_table_mat[i]) / max(np.nanmean(rel_table_mat[i]), 1e-30)),
            beta_abs_spatial_cv=float(np.nanstd(abs_beta_mat[i]) / max(np.nanmean(abs_beta_mat[i]), 1e-30)),
        )
        for s in range(5):
            if n in state_emg_night.get(s, {}):
                rec[f"emg30_45_ref_{STAGES[s]}"] = state_emg_night[s][n]
            else:
                rec[f"emg30_45_ref_{STAGES[s]}"] = np.nan
        nightly_rows.append(rec)
    night_df = pd.DataFrame(nightly_rows)
    night_df.to_csv(os.path.join(OUT_DIR, "emg_nightly_metrics.csv"), index=False)

    emg_cols = ["emg30_45_ref_median_uV2", "emg30_45_ref_log10",
                "emg30_40_ref_median_uV2", "emg40_45_ref_median_uV2", "raw_beta16_30_ref_median_uV2"]
    beta_cols = ["beta_rel_level_median", "beta_rel_level_epochmean", "beta_abs_level_median_uV2",
                 "beta_rel_deviation", "beta_rel_deviation_epochmean", "beta_rel_spatial_cv", "beta_abs_spatial_cv"]
    mat_rows = []
    print("\nSpearman correlation matrix (n=87 nights):")
    for ec in emg_cols:
        for bc in beta_cols:
            r = spearmanr(night_df[ec], night_df[bc])
            mat_rows.append(dict(emg_metric=ec, beta_metric=bc, rho=float(r.statistic), p=float(r.pvalue)))
    mat = pd.DataFrame(mat_rows)
    mat.to_csv(os.path.join(OUT_DIR, "emg_correlation_matrix.csv"), index=False)
    piv = mat.pivot(index="emg_metric", columns="beta_metric", values="rho")
    print(piv.round(3).to_string())
    print("\nKey p values:")
    for ec in ["emg30_45_ref_median_uV2"]:
        for bc in ["beta_rel_level_median", "beta_abs_level_median_uV2", "beta_rel_spatial_cv", "beta_rel_deviation"]:
            row = mat[(mat.emg_metric == ec) & (mat.beta_metric == bc)].iloc[0]
            print(f"  {ec} vs {bc}: rho={row.rho:+.3f}, p={row.p:.2e}")

    # ---------------- per-electrode correlations with direct EMG ----------------
    el_rows = []
    for j, c in enumerate(KEEP_NAMES):
        mu = float(np.nanmean(rel_table_mat[:, j])); sd = float(np.nanstd(rel_table_mat[:, j], ddof=1))
        rec = dict(Channel=c, mean_rel_beta=mu, sd_rel_beta=sd, cv_rel_beta=abs(sd / max(mu, 1e-30)))
        rho, p = vec_spearman(rel_table_mat[:, j:j + 1], night_df["emg30_45_ref_log10"].values)
        rec["rho_emg_ref"] = float(rho[0]); rec["p_emg_ref"] = float(p[0])
        rho, p = vec_spearman(rel_ep_mat[:, j:j + 1], night_df["emg30_45_ref_log10"].values)
        rec["rho_epochmean_emg_ref"] = float(rho[0])
        el_rows.append(rec)
    el_df = pd.DataFrame(el_rows)
    el_df.to_csv(os.path.join(OUT_DIR, "emg_electrode_beta_emg.csv"), index=False)
    print("\nPer-electrode Spearman with direct EMG30-45 (across 87 nights):")
    for col in ["rho_emg_ref", "rho_epochmean_emg_ref"]:
        v = el_df[col].values
        print(f"  {col:24s}: median={np.median(v):+.3f}, IQR=[{np.percentile(v,25):+.3f},{np.percentile(v,75):+.3f}], frac>0={np.mean(v>0):.2f}")

    # ---------------- per-state night-level correlations ----------------
    stage_rows = []
    for s in range(5):
        nlist = sorted(rel_maps[s].keys())
        beta_state = np.stack([rel_maps[s][n][4, :] for n in nlist])  # (nn,226) epoch-mean rel beta
        beta_night_med = np.median(beta_state, axis=1)
        emg_ref = np.array([state_emg_night[s][n] for n in nlist])
        emg_ref_log = np.log10(np.maximum(emg_ref, 1e-12))
        r = spearmanr(emg_ref_log, beta_night_med)
        rho, p = vec_spearman(beta_state, emg_ref_log)
        row = dict(Stage=STAGES[s], n_nights=len(nlist),
                   rho_nightlevel_emg_ref=float(r.statistic), p_nightlevel_emg_ref=float(r.pvalue),
                   rho_electrode_median_emg_ref=float(np.nanmedian(rho)),
                   frac_electrode_pos_emg_ref=float(np.nanmean(rho > 0)),
                   frac_electrode_sig_pos_emg_ref=float(np.nanmean((rho > 0) & (p < 0.05))))
        stage_rows.append(row)
        print(f"stage {STAGES[s]:4s} n={len(nlist):2d} | night-med rho(EMG ref vs beta)={row['rho_nightlevel_emg_ref']:+.3f} "
              f"(p={row['p_nightlevel_emg_ref']:.1e}), electrode-median rho={row['rho_electrode_median_emg_ref']:+.3f}, "
              f"frac pos={row['frac_electrode_pos_emg_ref']:.2f}")
    pd.DataFrame(stage_rows).to_csv(os.path.join(OUT_DIR, "emg_stage_correlations.csv"), index=False)


if __name__ == "__main__":
    main()
