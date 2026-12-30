# -*- coding: utf-8 -*-
"""Figures H7 and H8: residual-EMG sensitivity of high-frequency (beta) markers.

H7_emg_beta_stage_sensitivity: stage-stratified beta CV (all bands), beta CV
    relative vs absolute, beta spatial-pattern similarity, direct 30-45 Hz EMG
    power by state (raw 250-Hz data), and per-state beta CV topographies
    (226 retained electrodes, 30 EMG-heavy positions grey).
H8_emg_proxy_beta_correlations: night-level direct EMG 30-45 Hz power vs beta
    level / spatial spread / map deviation, per-electrode correlations,
    per-state night-level correlations, and topography of the per-electrode
    correlation with EMG power.

Reads data/emg_sensitivity/*.csv produced by emg_sensitivity_analysis.py.
Outputs fig/heterogeneity_formal/H7_*.png/.pdf and H8_*.png/.pdf.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from scipy.stats import spearmanr
import mne
from mne.channels.layout import _find_topomap_coords

_PAPER = Path(__file__).resolve().parent.parent.parent
DATA = _PAPER / "data" / "emg_sensitivity"
OUT = _PAPER / "fig" / "heterogeneity_formal"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 10.5, "axes.titlesize": 11,
    "legend.fontsize": 8.5, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.15,
})

BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
NICE = {"delta": "Delta (0.5–4)", "theta": "Theta (4–8)", "alpha": "Alpha (8–12)",
        "sigma": "Sigma (12–16)", "beta": "Beta (16–30)"}
COL = {"delta": "#4C72B0", "theta": "#55A868", "alpha": "#C44E52",
       "sigma": "#8172B2", "beta": "#111111"}
STAGES = ["Wake", "N1", "N2", "N3", "REM"]
HEAVY = ["E62", "E63", "E64", "E69", "E70", "E71", "E72", "E74", "E75", "E76",
         "E84", "E85", "E86", "E96", "E97", "E98", "E162", "E163", "E164",
         "E171", "E172", "E173", "E179", "E180", "E181", "E182", "E192", "E193",
         "E194", "E202"]
ALL_CH = [f"E{i}" for i in range(1, 257)]
KEEP = [c for c in ALL_CH if c not in set(HEAVY)]

info = mne.create_info(ch_names=ALL_CH, sfreq=100.0, ch_types="eeg")
info.set_montage(mne.channels.make_standard_montage("GSN-HydroCel-256"))
picks = mne.pick_types(info, meg=False, eeg=True)
pos = np.array([info["chs"][p]["loc"][:2] for p in picks])
ch_names = [info["ch_names"][p] for p in picks]
idx_of = {c: i for i, c in enumerate(ch_names)}
heavy_idx = np.array([idx_of[c] for c in HEAVY])
keep_idx = np.array([i for i in range(len(ch_names)) if i not in set(heavy_idx)])
HEAD_RADIUS = float(np.hypot(pos[:, 0], pos[:, 1]).max() * 1.01)
info_keep = mne.pick_info(info, keep_idx.tolist(), copy=True)
_xy_all = _find_topomap_coords(info, picks, sphere=(0, 0, 0, HEAD_RADIUS))
pos_heavy = _xy_all[heavy_idx]


def style_topomap(ax, vals, vmin, vmax, title=None, cmap="RdYlBu_r", contours=4):
    v = np.array([vals[c] for c in KEEP], dtype=float)
    im, _ = mne.viz.plot_topomap(v, info_keep, axes=ax, cmap=cmap, vlim=(vmin, vmax),
                                 contours=contours, show=False, extrapolate="head",
                                 sphere=(0, 0, 0, HEAD_RADIUS))
    ax.scatter(pos_heavy[:, 0], pos_heavy[:, 1], s=7, c="0.62", marker="o",
               linewidths=0, zorder=5)
    if title:
        ax.set_title(title, fontsize=10)
    return im


def make_h7():
    summ = pd.read_csv(DATA / "emg_stage_beta_summary.csv").set_index("Stage")
    maps = pd.read_csv(DATA / "emg_stage_electrode_maps.csv")
    maps_wide = {st: maps[maps["Stage"] == st].set_index("Channel") for st in STAGES}
    state_n = [int(summ.loc[s, "n_nights"]) for s in STAGES]

    fig = plt.figure(figsize=(18.5, 9.4))
    gs = GridSpec(2, 20, height_ratios=[1.0, 1.22], hspace=0.62, wspace=2.2, figure=fig)
    ax_a = fig.add_subplot(gs[0, 0:4])
    ax_b = fig.add_subplot(gs[0, 5:9])
    ax_c = fig.add_subplot(gs[0, 10:14])
    ax_d = fig.add_subplot(gs[0, 15:20])
    ax_t = [fig.add_subplot(gs[1, 4 * i:4 * i + 4]) for i in range(5)]

    x = np.arange(len(STAGES))
    # (a) relative CV (Table-5a style) across stages for all bands
    for b in BANDS:
        y = [summ.loc[s, f"relCV_table_median_{b}"] for s in STAGES]
        ax_a.plot(x, y, marker="o", ms=5, lw=2.4 if b == "beta" else 1.5,
                  color=COL[b], label=NICE[b], zorder=5 if b == "beta" else 3)
    ax_a.set_xticks(x); ax_a.set_xticklabels(STAGES)
    ax_a.set_ylabel("Cross-night CV (median across 226 electrodes)")
    ax_a.set_title("(a) Relative-power CV across states")
    ax_a.set_ylim(0, 1.10)
    ax_a.grid(alpha=0.25, ls=":")
    ax_a.legend(loc="upper center", ncol=3, frameon=True, framealpha=0.95,
                facecolor="white", edgecolor="none", handlelength=1.2,
                columnspacing=0.8, fontsize=7.3)

    # (b) beta relative vs absolute CV median per stage
    y_rel = [summ.loc[s, "relCV_table_median_beta"] for s in STAGES]
    y_abs = [summ.loc[s, "abs_CV_median_beta"] for s in STAGES]
    w = 0.36
    ax_b.bar(x - w / 2, y_rel, width=w, color="#C44E52", label="Relative beta CV")
    ax_b.bar(x + w / 2, y_abs, width=w, color="#7f7f7f", label="Absolute beta CV")
    for xi, (r, a) in enumerate(zip(y_rel, y_abs)):
        ax_b.text(xi - w / 2, r + 0.012, f"{r:.2f}", ha="center", va="bottom", fontsize=8)
        ax_b.text(xi + w / 2, a + 0.012, f"{a:.2f}", ha="center", va="bottom", fontsize=8)
    ax_b.text(0.02, 0.97, "Whole-night (all epochs):\nrelative %.2f, absolute %.2f" % (
        summ.loc["Whole-night", "relCV_table_median_beta"], summ.loc["Whole-night", "abs_CV_median_beta"]),
        transform=ax_b.transAxes, va="top", fontsize=7.8,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="0.85", alpha=0.9))
    ax_b.set_xticks(x); ax_b.set_xticklabels(STAGES)
    ax_b.set_xlim(-0.6, 4.9)
    ax_b.set_ylabel("Cross-night CV (median across electrodes)")
    ax_b.set_title("(b) Beta CV: relative vs absolute")
    ax_b.set_ylim(0, 0.75)
    ax_b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), frameon=False, ncol=2)
    ax_b.grid(axis="y", alpha=0.25, ls=":")

    # (c) beta spatial-pattern similarity (common nights)
    rvals = [summ.loc[s, "spatial_r_beta_common"] for s in STAGES]
    ax_c.bar(x, rvals, width=0.62, color="#4C72B0")
    for xi, rv in enumerate(rvals):
        ax_c.text(xi, rv + 0.01, f"{rv:.3f}", ha="center", va="bottom", fontsize=8.5)
    ax_c.set_xticks(x); ax_c.set_xticklabels(STAGES)
    ax_c.set_ylim(0.45, 0.72)
    ax_c.set_ylabel("Mean pairwise Spearman r (226 electrodes)")
    ax_c.set_title("(c) Beta spatial-pattern similarity")
    ax_c.grid(axis="y", alpha=0.25, ls=":")

    # (d) direct 30-45 Hz EMG power by state (median + IQR, log axis)
    med = np.array([summ.loc[s, "emg30_45_ref_median_uV2"] for s in STAGES])
    q25 = np.array([summ.loc[s, "emg30_45_ref_q25_uV2"] for s in STAGES])
    q75 = np.array([summ.loc[s, "emg30_45_ref_q75_uV2"] for s in STAGES])
    ax_d.bar(x, med, width=0.62, color="#C9A227")
    ax_d.set_yscale("log")
    ax_d.vlines(x, q25, q75, color="0.2", lw=1.2)
    ax_d.scatter(x, q25, marker="_", s=40, color="0.2", zorder=5)
    ax_d.scatter(x, q75, marker="_", s=40, color="0.2", zorder=5)
    for xi, v, qh in zip(x, med, q75):
        ax_d.text(xi, qh * 1.12, f"{v:.2f}", ha="center", va="bottom", fontsize=7.8)
    ax_d.set_xticks(x); ax_d.set_xticklabels(STAGES)
    ax_d.set_ylim(0.4, 3.2)
    ax_d.set_ylabel("30–45 Hz EMG-band power (µV², log scale)")
    ax_d.set_title("(d) Direct 30–45 Hz EMG power by state")
    ax_d.grid(axis="y", alpha=0.25, ls=":", which="both")

    # bottom row: per-state relative beta CV topographies (Table-5a style)
    vmin, vmax = 0.15, 0.80
    im = None
    for j, st in enumerate(STAGES):
        vals = maps_wide[st]["cv_rel_beta_table"]
        medcv = float(np.median(vals)); mx = float(vals.max())
        im = style_topomap(ax_t[j], vals, vmin, vmax,
                           title=f"{st} (n={state_n[j]})\nmedian CV = {medcv:.3f}, max = {mx:.2f}")
    cb = fig.colorbar(im, ax=ax_t, fraction=0.015, pad=0.012, orientation="vertical")
    cb.set_label("Cross-night CV of relative beta (color capped at 0.15–0.80)")
    cb.set_ticks([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])

    fig.suptitle("Residual-EMG sensitivity of beta variability across sleep states (87 nights; 226 electrodes)\n"
                 "EMG-band power: median 30–45 Hz power at the 32 lateral temporal–facial leads measured on raw 250-Hz data; "
                 "30 EMG-heavy electrodes excluded from maps (grey dots)",
                 fontsize=12.2, fontweight="bold", y=1.035)
    base = OUT / "H7_emg_beta_stage_sensitivity"
    print("[H7] saving", flush=True)
    fig.savefig(str(base) + ".png", dpi=300, facecolor="white")
    fig.savefig(str(base) + ".pdf", facecolor="white")
    plt.close(fig)
    print("[saved]", base, flush=True)


def make_h8():
    n = pd.read_csv(DATA / "emg_nightly_metrics.csv")
    e = pd.read_csv(DATA / "emg_electrode_beta_emg.csv")
    s = pd.read_csv(DATA / "emg_stage_correlations.csv").set_index("Stage")
    e_by_ch = e.set_index("Channel")

    fig = plt.figure(figsize=(16.5, 9.4))
    gs = GridSpec(2, 3, hspace=0.38, wspace=0.30, figure=fig)
    ax1 = fig.add_subplot(gs[0, 0]); ax2 = fig.add_subplot(gs[0, 1]); ax3 = fig.add_subplot(gs[0, 2])
    ax4 = fig.add_subplot(gs[1, 0]); ax5 = fig.add_subplot(gs[1, 1]); ax6 = fig.add_subplot(gs[1, 2])

    def scatter(ax, xv, yv, xlab, ylab, title, color="#4C72B0"):
        r = spearmanr(xv, yv)
        ax.scatter(xv, yv, s=24, alpha=0.75, color=color, edgecolors="white", linewidths=0.3)
        z = np.polyfit(xv, yv, 1)
        xx = np.linspace(np.min(xv), np.max(xv), 50)
        ax.plot(xx, np.polyval(z, xx), color="0.3", lw=1.2)
        ax.set_xlabel(xlab); ax.set_ylabel(ylab); ax.set_title(title)
        ax.text(0.03, 0.95, f"Spearman ρ = {r.statistic:+.3f}\np = {r.pvalue:.1e}  (n=87)",
                transform=ax.transAxes, va="top", fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.8", alpha=0.9))
        ax.grid(alpha=0.2, ls=":")

    scatter(ax1, n["emg30_45_ref_log10"], n["beta_rel_level_median"],
            "log10 30–45 Hz EMG power, 32 lateral leads (µV²)",
            "Nightly relative beta (median, 226 electrodes)",
            "(a) Direct EMG-band power vs relative beta level", color="#4C72B0")
    scatter(ax2, n["emg30_45_ref_log10"], n["beta_rel_spatial_cv"],
            "log10 30–45 Hz EMG power, 32 lateral leads (µV²)",
            "Nightly spatial CV of relative beta (across electrodes)",
            "(b) EMG-band power vs beta spatial spread", color="#8172B2")
    scatter(ax3, n["emg30_45_ref_log10"], n["beta_rel_deviation"],
            "log10 30–45 Hz EMG power, 32 lateral leads (µV²)",
            "Median relative deviation from 87-night beta map",
            "(c) EMG-band power vs beta map deviation", color="#55A868")

    plot_el = e.dropna(subset=["rho_emg_ref"])
    bins = np.linspace(-0.2, 1.0, 25)
    ax4.hist(plot_el["rho_emg_ref"], bins=bins, alpha=0.78, color="#4C72B0",
             label="32 lateral temporal–facial leads")
    ax4.axvline(0, color="0.2", lw=1, ls=":")
    ax4.axvline(plot_el["rho_emg_ref"].median(), color="#4C72B0", lw=1.2, ls="--",
                label=f"median r = {plot_el['rho_emg_ref'].median():+.3f}")
    ax4.set_xlabel("Per-electrode Spearman r across 87 nights")
    ax4.set_ylabel("Number of electrodes")
    ax4.set_title("(d) Electrode-wise correlation of relative beta with EMG power")
    ax4.legend(frameon=False, fontsize=7.6, loc="upper left")
    ax4.grid(alpha=0.2, ls=":")

    xs = np.arange(len(STAGES)); w = 0.36
    r1 = [s.loc[st, "rho_nightlevel_emg_ref"] for st in STAGES]
    r2 = [s.loc[st, "rho_electrode_median_emg_ref"] for st in STAGES]
    ax5.bar(xs - w / 2, r1, width=w, color="#4C72B0", label="night-level (median beta)")
    ax5.bar(xs + w / 2, r2, width=w, color="#C9A227", label="electrode-median r")
    for xi, a, b in zip(xs, r1, r2):
        ax5.text(xi - w / 2, a + (0.015 if a >= 0 else -0.03), f"{a:.2f}", ha="center",
                 va="bottom" if a >= 0 else "top", fontsize=8)
        ax5.text(xi + w / 2, b + (0.015 if b >= 0 else -0.03), f"{b:.2f}", ha="center",
                 va="bottom" if b >= 0 else "top", fontsize=8)
    ax5.axhline(0, color="0.3", lw=0.8)
    ax5.set_xticks(xs); ax5.set_xticklabels(STAGES)
    ax5.set_ylim(-0.18, 1.05)
    ax5.set_ylabel("Spearman ρ (beta vs direct EMG power)")
    ax5.set_title("(e) EMG–beta coupling within each YASA stage")
    ax5.legend(frameon=False, fontsize=7.8, loc="upper right")
    ax5.grid(axis="y", alpha=0.2, ls=":")

    vals = e_by_ch["rho_emg_ref"]
    vmin, vmax = -0.2, 0.95
    im = style_topomap(ax6, vals, vmin, vmax)
    ax6.set_title(f"(f) Per-electrode r with 30–45 Hz EMG power\nmedian r = {vals.median():+.3f}")
    cb = fig.colorbar(im, ax=ax6, fraction=0.046, pad=0.04)
    cb.set_label("Spearman r across 87 nights")

    fig.suptitle("Night-level direct EMG-band power tracks beta amplitude, not beta spatial spread (87 nights)",
                 fontsize=13, fontweight="bold", y=1.02)
    base = OUT / "H8_emg_beta_correlations"
    print("[H8] saving", flush=True)
    fig.savefig(str(base) + ".png", dpi=300, facecolor="white")
    fig.savefig(str(base) + ".pdf", facecolor="white")
    plt.close(fig)
    print("[saved]", base, flush=True)


if __name__ == "__main__":
    print("[start] H7", flush=True)
    make_h7()
    print("[start] H8", flush=True)
    make_h8()
