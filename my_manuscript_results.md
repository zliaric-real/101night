# 3. Results

Two sets of analyses are reported. The first is a single-channel analysis — automatic sleep staging from one EEG derivation plus one EOG channel (E21 and E248 respectively), the stage-transition structure, single-channel characteristic-wave detection, and a data-driven classification of individual epochs from multi-domain features of that same channel. The second asks whether adding spatial information — 256-channel spectral topography, state-conditioned topographies, coupling, asymmetry, and source-space estimates — changes the picture, and is reported alongside the single-channel results. A final analysis returns to the single-channel metrics to ask how many nights are required for a stable estimate.

All single-channel statistics, including the convergence analysis at the end, are computed over the sleep period only, on 88 nights assembled from 92 files; the rule that defines the sleep period, the merging of segmentally recorded nights, and the resulting sample sizes and trimmed durations are set out below.

## 3.1 Database, quality control and exclusions

Of the 101 recordings in the public archive, 94 retained a complete raw signal file. Two of these (Nathalie-43 and Nathalie-45) were unreadable and excluded, leaving 92 analysable records. Three of those records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to 88 independent nights. Segmentally recorded nights were assembled into single nights before analysis, so every statistic below is computed per night rather than per file; the recording period spanned 2 September to 11 December 2017.

The two analyses draw on the archive differently. The whole-brain analysis (sensor- and source-space) retains wake and rests on 87 nights: every night is used except Nathalie-3, whose interpolated channels generated the artefact described under epoch-level exclusions below. The single-channel analysis instead merges the segmental re-recordings into single nights and restricts every statistic to the sleep period defined below; its N is therefore 88 nights.

The sleep period. For the single-channel analysis, the sleep period of each night is defined by an explicit rule: scanning from the start of the recording, the first epoch of the first run of ten consecutive non-wake epochs (10 × 30 s = 5 min) marks sleep onset, and everything before that point is discarded; the record is then trimmed at the other end to the last non-wake epoch, so the final awakening is excluded as well. Intra-sleep wakefulness is retained, and no quantity describing the pre-sleep period (sleep-onset latency, or sleep efficiency expressed against the recording) is reported. Three nights contained no qualifying run (Nathalie-27, -67 and -95) and were retained in full. The three nights acquired in more than one segment (Nathalie-27, -34, -95) were assembled into single nights — segment membership by file name, segment order by the recording timestamp stored in each file — and the intervals between segments are filled with wake; night 95 is affected substantially (an 8.1-h interval). Applied to the 92 files, the procedure leaves 88 nights (85 single-file nights plus three multi-segment nights), trimmed by a median of 40.5 min at the start (range 0–236 min; 0 for the three nights retained in full) and 0.5 min at the end (range 0–263 min), and therefore retains 76,744 of 87,347 epochs (12.1% discarded); the retained total includes 1,306 epochs of inserted inter-segment intervals. The resulting sleep period lasted 7.27 ± 1.89 h per night (range 1.21–11.95 h) and contained 6.49 ± 1.99 h of scored sleep. Every single-channel statistic below is computed on that basis.

Channel quality. The conservative bad-channel detector described in Methods flagged channels on 1 of the 92 records: on Nathalie-3, three channels (E132, E186, E196) were near-flat (within-window variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation 0.00–0.14) and were interpolated. No other record required interpolation, and inter-channel correlations with local neighbours were 0.97–0.99 throughout. Nathalie-3 is included in the single-channel analysis, which uses E21 and E248 (neither interpolated), and excluded from the whole-brain analyses.

Recording artefacts. A second, independent artefact was identified in the raw signals: whole-montage dropouts, in which all 256 channels fall to exactly zero simultaneously. On Nathalie-38, every channel was exactly zero for 51.8% of a 26-min window (1.84–2.27 h), and zero fractions of 32–45% were found in the remaining half-hour windows scanned (1.50–2.00 h, 5.00–5.50 h, 5.50–6.00 h). Such segments contain no signal.

Epoch-level exclusions. One record, Nathalie-3, was excluded from all epoch-level and whole-brain analyses before this step. Its three interpolated channels (E132, E186, E196) produced band power up to 270 times the montage median on that night, an artefact large enough to dominate any cross-night dispersion statistic. The remaining 87 nights contributed 85,159 epochs. Epochs whose feature vector was entirely zero were then removed (505, 0.6%), together with epochs whose across-band power fell below one-millionth of that night's median (a further 253), leaving 84,401 epochs from those 87 nights. Motion artefacts were retained and no stage-based selection was applied; these epoch-level analyses are wake-inclusive. Several epoch sets are reported: 78,766 sleep-period epochs from 88 nights form the fitting set for the single-channel clustering; 84,401 whole-record epochs from 87 nights underlie the epoch-level whole-brain analyses; and 66,770 sleep-period epochs from 85 nights are the subset on which the cluster-to-stage agreement was evaluated.

## 3.2 Sleep staging and stage-transition dynamics

Sleep stages were assigned with an automated classifier [17] applied to a single EEG derivation (E21) together with one electro-oculographic channel (E248), at 30-s resolution, using the standard five-stage output (Wake, N1, N2, N3, REM).

Table 1. Sleep-stage composition within the sleep period, and its night-to-night stability (88 nights; 30-s epochs; sleep period as defined above).

| Stage            | Share of sleep period (mean ± SD) | Median | Range (min–max) | Cross-night CV | Lag-1 autocorrelation |
| :--------------- | :-------------------------------- | :----- | :-------------- | :------------- | :-------------------- |
| Wake             | 12.0 ± 17.1 %                     | 4.4 %  | 0.8 – 89.7 %    | 1.423          | +0.112 (n.s.)         |
| N1               | 7.7 ± 3.7 %                       | 7.0 %  | 0.3 – 25.4 %    | 0.484          | −0.000 (n.s.)         |
| N2               | 40.9 ± 9.4 %                      | 41.8 % | 4.8 – 61.7 %    | 0.229          | +0.219                |
| N3               | 25.8 ± 9.0 %                      | 27.5 % | 0.0 – 49.2 %    | 0.348          | −0.054 (n.s.)         |
| REM              | 13.6 ± 6.7 %                      | 14.1 % | 0.0 – 27.8 %    | 0.490          | +0.199 (n.s.)         |
| Total sleep time (TST, h) | 6.49 ± 1.99              | —      | —               | 0.307          | —                     |
| Sleep period (h) | 7.27 ± 1.89                       | —      | 1.21 – 11.95    | 0.260          | —                     |

Wake within the sleep period was small but highly skewed: its mean share was 12.0 % against a median of 4.4 %, and its range spanned two orders of magnitude; the mean was dominated by the three nights retained in full for want of a qualifying onset run (CV = 1.423). The sleep period itself varied more than threefold between nights (1.21–11.95 h), most of that range coming from the single inserted interval in night 95. Apart from N2, the night-to-night variability of every stage fraction was large (CV 0.35–1.42), and lag-1 autocorrelation was weak throughout (|r| ≤ 0.22; only N2 reached +0.219).

Within the sleep periods, 12,189 stage changes occurred over 76,656 consecutive epoch pairs, or 19.1 transitions per hour of sleep period (total sleep period 639.5 h; Table 2).

Table 2. Stage-transition probabilities within the sleep period (entry = P(next | current); n = 76,656 epoch pairs).

| From \ To | Wake  | N1    | N2    | N3    | REM   |
| :-------- | :---- | :---- | :---- | :---- | :---- |
| Wake      | 0.783 | 0.113 | 0.057 | 0.007 | 0.039 |
| N1        | 0.074 | 0.517 | 0.320 | 0.003 | 0.085 |
| N2        | 0.023 | 0.038 | 0.863 | 0.057 | 0.019 |
| N3        | 0.012 | 0.004 | 0.077 | 0.907 | 0.000 |
| REM       | 0.036 | 0.048 | 0.044 | 0.001 | 0.872 |

Transitions were strongly diagonal-dominant: N3 was the stickiest state (0.907 self-transition) and REM almost as much (0.872), whereas N1 was the least stable (0.517) and most often led to N2 (0.320). REM and N3 were almost never adjacent.

**Sleep cycles.** Applying the Feinberg–Floyd definition to the 84 nights that contained at least one qualifying cycle yielded 334 cycles (3.98 per night); 269 were terminated by a REM period and 65 were truncated at the last NREM epoch. Mean cycle duration was 95.4 ± 47.7 min (median 85.0 min). Duration peaked at the second cycle (114.2 ± 46.7 min) and shortened thereafter (100.7, 75.9, 59.2 and 55.9 min for cycles 3 to 6), and the first cycle was shorter than the second (103.1 vs 114.2 min; medians 78.3 vs 105.2). Night-to-night variability was of the same order as that of the macrostructural metrics: the cross-night CV was 0.319 for the number of cycles, 0.364 for mean cycle duration and 0.587 for the duration of the first cycle, and the within-night CV of cycle duration (nights with at least three cycles, n = 75) was 0.384. Neither the number of cycles nor their mean duration drifted across the recording period (ρ = +0.11, p = 0.33; ρ = −0.13, p = 0.24; Fig. 12).

A fractal-cycle estimate derived from the aperiodic exponent [23] returned 2.31 cycles per night (median duration 91.2 min), with 70% of its peaks falling within 5 min of a REM period. Its cycle count did not exceed that of phase-randomised surrogates of the same series (2.31 vs 4.53; no night reached significance), and its duration correlated only weakly with the classical estimate (ρ = 0.17, p = 0.17). This analysis is reported in the Supplementary Material.

For the stage metrics in Table 1, three derived quantities are reported. Cross-night CV ranged from 0.229 (N2 share) to 1.423 (intra-sleep wake); N2 was the most stable stage fraction and wake the least. Lag-1 autocorrelation was weak for every metric (|r| ≤ 0.22; only N2 reached +0.219). The cumulative mean over the first ten nights deviated from the 88-night mean by 4.5 % for total sleep time, 3.7 % for N1 and 7.1 % for N3, but by 14.2 % for N2, 13.8 % for intra-sleep wake and 46.0 % for the REM fraction; the REM estimate was still 25.3 % from its 88-night value after thirty nights.

## 3.3 Characteristic-wave detection

Characteristic waves were labelled per 3-s window on the same single channel by a trained wave detector (SSSM), yielding seven mutually exclusive classes. Only windows falling inside the sleep periods are counted, and the density denominator is the recorded time within that window, i.e. the inserted inter-segment intervals are excluded from both numerator and denominator, since no signal exists in them. This yields 754,380 windows (628.6 h).

Table 3. Single-channel characteristic waves within the sleep period (88 nights; 3-s windows; n = 754,380).

| Class        | Window-level rate (/min, mean ± SD) | Median (/min) | Cross-night CV |
| :----------- | :---------------------------------- | :------------ | :------------- |
| Spindle      | 0.366 ± 0.140                       | 0.378         | 0.381          |
| K-complex    | 0.027 ± 0.012                       | 0.028         | 0.450          |
| Slow wave    | 5.469 ± 1.921                       | 5.669         | 0.351          |
| Sawtooth     | 1.746 ± 0.736                       | 1.826         | 0.421          |
| Vertex sharp | 0.243 ± 0.072                       | 0.257         | 0.296          |
| Background   | 6.994 ± 2.530                       | 7.357         | 0.362          |
| Arousal      | 5.154 ± 3.771                       | 3.795         | 0.732          |

K-complex density (the sparsest class, CV 0.450) and arousal density (CV 0.732) exceeded vertex sharp waves (CV 0.296) and background (the most abundant class, CV 0.362) by factors of about 1.5–2.0.

## 3.4 Data-driven classification of single-channel epochs

Thirty-second epochs were clustered with k-means (k = 5) on the multi-domain single-channel feature set described in Methods, and each cluster was mapped to a stage through a fixed cluster→stage mapping. Agreement was evaluated within the sleep periods, on the 85 nights whose prediction indices could be verified against the staging sequence (66,770 epochs).

Within the sleep periods the agreement was 0.569 overall (Cohen's κ = 0.432).

Table 4. Agreement between data-driven cluster labels and reference staging, within the sleep period (85 nights; 66,770 epochs).

| Reference stage | Recall | Precision | Dominant confusion       |
| :-------------- | :----- | :-------- | :----------------------- |
| Wake            | 0.418  | 0.301     | → N1 (31 %), REM (23 %)  |
| N1              | 0.198  | 0.083     | → REM (39 %), N2 (15 %)  |
| N2              | 0.468  | 0.842     | → REM (17 %), N3 (13 %)  |
| N3              | 0.867  | 0.807     | → N1 (8 %)               |
| REM             | 0.523  | 0.370     | → Wake (19 %), N1 (15 %) |

Agreement was strongly stage-dependent (Table 4): N3 was recovered well (recall 0.867), whereas N1 was largely missed (0.198) and REM was partially recovered (0.523) but split between itself, Wake and N1. Wake precision was lower inside the sleep period (0.301) than over the whole recording (0.646).

Clusters are labelled C0–C4; the labels are arbitrary and carry no ordering. Their per-night composition was computed over the same sleep periods, restricted to epochs carrying a complete feature vector (69,179 epochs from 88 nights), and summarised in the same way as Table 1.

Table 4b. Per-night composition of the data-driven clusters within the sleep period (88 nights; 69,179 epochs).

| Cluster | Mean ± SD (% of sleep period) | Median | Range        | CV    | lag-1         |
| :------ | :---------------------------- | :----- | :----------- | :---- | :------------ |
| C0      | 29.7 ± 14.2 %                 | 31.9 % | 0.0 – 62.4 % | 0.480 | −0.049 (n.s.) |
| C1      | 14.7 ± 25.7 %                 | 3.8 %  | 0.0 – 99.5 % | 1.742 | −0.046 (n.s.) |
| C2      | 12.3 ± 16.8 %                 | 6.5 %  | 0.0 – 83.2 % | 1.367 | −0.028 (n.s.) |
| C3      | 19.4 ± 7.8 %                  | 20.7 % | 0.4 – 35.7 % | 0.405 | +0.217        |
| C4      | 23.9 ± 12.3 %                 | 27.2 % | 0.0 – 47.2 % | 0.514 | +0.098 (n.s.) |

Note. The three multi-segment nights are included here, because this summary requires only each epoch's cluster label rather than a per-night prediction index; hence 88 nights and 69,179 epochs, against 85 nights and 66,770 epochs in Table 4. Epochs without a complete feature vector are absent by construction.

The clusters were far from equally represented: C0 and C4 together accounted for more than half of the sleep period (29.7 % and 23.9 % on average). Cross-night dispersion was strongly unequal: the CV spanned 0.405 (C3) to 1.742 (C1); C1 had a median share of 3.8 % and reached 99.5 % on at least one night.

## 3.5 Whole-brain spectral power: night-to-night variability

Cross-night coefficients of variation for band power are summarised in Table 5a in two forms. Absolute power retains the estimated level: scalp power is expressed in V² (tabulated below in µV² for readability) and source power in dSPM². Relative power expresses each band as a fraction of the five-band total (0.5–30 Hz) at the same electrode or source region; it is dimensionless. Neither form is normalised across nights. Power and source measures are based on the lateral temporal–facial EMG-corrected data (Methods §2.12); scalp summaries use the 226 electrodes remaining after excluding the 30 EMG-heavy electrodes, and source estimates use a 226-electrode average reference excluding the same electrodes. Each CV is reported with the mean and standard deviation of the quantity it describes, evaluated for a typical electrode or region (median across locations of the per-location cross-night mean and SD).

Averaged over the montage, beta power was the least stable marker (median CV = 0.453; maximum 2.212) and alpha the most stable (0.214), with theta (0.215) close behind; the ordering was beta > delta (0.403) > sigma (0.260) > theta (0.215) ≈ alpha (0.214). The most volatile electrode reached about five times the median CV. Absolute levels differed widely: a typical electrode carried 82.7 ± 34.0 µV² of delta power against 0.562 ± 0.256 µV² of beta.

The relative form reorders this ranking. Expressed as a fraction of the five-band total, delta was by far the most stable band (median CV = 0.083 on a mean fraction of 0.782; maximum 0.134) and beta the least (0.980 on a mean fraction of 0.008; maximum 1.695), with theta (0.183), alpha (0.599) and sigma (0.689) intermediate. Two contrasts with absolute power stand out. First, the relative and absolute CVs of delta differ by a factor of 4.9 (0.083 vs 0.403): most of the cross-night variability of absolute delta power is a global amplitude effect that cancels when the spectrum is normalised. Second, the fast bands are two to three times more variable in relative than in absolute terms (beta 0.980 vs 0.453; sigma 0.689 vs 0.260). The spatial pattern also differed between forms. The absolute beta CV map peaked sharply at a single posterior electrode (E110, CV = 2.212), with the remaining electrode values 0.221–1.105 (median 0.453), whereas relative beta CV was elevated across the montage (range 0.490–1.695; median 0.980). Per-electrode CV topographies of both forms are displayed with a common logarithmic colour scale over the 226 retained electrodes, with the 30 excluded positions marked in grey (H1b, absolute; H1c, relative).

Frequency-band settings were identical across the electrode- and source-space analyses: delta 0.5–4, theta 4–8, alpha 8–12, sigma 12–16 and beta 16–30 Hz; relative power was the fraction of the five-band total (0.5–30 Hz) at both levels. PAC used delta 0.5–4 Hz and sigma 12–16 Hz.

Table 5a. Cross-night variability of power-based markers (87 nights).

| Marker           | Type             | Units                      | Mean ± SD (typical electrode / region) | Median CV | Max CV across locations |
| :--------------- | :--------------- | :------------------------- | :------------------------------------- | :-------- | :---------------------- |
| Power_delta      | scalp topography | µV²                        | 82.7 ± 34.0                            | 0.403     | 0.857                   |
| Power_theta      | scalp topography | µV²                        | 13.09 ± 2.83                           | 0.215     | 0.508                   |
| Power_alpha      | scalp topography | µV²                        | 3.99 ± 0.84                            | 0.214     | 0.540                   |
| Power_sigma      | scalp topography | µV²                        | 0.384 ± 0.103                          | 0.260     | 1.526                   |
| Power_beta       | scalp topography | µV²                        | 0.562 ± 0.256                          | 0.453     | 2.212                   |
| Power_rel_delta  | scalp topography | fraction of 0.5–30 Hz power | 0.782 ± 0.066                         | 0.083     | 0.134                   |
| Power_rel_theta  | scalp topography | fraction of 0.5–30 Hz power | 0.154 ± 0.031                         | 0.183     | 0.266                   |
| Power_rel_alpha  | scalp topography | fraction of 0.5–30 Hz power | 0.051 ± 0.029                         | 0.599     | 1.295                   |
| Power_rel_sigma  | scalp topography | fraction of 0.5–30 Hz power | 0.0049 ± 0.0034                       | 0.689     | 0.982                   |
| Power_rel_beta   | scalp topography | fraction of 0.5–30 Hz power | 0.0076 ± 0.0071                       | 0.980     | 1.695                   |
| Source_rel_delta | source ROI       | fraction of 0.5–30 Hz power | 0.807 ± 0.055                          | 0.066     | 0.135                   |
| Source_rel_theta | source ROI       | fraction of 0.5–30 Hz power | 0.112 ± 0.021                          | 0.174     | 0.236                   |
| Source_rel_alpha | source ROI       | fraction of 0.5–30 Hz power | 0.0410 ± 0.0173                        | 0.416     | 0.983                   |
| Source_rel_sigma | source ROI       | fraction of 0.5–30 Hz power | 0.0079 ± 0.0046                        | 0.486     | 0.948                   |
| Source_rel_beta  | source ROI       | fraction of 0.5–30 Hz power | 0.0142 ± 0.0121                        | 0.794     | 1.572                   |
| Source_abs_delta | source ROI       | dSPM²                 | 750.0 ± 357.2                          | 0.437     | 0.713                   |
| Source_abs_theta | source ROI       | dSPM²                 | 108.2 ± 23.8                           | 0.232     | 0.735                   |
| Source_abs_alpha | source ROI       | dSPM²                 | 33.2 ± 7.2                             | 0.242     | 0.535                   |
| Source_abs_sigma | source ROI       | dSPM²                 | 5.60 ± 1.58                            | 0.245     | 0.604                   |
| Source_abs_beta  | source ROI       | dSPM²                 | 10.6 ± 6.2                             | 0.498     | 1.308                   |

Note. dSPM, dynamic statistical parametric mapping; ROI, region of interest. Power and source measures are based on the lateral temporal–facial EMG-corrected data (Methods §2.12); scalp statistics use 226 electrodes after excluding the 30 EMG-heavy electrodes (pre-cleaning median relative beta > 0.016), and source estimates use a 226-electrode average reference excluding the same electrodes.

Table 5b. Cross-night variability of ratio and index markers (87 nights).

| Marker           | Type             | Units            | Mean ± SD           | Median CV | Max CV across locations | Interpretable     |
| :--------------- | :--------------- | :--------------- | :------------------ | :-------- | :---------------------- | :---------------- |
| Coupling_PAC     | scalp topography | modulation index | 0.001376 ± 0.000128 | 0.093     | 0.369                   | no — floor effect; stage-stratified values in Table 5c |
| APGradient_delta | global scalar    | ratio            | 1.397 ± 0.660       | 0.473     | —                       | yes               |
| APGradient_theta | global scalar    | ratio            | 0.642 ± 0.108       | 0.169     | —                       | yes               |
| APGradient_alpha | global scalar    | ratio            | 0.688 ± 0.083       | 0.120     | —                       | yes               |
| APGradient_sigma | global scalar    | ratio            | 0.379 ± 0.041       | 0.108     | —                       | yes               |
| APGradient_beta  | global scalar    | ratio            | 0.439 ± 0.086       | 0.195     | —                       | yes               |

Note. AP, antero-posterior; PAC, phase–amplitude coupling. Entries marked "no" are excluded from the cross-marker comparison. Median CV is taken across spatial locations, and the preceding column gives the maximum across those locations. PAC is based on the EMG-corrected data at the 226 retained electrodes; stage-stratified values are reported in Table 5c.

### State-conditioned topographies

The same analysis was repeated within each YASA stage and within each k-means cluster. For each state, per-night relative band-power maps were formed from all epochs assigned to that state, retaining state–night cells with at least ten 30-s epochs; cross-night similarity was computed as the Spearman correlation across the 226 retained electrodes and averaged over all night pairs. The two state definitions gave closely similar results. Averaged over the five states, mean within-state cross-night r was 0.896 (delta), 0.872 (theta), 0.811 (alpha), 0.769 (sigma) and 0.599 (beta) for the YASA stages, and 0.904, 0.891, 0.815, 0.785 and 0.617 for the k-means clusters (Figure 2). In both partitions the ordering was delta > theta > alpha > sigma > beta; the largest difference between partitions in any band was 0.019.

### Residual-EMG sensitivity of beta variability

State stratification showed the expected steep decline of direct 30–45 Hz EMG-band power with sleep depth (H7d): the median across nights of state-night median power at the 32 lateral temporal–facial leads was 2.02 µV² in Wake (IQR 1.69–2.37), 1.00 in N1 (0.75–1.24), 0.68 in N2 (0.59–0.92), 0.67 in N3 (0.58–0.86) and 0.73 in REM (0.67–0.99). Paired across common nights, Wake exceeded N3 and REM (both p = 1.2 × 10⁻¹⁵), N1 exceeded N3 (p = 2.3 × 10⁻¹⁴) and REM (p = 3.9 × 10⁻⁸), and N3 was lower than N2 (p = 1.2 × 10⁻⁴) and REM (p = 8.9 × 10⁻¹²). Despite this roughly threefold drop in bulk EMG-band power from Wake to N3/REM, beta instability did not decline (H7a): computed with the same relative-power definition as Table 5a but within each YASA stage, the median cross-night CV of relative beta across the 226 electrodes was 0.417 in Wake, 0.539 in N1, 0.482 in N2, 0.462 in N3 and 0.397 in REM, compared with 0.980 for whole-night relative beta; the corresponding absolute beta CVs were 0.394, 0.392, 0.348, 0.407 and 0.359 (whole-night 0.453). Beta remained the highest-CV band in N1–REM (in Wake, alpha slightly exceeded beta: 0.439 vs 0.417), and the largest electrode-level relative beta CV occurred in N3 (1.83, vs 0.80 in Wake). The spatial similarity of state-conditioned relative beta maps, computed on the 83 nights common to all five states, was highest in Wake (mean pairwise r = 0.663) and lowest in N3 (0.521; N1 0.593, N2 0.608, REM 0.612; their average, 0.599, reproduces the five-state value above). Beta variability therefore persisted, and its spatial pattern was least reproducible, in the stage where EMG-band power was lowest; conversely, whole-night relative beta CV was roughly twice the within-state values, indicating that much of its whole-night dispersion reflects changing state composition rather than night-to-night instability within a state.

The direct EMG-band power showed only modest night-level association with beta amplitude (H8). Across the 87 nights, nightly median 30–45 Hz power at the 32 lateral leads had median 0.73 µV² (IQR 0.65–1.08; one outlier night 111 µV²) and correlated positively with nightly median relative beta (Spearman ρ = +0.314, p = 3.0 × 10⁻³), epoch-mean relative beta (ρ = +0.325, p = 2.1 × 10⁻³) and median absolute beta (ρ = +0.520, p = 2.4 × 10⁻⁷). The 30–40 and 40–45 Hz sub-bands gave nearly identical correlations (relative beta: ρ = +0.308 and +0.318; absolute beta: ρ = +0.515 and +0.516), as did raw 16–30 Hz beta power at the same leads (ρ = +0.313 and +0.508). Across individual electrodes, the across-night correlation between relative beta and direct EMG-band power was positive at all 226 electrodes but modest (median ρ = +0.290, IQR 0.261–0.343; epoch-mean maps median +0.300, IQR 0.257–0.337). In contrast, beta spatial dispersion across electrodes was unrelated to EMG-band power (ρ = +0.100, p = 0.36), and the electrode-wise relative deviation from the 87-night median map showed only a weak trend (ρ = +0.202, p = 0.060; epoch-mean maps ρ = +0.228, p = 0.034).

Within states, the direct EMG–beta association was weak and did not explain the beta instability pattern (H8e). Night-level correlations between 30–45 Hz EMG power and median relative beta were ρ = +0.177 (p = 0.10) in Wake, +0.276 (p = 0.011) in N1, +0.170 (p = 0.12) in N2, +0.268 (p = 0.013) in N3 and −0.061 (p = 0.58) in REM; electrode-median correlations were +0.10, +0.26, +0.13, +0.18 and −0.02, with positive correlations at 91–100% of electrodes in Wake–N3 but only 40% in REM. Direct EMG-band power therefore accounts for only a small fraction of cross-night beta-level variation (ρ ≈ 0.2–0.5) and little of its spatial spread, while beta CV remains highest in N1/N3 and its spatial pattern least stable in N3 despite EMG-band power being lowest there; factors other than bulk muscle activity must contribute to the cross-night beta instability, although a smaller state-dependent myogenic contribution cannot be excluded.

## 3.6 Phase–amplitude coupling between slow and spindle bands

PAC was computed on the EMG-corrected, average-referenced data at the 226 retained electrodes (87 nights; §2.13). Whole-night, epoch-median MI was 0.001376 ± 0.000128 at a typical electrode (median across electrodes of the per-electrode cross-night mean and SD; median 0.001358, interquartile range [0.001242, 0.001472], maximum 0.005989, montage range 4.41× the median), with a median cross-night CV of 0.093 (maximum 0.369). The corresponding time-shift surrogate MI was 0.001357; the paired excess (observed − surrogate) was 1.0 × 10⁻⁵ at the median electrode-night (mean 1.4 × 10⁻⁵; positive in 64% of nights; Wilcoxon p = 2.7 × 10⁻⁵). Across electrodes, the channel-mean MI and its cross-night CV were positively correlated (Spearman ρ = 0.439, p = 4.3 × 10⁻¹²).

Stage stratification showed a stage-dependent MI (Table 5c). MI was highest in N3 (0.001532 ± 0.000163) and lowest in REM (0.001193 ± 0.000165); NREM lay between (0.001362 ± 0.000126). The surrogate showed a similar stage ordering and magnitude (N3 0.001505; REM 0.001192), so most of the raw stage difference was reproduced by shifted data with the same marginal phase and amplitude distributions. After subtraction of the surrogate, a positive excess remained in N3 (median 1.71 × 10⁻⁵ at the median electrode-night, 1.1% of the N3 MI; positive in 72% of nights; p = 2.8 × 10⁻⁷) and, more weakly, in N2 (6.3 × 10⁻⁶; p = 4.7 × 10⁻³) and NREM (5.1 × 10⁻⁶; p = 4.3 × 10⁻³); Wake and N1 showed no significant excess, and REM fell below its surrogate (−1.27 × 10⁻⁵; p = 1.1 × 10⁻⁵). Paired across nights, the N3 excess exceeded that of Wake, N1, N2 and REM (all p ≤ 3.0 × 10⁻⁴). A synthetic positive control processed through the same chain yielded MI = 0.078.

Table 5c. Stage-stratified slow–spindle coupling (modulation index; 87 nights, 226 electrodes).

| Stage | Nights | Epochs per night (median) | Observed MI (typical electrode) | Surrogate MI | Excess MI (median) | Nights with excess > 0 | Paired Wilcoxon p | Median CV |
| :---- | :----- | :------------------------ | :----------------------------- | :----------- | :----------------- | :--------------------- | :----------------- | :-------- |
| Wake | 87 | 127 | 0.001320 ± 0.000204 | 0.001306 | −5.1 × 10⁻⁶ | 39% | 0.063 | 0.158 |
| N1 | 85 | 48 | 0.001258 ± 0.000227 | 0.001246 | −4.6 × 10⁻⁶ | 46% | 0.178 | 0.180 |
| N2 | 86 | 364 | 0.001263 ± 0.000120 | 0.001257 | 6.3 × 10⁻⁶ | 64% | 4.7 × 10⁻³ | 0.094 |
| N3 | 85 | 245 | 0.001532 ± 0.000163 | 0.001505 | 1.71 × 10⁻⁵ | 72% | 2.8 × 10⁻⁷ | 0.105 |
| REM | 85 | 102 | 0.001193 ± 0.000165 | 0.001192 | −1.27 × 10⁻⁵ | 26% | 1.1 × 10⁻⁵ | 0.139 |
| NREM | 87 | 672 | 0.001362 ± 0.000126 | 0.001351 | 5.1 × 10⁻⁶ | 63% | 4.3 × 10⁻³ | 0.092 |
| Whole-night | 87 | — | 0.001376 ± 0.000128 | 0.001357 | 1.0 × 10⁻⁵ | 64% | 2.7 × 10⁻⁵ | 0.093 |

Note. MI, modulation index; NREM = N1–N3. Observed and surrogate MI are the median across electrodes of the per-electrode cross-night mean ± SD. Excess MI is the median across nights of the per-night median across electrodes of paired (observed − surrogate) MI. A stage–night cell required at least ten 30-second epochs. P values are from two-sided Wilcoxon signed-rank tests on the per-night paired excess. The positive control (1 Hz slow oscillation plus 14 Hz oscillation amplitude-modulated at 1 Hz, depth 0.9) gave MI = 0.078.

## 3.7 Hemispheric asymmetry and antero-posterior gradient

Both quantities are ratios — the laterality index (LI, (L − R)/(L + R)) and the antero-posterior (AP) gradient (mean anterior / mean posterior) — formed from the absolute band power described above, electrode by electrode and night by night. Because numerator and denominator are the same band measured at the two sites, a common scaling of power cancels in the ratio.

The antero-posterior gradient was band-specific (Table 6): delta power was strongly anterior-dominant (anterior/posterior ratio = 1.397 ± 0.660), whereas alpha (0.688 ± 0.083) and sigma (0.379 ± 0.041) were posterior-dominant. Delta was the least stable of the set (CV = 0.473) and sigma the most stable (0.108).

Table 6. Antero-posterior gradient and hemispheric asymmetry (87 nights).

| Band  | AP gradient (mean ± SD) | AP CV | LI: median abs. mean | LI: median cross-night SD | LI: max abs. mean |
| :---- | :---------------------- | :---- | :------------------- | :------------------------ | :---------------- |
| delta | 1.397 ± 0.660           | 0.473 | 0.0176               | 0.0656                    | 0.0679            |
| theta | 0.642 ± 0.108           | 0.169 | 0.0108               | 0.0343                    | 0.0529            |
| alpha | 0.688 ± 0.083           | 0.120 | 0.0086               | 0.0333                    | 0.0814            |
| sigma | 0.379 ± 0.041           | 0.108 | 0.0153               | 0.0380                    | 0.1090            |
| beta  | 0.439 ± 0.086           | 0.195 | 0.0175               | 0.0607                    | 0.1873            |

Note. The three LI columns give, respectively, the median over electrodes of each electrode's cross-night mean absolute LI, the median over electrodes of each electrode's cross-night SD of LI, and the largest electrode-level mean absolute LI. Because LI is signed and its mean may cross zero, its dispersion is reported as a standard deviation rather than a coefficient of variation.

Hemispheric asymmetry was small in every band: median absolute laterality index 0.0086–0.0176 (below 0.02), median cross-night SD 0.033–0.066, and largest electrode-level mean absolute LI 0.187 (beta).

## 3.8 Source-space power and the stability of spatial patterns

Source-space power is reported in absolute and relative form. Relative source power is each band's fraction of the five-band total (0.5–30 Hz) in the same region; absolute source power retains the estimated regional level in dSPM². Mean levels and their dispersion for both forms are given in Table 5a.

Source reconstruction yielded a dissociation (Table 7). The relative spectral profile was highly reproducible for slow activity (delta mean 0.807 ± 0.055 of regional power, median CV = 0.066; theta 0.112 ± 0.021, CV = 0.174) but progressively unstable toward faster rhythms (alpha 0.0410 ± 0.0173, CV = 0.416; sigma 0.0079 ± 0.0046, CV = 0.486; beta 0.0142 ± 0.0121, CV = 0.794). The absolute power per region followed a different ordering, beta becoming least stable (10.6 ± 6.2 dSPM², CV 0.498), followed by delta (750.0 ± 357.2, CV 0.437), while theta, alpha and sigma were comparatively stable (108.2 ± 23.8, CV 0.232; 33.2 ± 7.2, CV 0.242; 5.60 ± 1.58, CV 0.245). Source estimates use the lateral temporal–facial EMG-corrected data with a 226-electrode average reference excluding the 30 EMG-heavy electrodes (Methods §2.12).

Table 7. Source-space variability and spatial-pattern stability (87 nights, 68 Desikan–Killiany (DK) regions).

| Measure               | Mean pairwise r | SD    | Min   | Max   |
| :-------------------- | :-------------- | :---- | :---- | :---- |
| Stability_rel_profile | 0.994           | 0.015 | 0.913 | 1.000 |
| Stability_abs_raw     | 0.948           | 0.080 | 0.460 | 0.996 |

The per-region relative spectral profile correlated at r = 0.994 (min 0.913) and the unnormalised absolute source-power map at r = 0.948 (min 0.460) across all 3,741 night pairs.

## 3.9 Cross-marker comparison and temporal drift

Among the power-based markers (Table 5a), the lowest median CV belonged to source-relative delta (0.066, on a mean of 0.807), with the electrode-level relative delta close behind (0.083, on a mean fraction of 0.782), and the highest to electrode-level relative beta (0.980, on a mean fraction of 0.008), followed by source-relative beta (0.794, on a mean of 0.014); among the ratio and index markers (Table 5b), the sigma antero-posterior gradient was the most stable (0.108, on a mean ratio of 0.379). PAC (0.093) was excluded from the comparison as a floor effect (Table 5b; stage-stratified values in §3.6 and Table 5c).

Two markers also drifted monotonically across the recording period (night index vs marker, Spearman): delta power declined (ρ = −0.398, p = 1.3 × 10⁻⁴) and beta power increased (ρ = +0.392, p = 1.7 × 10⁻⁴). PAC showed no such trend (ρ = +0.15, p = 0.16). A linear trend accounted for at most 15% of each marker's cross-night variance.

## 3.10 Stability of an estimate as a function of the number of nights

The six sleep-architecture metrics of the staging analysis and the six characteristic-wave counts — twelve metrics in total — were characterised as a function of the number of nights, using the 88 nights of the single-channel set and, throughout, the sleep-period scope defined above.

A coefficient of variation computed over k consecutive nights, averaged over all 88 − k + 1 windows, did not stabilise for any of the twelve metrics: from k = 2 to k = 88 it rose from 0.267 to 0.308 for total sleep time, from 0.308 to 0.474 for N1%, from 0.153 to 0.208 for N2%, from 0.286 to 0.332 for N3%, from 0.384 to 0.477 for REM% and from 0.660 to 1.373 for Wake%, and likewise for all six characteristic-wave counts (0.361 → 0.390 for vertex sharp waves, 0.366 → 0.395 for slow waves, 0.385 → 0.608 for arousal, 0.406 → 0.449 for spindles, 0.454 → 0.476 for K-complexes and 0.470 → 0.509 for sawtooth waves) (Figure 1).
