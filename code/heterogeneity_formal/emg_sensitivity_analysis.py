# -*- coding: utf-8 -*-
"""Residual-EMG sensitivity analyses for high-frequency (beta) markers.

Two analyses requested for the Discussion EMG paragraph:
  (1) Stage-stratified beta variability and spatial pattern (YASA Wake/N1/N2/N3/REM):
      per-state cross-night CV of absolute/relative power (all five bands) and
      cross-night spatial similarity of the state-conditioned relative maps, plus
      the beta CV topography per state.
  (2) Night-level EMG-proxy correlations:
      proxies = residual relative/absolute beta at the 30 excluded EMG-heavy leads
                (from cleaned PSD; 30-45 Hz is unavailable because preprocessing
                low-passes at 40 Hz), and per-night interpolation burden from flags;
      beta metrics = nightly relative/absolute beta level, deviation from the
                cross-night median map, spatial spread across electrodes, and
                per-electrode across-night Spearman correlations with the proxy;
      also per-state night-level beta vs proxy correlations.

Inputs (compute-e):
  heterogeneity_reg_epi_4hz/psd/{night}_psd.npz   power (n_ep, 5, 256)
  heterogeneity_reg_epi/logs/epoch_flags/{night}_flags.npz
  data/epoch_labels_kmeans_k5.csv                 night, file, epoch, yasa_label

Outputs:
  data/emg_sensitivity/emg_proxy_nightly.csv
  data/emg_sensitivity/emg_stage_beta_summary.csv
  data/emg_sensitivity/emg_stage_electrode_maps.csv
  data/emg_sensitivity/emg_electrode_beta_proxy.csv
  data/emg_sensitivity/emg_stage_proxy_correlations.csv
"""
import os, re, glob
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

REPO = r"e:\zhaochenhao\101night_git"
PSD_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\psd"
FLAG_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi\logs\epoch_flags"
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
HEAVY_IDX = np.array([i for i, c in enumerate(ALL_CH) if c in set(HEAVY)])
KEEP_NAMES = [ALL_CH[i] for i in KEEP_IDX]
N_KEEP = len(KEEP_IDX)
STAGES = ["Wake", "N1", "N2", "N3", "REM"]
MIN_EPOCH = 10


def rel_power(P, eps_frac=1e-6):
    """Same epoch-wise relative power as state_cond_recompute.py."""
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


def pairwise_spearman(maps, min_common=None):
    """maps: (n_nights, n_ch) -> mean pairwise Spearman across nights."""
    n = maps.shape[0]
    R = np.row_stack([rankdata(maps[i]) for i in range(n)])
    C = np.corrcoef(R)
    iu = np.triu_indices(n, k=1)
    return float(np.mean(C[iu]))


def vec_spearman(X, y):
    """X: (n, p) columns vs y (n,) -> Spearman rho and two-sided p (t approx)."""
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
    nights = [os.path.basename(f).replace("_psd.npz", "") for f in files]
    keep_nights, keep_files = [], []
    for n, f in zip(nights, files):
        if n.startswith("Nathalie-3_"):
            continue
        keep_nights.append(n)
        keep_files.append(f)
    print("nights:", len(keep_nights))

    rel_maps = {s: {} for s in range(5)}      # state -> night -> (5, N_KEEP) epoch-mean relative
    abs_state = {s: {} for s in range(5)}     # state -> night -> (5, N_KEEP) median abs power
    abs_beta = {s: {} for s in range(5)}      # state -> night -> (N_KEEP,) median abs beta
    state_ne = {s: {} for s in range(5)}      # state -> night -> n_epochs
    wn_rel_maps = {}      # night -> (N_KEEP,) epoch-mean relative beta (all epochs)
    wn_rel_table = {}     # night -> (N_KEEP,) table-style relative beta
    wn_abs_beta = {}      # night -> (N_KEEP,) median abs beta
    proxies = {}
    flag_info = {}

    for n, f in zip(keep_nights, keep_files):
        num = int(re.match(r"Nathalie-(\d+)", n).group(1))
        epv, stv = per[num]
        z = np.load(f)
        P = z["power"].astype(np.float32)  # (n_ep, 5, 256)
        n_ep = P.shape[0]
        assert epv.max() < n_ep, (n, epv.max(), n_ep)
        stage = np.full(n_ep, -1, dtype=np.int8)
        stage[epv] = stv
        rel = rel_power(P)                 # (n_ep, 5, 256)

        # ---- whole-night metrics (Table 5a style) ----
        med_abs = np.median(P, axis=0)     # (5, 256)
        tot = med_abs.sum(axis=0) + 1e-30
        rel_table = med_abs / tot[None, :]
        wn_rel_table[n] = rel_table[4, KEEP_IDX].astype(np.float32)
        wn_abs_beta[n] = med_abs[4, KEEP_IDX].astype(np.float32)
        wn_rel_maps[n] = rel[:, 4, KEEP_IDX].mean(axis=0).astype(np.float32)

        # ---- per-state maps ----
        for s in range(5):
            idx = np.where(stage == s)[0]
            if idx.size < MIN_EPOCH:
                continue
            rel_maps[s][n] = rel[idx][:, :, KEEP_IDX].mean(axis=0).astype(np.float32)
            absm = np.median(P[idx][:, :, KEEP_IDX], axis=0).astype(np.float32)  # (5, 226)
            abs_state[s][n] = absm
            abs_beta[s][n] = absm[4]
            state_ne[s][n] = int(idx.size)

        # ---- EMG proxies ----
        # residual relative beta at 30 excluded EMG-heavy leads (epoch-level fractions,
        # median over epochs within lead, then median across 30 leads)
        heavy_rel_ep = rel[:, 4, HEAVY_IDX]  # (n_ep, 30)
        heavy_abs_ep = P[:, 4, HEAVY_IDX]
        proxies.setdefault("proxy_heavy_relbeta", {})[n] = float(np.median(np.median(heavy_rel_ep, axis=0)))
        proxies.setdefault("proxy_heavy_absbeta_uV2", {})[n] = float(np.median(np.median(heavy_abs_ep, axis=0)))
        # ratio of heavy-lead residual relative beta to kept-lead median relative beta
        kept_med_rel = float(np.median(wn_rel_maps[n]))
        proxies.setdefault("proxy_heavy_to_kept_relbeta", {})[n] = float(
            np.median(np.median(heavy_rel_ep, axis=0)) / max(kept_med_rel, 1e-30))
        # interpolation-flag burden
        zf = np.load(os.path.join(FLAG_DIR, n + "_flags.npz"))
        proxies.setdefault("proxy_flag_epoch_rate", {})[n] = float(int(zf["n_flag_epochs"]) / n_ep)
        proxies.setdefault("proxy_flag_ch_epoch_rate", {})[n] = float(int(zf["n_channel_epochs"]) / n_ep)
        proxies.setdefault("proxy_bad_epoch_rate", {})[n] = float(int(zf["n_bad_epochs"]) / n_ep)
        flag_info[n] = (n_ep, int(zf["n_flag_epochs"]), int(zf["n_channel_epochs"]), int(zf["n_bad_epochs"]))
        del P, rel

    # ======================= stage summary =======================
    summary_rows = []
    map_rows = []
    # whole-night CV (for context/validation)
    wn_mat_rel_table = np.stack([wn_rel_table[n] for n in keep_nights])  # (87, 226)
    wn_mat_rel_epmean = np.stack([wn_rel_maps[n] for n in keep_nights])
    wn_mat_abs_beta = np.stack([wn_abs_beta[n] for n in keep_nights])
    def cv_summary(M):
        mu = np.nanmean(M, axis=0); sd = np.nanstd(M, axis=0, ddof=1)
        cv = np.abs(sd / np.maximum(mu, 1e-30))
        return float(np.median(cv)), float(np.max(cv)), cv

    cv_wn_rel_med, cv_wn_rel_max, cv_wn_rel = cv_summary(wn_mat_rel_table)
    cv_wn_ep_med, cv_wn_ep_max, _ = cv_summary(wn_mat_rel_epmean)
    cv_wn_abs_med, cv_wn_abs_max, cv_wn_abs = cv_summary(wn_mat_abs_beta)
    r_wn_beta = pairwise_spearman(np.stack([wn_rel_maps[n] for n in keep_nights]))
    print(f"Whole-night: rel_table CV med/max = {cv_wn_rel_med:.3f}/{cv_wn_rel_max:.3f}; "
          f"rel_epochmean CV {cv_wn_ep_med:.3f}/{cv_wn_ep_max:.3f}; "
          f"abs_beta CV {cv_wn_abs_med:.3f}/{cv_wn_abs_max:.3f}; spatial r = {r_wn_beta:.3f}")

    summary_rows.append(dict(Stage="Whole-night", n_nights=len(keep_nights),
                             n_ep_median=np.nan,
                             rel_CV_median_delta=np.nan, rel_CV_median_theta=np.nan,
                             rel_CV_median_alpha=np.nan, rel_CV_median_sigma=np.nan,
                             rel_CV_median_beta=cv_wn_rel_med, rel_CV_max_beta=cv_wn_rel_max,
                             relCV_table_median_delta=np.nan, relCV_table_median_theta=np.nan,
                             relCV_table_median_alpha=np.nan, relCV_table_median_sigma=np.nan,
                             relCV_table_median_beta=cv_wn_rel_med, relCV_table_max_beta=cv_wn_rel_max,
                             abs_CV_median_beta=cv_wn_abs_med, abs_CV_max_beta=cv_wn_abs_max,
                             spatial_r_beta=r_wn_beta,
                             rel_beta_typical_mean=np.nan, rel_beta_typical_sd=np.nan))

    # per-state full band CV and beta spatial similarity
    state_cv_maps = {}
    state_mean_maps = {}
    state_cv_maps_table = {}
    state_mean_maps_table = {}
    common_nights = sorted(set.intersection(*[set(rel_maps[s].keys()) for s in range(5)]))
    for s in range(5):
        nlist = sorted(rel_maps[s].keys())
        maps = np.stack([rel_maps[s][n] for n in nlist])  # (nn,5,226)
        absb = np.stack([abs_beta[s][n] for n in nlist])
        row = dict(Stage=STAGES[s], n_nights=len(nlist),
                   n_ep_median=float(np.median([state_ne[s][n] for n in nlist])))
        # CV per band across nights
        for bi, b in enumerate(BANDS):
            mu = np.nanmean(maps[:, bi, :], axis=0)
            sd = np.nanstd(maps[:, bi, :], axis=0, ddof=1)
            cv = np.abs(sd / np.maximum(mu, 1e-30))
            row[f"rel_CV_median_{b}"] = float(np.nanmedian(cv))
            if b == "beta":
                row["rel_CV_max_beta"] = float(np.nanmax(cv))
                state_cv_maps[s] = cv
                state_mean_maps[s] = mu
        # absolute beta CV
        mu = np.nanmean(absb, axis=0); sd = np.nanstd(absb, axis=0, ddof=1)
        cvb = np.abs(sd / np.maximum(mu, 1e-30))
        row["abs_CV_median_beta"] = float(np.nanmedian(cvb))
        row["abs_CV_max_beta"] = float(np.nanmax(cvb))
        # Table-5a-style relative CV: median absolute power per band per state-night,
        # then each band divided by the sum of the five band medians.
        absmaps = np.stack([abs_state[s][n] for n in nlist])  # (nn,5,226)
        reltab = absmaps / np.maximum(absmaps.sum(axis=1, keepdims=True), 1e-30)
        for bi, b in enumerate(BANDS):
            mu_t = np.nanmean(reltab[:, bi, :], axis=0)
            sd_t = np.nanstd(reltab[:, bi, :], axis=0, ddof=1)
            cvt = np.abs(sd_t / np.maximum(mu_t, 1e-30))
            row[f"relCV_table_median_{b}"] = float(np.nanmedian(cvt))
            if b == "beta":
                row["relCV_table_max_beta"] = float(np.nanmax(cvt))
                state_cv_maps_table[s] = cvt
                state_mean_maps_table[s] = mu_t
        # spatial similarity of relative beta maps (all available nights and common nights)
        row["spatial_r_beta"] = pairwise_spearman(maps[:, 4, :])
        idx_c = [nlist.index(n) for n in common_nights]
        row["spatial_r_beta_common"] = pairwise_spearman(maps[idx_c, 4, :])
        # spatial similarity all bands (optional; just beta for now)
        # typical beta relative mean ± SD across nights (median across electrodes of mean and SD)
        mb = maps[:, 4, :]
        ch_mean = np.nanmean(mb, axis=0); ch_sd = np.nanstd(mb, axis=0, ddof=1)
        row["rel_beta_typical_mean"] = float(np.nanmedian(ch_mean))
        row["rel_beta_typical_sd"] = float(np.nanmedian(ch_sd))
        summary_rows.append(row)
        # save electrode maps for plotting
        for j, c in enumerate(KEEP_NAMES):
            map_rows.append(dict(Stage=STAGES[s], Channel=c,
                                 mean_rel_beta_epochmean=float(state_mean_maps[s][j]),
                                 cv_rel_beta_epochmean=float(state_cv_maps[s][j]),
                                 mean_rel_beta_table=float(state_mean_maps_table[s][j]),
                                 cv_rel_beta_table=float(state_cv_maps_table[s][j])))
        print(f"{STAGES[s]:4s} n={len(nlist):2d} | rel CV (epochmean) med: " +
              " ".join(f"{b}={row[f'rel_CV_median_{b}']:.3f}" for b in BANDS) +
              f" | rel CV (table) med: " +
              " ".join(f"{b}={row[f'relCV_table_median_{b}']:.3f}" for b in BANDS) +
              f" | abs_beta CV={row['abs_CV_median_beta']:.3f} | spatial r beta={row['spatial_r_beta']:.3f} "
              f"(common {row['spatial_r_beta_common']:.3f})")

    summ = pd.DataFrame(summary_rows)
    summ.to_csv(os.path.join(OUT_DIR, "emg_stage_beta_summary.csv"), index=False)
    pd.DataFrame(map_rows).to_csv(os.path.join(OUT_DIR, "emg_stage_electrode_maps.csv"), index=False)

    # ======================= night-level proxy correlations =======================
    nights = keep_nights
    night_df = pd.DataFrame({"Night": nights})
    for k in proxies:
        night_df[k] = [proxies[k][n] for n in nights]
    night_df["n_ep"] = [flag_info[n][0] for n in nights]
    night_df["n_flag_epochs"] = [flag_info[n][1] for n in nights]
    night_df["n_channel_epochs"] = [flag_info[n][2] for n in nights]
    night_df["n_bad_epochs"] = [flag_info[n][3] for n in nights]

    # nightly beta metrics (Table 5a relative definition + epoch-mean variant + abs)
    rel_table_mat = wn_mat_rel_table              # (87,226)
    rel_ep_mat = wn_mat_rel_epmean                 # (87,226)
    abs_beta_mat = wn_mat_abs_beta
    med_map = np.nanmedian(rel_table_mat, axis=0)  # typical relative beta per electrode
    rel_dev = np.nanmedian(np.abs(rel_table_mat - med_map[None, :]) / np.maximum(med_map[None, :], 1e-30), axis=1)
    rel_dev_ep = np.nanmedian(np.abs(rel_ep_mat - np.nanmedian(rel_ep_mat, axis=0)[None, :]) /
                              np.maximum(np.nanmedian(rel_ep_mat, axis=0)[None, :], 1e-30), axis=1)
    night_df["beta_rel_level_median"] = np.nanmedian(rel_table_mat, axis=1)
    night_df["beta_rel_level_epochmean"] = np.nanmedian(rel_ep_mat, axis=1)
    night_df["beta_abs_level_median_uV2"] = np.nanmedian(abs_beta_mat, axis=1)
    night_df["beta_rel_deviation"] = rel_dev
    night_df["beta_rel_deviation_epochmean"] = rel_dev_ep
    night_df["beta_rel_spatial_cv"] = (np.nanstd(rel_table_mat, axis=1) /
                                       np.maximum(np.nanmean(rel_table_mat, axis=1), 1e-30))
    night_df["beta_abs_spatial_cv"] = (np.nanstd(abs_beta_mat, axis=1) /
                                       np.maximum(np.nanmean(abs_beta_mat, axis=1), 1e-30))
    night_df.to_csv(os.path.join(OUT_DIR, "emg_proxy_nightly.csv"), index=False)

    proxy_names = ["proxy_heavy_relbeta", "proxy_heavy_absbeta_uV2",
                   "proxy_heavy_to_kept_relbeta", "proxy_flag_epoch_rate",
                   "proxy_flag_ch_epoch_rate", "proxy_bad_epoch_rate"]
    metrics = ["beta_rel_level_median", "beta_rel_level_epochmean",
               "beta_abs_level_median_uV2", "beta_rel_deviation",
               "beta_rel_deviation_epochmean", "beta_rel_spatial_cv", "beta_abs_spatial_cv"]
    print("\nSpearman correlations (n=87 nights):")
    print("proxy".ljust(30), " ".join(m[:18].rjust(18) for m in metrics[:4]))
    for pn in proxy_names:
        vals = []
        for m in metrics:
            r = spearmanr(night_df[pn], night_df[m])
            vals.append(f"{r.statistic:+.3f} (p={r.pvalue:.1e})")
        print(pn.ljust(30), " ".join(v.rjust(18) for v in vals[:4]))
    print("\nFull proxy x metric matrix (rho):")
    hdr = "proxy".ljust(30) + "".join(m[:14].rjust(16) for m in metrics)
    print(hdr)
    for pn in proxy_names:
        print(pn.ljust(30) + "".join(f"{spearmanr(night_df[pn], night_df[m]).statistic:+.3f}".rjust(16) for m in metrics))

    # per-electrode across-night Spearman with proxies
    el_rows = []
    for j, c in enumerate(KEEP_NAMES):
        mu = float(np.nanmean(rel_table_mat[:, j])); sd = float(np.nanstd(rel_table_mat[:, j], ddof=1))
        rec = dict(Channel=c, mean_rel_beta=mu, sd_rel_beta=sd,
                   cv_rel_beta=abs(sd / max(mu, 1e-30)))
        for pn in ["proxy_heavy_relbeta", "proxy_flag_ch_epoch_rate"]:
            rho, p = vec_spearman(rel_table_mat[:, j:j + 1], night_df[pn].values)
            rec[f"rho_{pn}"] = float(rho[0]); rec[f"p_{pn}"] = float(p[0])
        for pn in ["proxy_heavy_relbeta", "proxy_flag_ch_epoch_rate"]:
            rho, p = vec_spearman(rel_ep_mat[:, j:j + 1], night_df[pn].values)
            rec[f"rho_epochmean_{pn}"] = float(rho[0])
        el_rows.append(rec)
    el_df = pd.DataFrame(el_rows)
    el_df.to_csv(os.path.join(OUT_DIR, "emg_electrode_beta_proxy.csv"), index=False)
    print("\nPer-electrode Spearman with proxies (across 87 nights):")
    for pn in ["proxy_heavy_relbeta", "proxy_flag_ch_epoch_rate"]:
        for tag, pre in [("table", "rho_"), ("epochmean", "rho_epochmean_")]:
            col = pre + pn
            if col in el_df:
                v = el_df[col].values
                print(f"  {tag:9s} {pn:28s}: median={np.median(v):+.3f}, IQR=[{np.percentile(v,25):+.3f},{np.percentile(v,75):+.3f}], frac>0={np.mean(v>0):.2f}")

    # per-state night-level beta vs proxy correlations
    stage_rows = []
    for s in range(5):
        nlist = sorted(rel_maps[s].keys())
        idx = {n: i for i, n in enumerate(nlist)}
        beta_state = np.stack([rel_maps[s][n][4, :] for n in nlist])  # nn x 226 (epoch-mean rel beta per electrode)
        beta_night_med = np.median(beta_state, axis=1)
        row = dict(Stage=STAGES[s], n_nights=len(nlist))
        for pn in ["proxy_heavy_relbeta", "proxy_flag_ch_epoch_rate"]:
            x = np.array([proxies[pn][n] for n in nlist])
            r = spearmanr(x, beta_night_med)
            row[f"rho_nightlevel_{pn}"] = float(r.statistic)
            row[f"p_nightlevel_{pn}"] = float(r.pvalue)
            rho, p = vec_spearman(beta_state, x)
            row[f"rho_electrode_median_{pn}"] = float(np.nanmedian(rho))
            row[f"rho_electrode_frac_pos_{pn}"] = float(np.nanmean(rho > 0))
            row[f"rho_electrode_frac_sig_pos_{pn}"] = float(np.nanmean((rho > 0) & (p < 0.05)))
        stage_rows.append(row)
        print(f"stage {STAGES[s]:4s} n={len(nlist):2d} | "
              f"heavy_relbeta: night-med rho={row['rho_nightlevel_proxy_heavy_relbeta']:+.3f} (p={row['p_nightlevel_proxy_heavy_relbeta']:.1e}), "
              f"el-median rho={row['rho_electrode_median_proxy_heavy_relbeta']:+.3f}, frac pos={row['rho_electrode_frac_pos_proxy_heavy_relbeta']:.2f} | "
              f"flag: night-med rho={row['rho_nightlevel_proxy_flag_ch_epoch_rate']:+.3f} (p={row['p_nightlevel_proxy_flag_ch_epoch_rate']:.1e}), "
              f"el-median rho={row['rho_electrode_median_proxy_flag_ch_epoch_rate']:+.3f}")
    pd.DataFrame(stage_rows).to_csv(os.path.join(OUT_DIR, "emg_stage_proxy_correlations.csv"), index=False)

    print("\nProxy-proxy Spearman:")
    for i, a in enumerate(proxy_names):
        for b in proxy_names[i + 1:]:
            r = spearmanr(night_df[a], night_df[b])
            print(f"  {a} vs {b}: rho={r.statistic:+.3f} p={r.pvalue:.1e}")


if __name__ == "__main__":
    main()
