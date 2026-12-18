# 3. Results

## 3.1 Data completeness and channel quality

Of the 101 recorded nights, 94 retained a complete raw signal file in the public archive. Two of these (Nathalie-43 and Nathalie-45) could not be read and were excluded, leaving **92 nights** of analysable 256-channel data (mean duration 8.2 ± 1.0 h; range 5.4–11.0 h; recording period 2 September – 11 December 2017).

The conservative bad-channel detector (Section 2.3) flagged channels on only **1 of the 92 nights**. On Nathalie-3, three channels (E132, E186, E196) were near-flat (within-window variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation 0.00–0.14) and were interpolated. No night required more than three interpolations, and on the remaining 91 nights no channel met any flagging criterion. Across all 92 nights the *median inter-channel* correlation with local neighbours was very high (0.97–0.99), indicating generally clean recordings.

A screening pass was also run with the variance gate removed from the low-correlation criterion, to quantify the cost of that safeguard. Without the gate, 15 channels were flagged across 11 nights, of which **14 were vertex-adjacent electrodes** (E45, E132, E81, E186, E9) — artefact-attenuated channels near the Cz reference rather than defective ones. The variance gate therefore removed ~93% of false positives while retaining all three genuinely dead channels. This is reported here because it is a general caution for any vertex-referenced dense-array dataset.

## 3.2 Whole-brain spectral power: night-to-night variability

Cross-night coefficients of variation for band power are summarised in Table 2. Averaged over the montage, **beta power was the least stable marker (median CV = 0.492; range 0.318–7.667)** and **theta the most stable (0.215)**. The ordering was beta > delta > alpha > theta ≈ sigma. Notably, the CV maxima were 10–20× the medians (up to 7.67), indicating a small number of spatially localised, highly volatile electrode sites rather than a globally unstable signal.

**Table 2. Cross-night coefficient of variation of whole-brain markers (92 nights).**

| Marker | Type | Median CV | Spatial range of CV (min–max) |
|---|---|---|---|
| Power_delta | scalp topography | 0.444 | 0.321 – 7.158 |
| Power_theta | scalp topography | 0.215 | — – 6.300 |
| Power_alpha | scalp topography | 0.313 | — – 6.059 |
| Power_sigma | scalp topography | 0.212 | — – 7.583 |
| Power_beta | scalp topography | 0.492 | 0.318 – 7.667 |
| SpindleDensity_SS | scalp topography | 0.461 | — – 6.565 |
| SlowWaveDensity_SW | scalp topography | 0.451 | — – 1.898 |
| SpindleDensity_YASA | scalp topography | 1.234 | 0.905 – 3.527 |
| Coupling_PAC | scalp topography | 0.093 | 0.064 – 0.247 |
| APGradient_delta | global scalar | 0.531 | — |
| APGradient_theta | global scalar | 0.165 | — |
| APGradient_alpha | global scalar | 0.136 | — |
| APGradient_sigma | global scalar | 0.110 | — |
| APGradient_beta | global scalar | 0.200 | — |
| Source_rel_delta | source ROI | 0.108 | — – 0.189 |
| Source_rel_theta | source ROI | 0.195 | — – 0.259 |
| Source_rel_alpha | source ROI | 0.506 | — – 1.312 |
| Source_rel_sigma | source ROI | 0.481 | — – 0.865 |
| Source_rel_beta | source ROI | 0.854 | — – 1.562 |
| Source_abs_delta | source ROI | 0.469 | — – 0.728 |
| Source_abs_theta | source ROI | 0.235 | — – 0.717 |
| Source_abs_alpha | source ROI | 0.290 | — – 1.545 |
| Source_abs_sigma | source ROI | 0.292 | — – 0.783 |
| Source_abs_beta | source ROI | 0.665 | — – 1.432 |

The *spatial* pattern of instability was band-specific. Delta power was most reproducible over postero-lateral sites (lowest CV at E226, E231, E236; CV ≈ 0.32) and most volatile over anterior/midline sites, whereas beta power showed the opposite gradient (lowest CV at E15, E8, E16; ≈ 0.32). Across channels, CV was positively correlated with mean power for theta (Spearman ρ = +0.526, p = 1.4 × 10⁻¹⁹), alpha (+0.426, p = 1.1 × 10⁻¹²) and delta (+0.248, p = 6.1 × 10⁻⁵), meaning that the highest-amplitude locations also fluctuate most in relative terms.

## 3.3 Spindle and slow-wave event detection

Event detection revealed a **substantial and unexpected divergence between the two detectors** (Table 3). SSSM yielded a median density of 0.174 detections/min per channel (range 0.000–0.369), consistent with conventional spindle-density estimates. YASA, by contrast, yielded a median of only **0.004 detections/min**, and produced **zero detections in 36.6% of all night × channel combinations**.

**Table 3. Agreement between the two spindle detectors (92 nights × 256 channels).**

| Comparison | Statistic | Value |
|---|---|---|
| Per-channel density (across-night median) | SSSM median | 0.174 /min |
| | YASA median | 0.004 /min |
| Channel-level agreement (n = 256) | Pearson *r* | **−0.244** (p = 7.9 × 10⁻⁵) |
| | Spearman ρ | **−0.299** (p = 1.1 × 10⁻⁶) |
| Night-level agreement (n = 92) | Spearman ρ | +0.066 (p = 0.53, n.s.) |
| Zero detections | share of night × channel cells | 36.6% |

The channel-level correlation is **negative**: channels that SSSM identifies as spindle-rich are, if anything, those where YASA detects fewer spindles. The night-level correlation is indistinguishable from zero. The two detectors therefore do not index the same phenomenon in this dataset, and the resulting CV for YASA spindle density (1.234, the highest of all markers) should be read as **detection instability rather than biological variability**.

A **count floor effect** was also evident for the SSSM-derived markers: across channels, CV was almost perfectly inversely related to detection rate (SSSM spindle density: Spearman ρ = **−0.951**, p = 5.4 × 10⁻¹³²; slow-wave density: ρ = −0.864, p = 1.5 × 10⁻⁷⁷). Channels with few events necessarily show large relative fluctuations. The CV of count-based markers consequently overstates heterogeneity unless the count floor is accounted for.

Slow-wave event density (SSSM) was strongly correlated across channels with spindle density (Spearman ρ = +0.89), as expected from a shared generative model.

## 3.4 Slow wave–spindle coupling

The Tort modulation index was remarkably **uniform and low**: median MI = 0.001336, interquartile range [0.001284, 0.001378], maximum 0.001543 (Table 2; CV = 0.093, the lowest of all markers). The full range across the entire montage amounted to only **1.155× the median**.

To calibrate this value, a **positive control** was constructed: a synthetic signal consisting of a 14 Hz oscillation whose amplitude was strongly modulated (modulation depth 0.9) by a 1 Hz phase, processed through the identical analysis chain, yielded MI = 0.0025. The observed values therefore lie at roughly half the level produced by deliberately strong coupling, and — more importantly — occupy an extremely narrow dynamic range.

Two consequences follow, and they must be stated plainly. First, whole-night, stage-agnostic coupling is **spatially near-uniform**, so an MI map computed in this way has limited utility as a spatial marker; slow-wave/spindle coupling is known to be stage-dependent (Mölle et al., 2002; Klinzing et al., 2016), and pooling all stages necessarily dilutes it. Second, the low CV of MI (0.093) is **not** evidence that coupling is a stable individual trait; a quantity whose dynamic range is compressed by construction will show low variance irrespective of its reliability. Across channels, MI CV was positively correlated with MI itself (ρ = +0.501, p = 1.2 × 10⁻¹⁷), confirming that the apparently stable channels are simply those where the index is uniformly near the floor.

## 3.5 Hemispheric asymmetry and antero-posterior gradient

The antero-posterior gradient showed the expected physiological pattern (Table 4): **delta power was strongly anterior-dominant (anterior/posterior ratio = 1.448 ± 0.768)**, whereas alpha (0.681 ± 0.092) and sigma (0.379 ± 0.042) were posterior-dominant, consistent with the known occipital concentration of alpha and the centro-parietal maximum of spindles (Zeitlhofer et al., 1997).

**Table 4. Antero-posterior gradient and hemispheric asymmetry (92 nights).**

| Band | AP gradient (mean ± SD) | AP CV | LI: median abs. mean | LI: median cross-night SD | LI: max abs. mean |
|---|---|---|---|---|---|
| delta | **1.448 ± 0.768** | **0.531** | 0.012 | 0.051 | 0.049 |
| theta | 0.642 ± 0.106 | 0.165 | 0.018 | 0.057 | 0.143 |
| alpha | 0.681 ± 0.092 | 0.136 | 0.027 | 0.057 | 0.194 |
| sigma | 0.379 ± 0.042 | **0.110** | 0.017 | 0.053 | 0.081 |
| beta | 0.442 ± 0.089 | 0.200 | 0.006 | 0.034 | 0.066 |

The delta gradient was by far the most unstable marker of the entire set in relative terms (CV = 0.531) — its night-to-night standard deviation (0.768) exceeded half its mean. The sigma gradient, in contrast, was the most stable scalar (CV = 0.110).

Hemispheric asymmetry was small in magnitude across all bands (median absolute laterality index 0.006–0.027, i.e. <3% side-to-side difference) while fluctuating with a median cross-night SD of ~0.03–0.06. In other words, there was no consistent left–right dominance, and the night-to-night fluctuation was of the same order as the effect itself.

## 3.6 Source-space power and the stability of spatial patterns

Source reconstruction yielded a striking dissociation (Table 5). The **relative** spectral profile was highly reproducible for slow activity (delta median CV = 0.108, theta = 0.195) but progressively unstable toward faster rhythms (alpha = 0.506, sigma = 0.481, beta = 0.854). The **absolute** power per region followed a *different* ordering, with delta becoming the least stable (0.469) and alpha/sigma comparatively stable (0.290/0.292).

**Table 5. Source-space variability and spatial-pattern stability (92 nights, 68 DK regions).**

| Measure | Mean pairwise *r* | SD | Min | Max |
|---|---|---|---|---|
| Stability_rel_profile | **0.983** | 0.043 | 0.721 | 1.000 |
| Stability_abs_spatial | 0.939 | 0.080 | 0.501 | 0.994 |
| Stability_abs_raw | 0.934 | 0.100 | 0.446 | 0.997 |
| Stability_rel_spatial | 0.848 | 0.096 | 0.258 | 0.974 |

The pairwise correlation of the per-region relative spectral profile across all 4,186 night pairs was **r = 0.983** (min 0.721) — the highest reproducibility of any marker measured. When the *spatial* pattern was isolated by removing global amplitude (band-wise normalisation), reproducibility remained high but dropped to r = 0.939 (absolute) and r = 0.848 (relative). The drop from 0.983 to 0.848 quantifies the distinction that motivated this analysis: **the regional spectral shape of an individual's brain is almost invariant across three months, whereas the spatial distribution of power within that shape varies meaningfully night to night.**

## 3.7 Cross-marker comparison and temporal drift

Ranking all markers by median CV (Table 2, Figure X) gives a clear hierarchy. The lowest values belonged to PAC (0.093), source-relative delta (0.108), and the sigma AP gradient (0.110); the highest to YASA spindle density (1.234), source-relative beta (0.854), and source-absolute beta (0.665).

Finally, several markers showed a **monotonic drift across the recording period** (night index vs marker, Spearman): delta power declined steadily (ρ = **−0.412**, p = 4.6 × 10⁻⁵), beta power increased (ρ = **+0.383**, p = 1.6 × 10⁻⁴), and slow-wave event density declined (ρ = **−0.345**, p = 7.5 × 10⁻⁴). Spindle density (SSSM ρ = −0.073; YASA ρ = −0.066), and PAC (ρ = −0.008) showed no such trend.

This is an important qualification of every CV reported above: the cross-night dispersion of delta, beta and slow-wave markers is **not** stationary night-to-night noise. Part of it is a slow, systematic change over the three months of recording (September to December), which CV cannot distinguish from random fluctuation and which would not be removed by recording more nights within a season.

---

*Note: figure numbers and the final Results/Discussion cross-references will be finalised when the figures are produced. Table 2–5 values are computed directly from `heterogeneity_results.xlsx` (all 92 nights); the detector-agreement, floor-effect, positive-control and drift statistics are computed from the per-night records and the asymmetry/coupling arrays.*
