# 3. Results

Two sets of analyses are reported. The first is a single-channel analysis — automatic sleep staging from one EEG derivation plus one EOG channel (E21 and E248 respectively), the stage-transition structure, single-channel characteristic-wave detection, and a data-driven classification of individual epochs from multi-domain features of that same channel. The second asks whether adding spatial information — 256-channel spectral topography, state-conditioned topographies, coupling, asymmetry, and source-space estimates — changes the picture, and is therefore reported as a complement to, rather than a substitute for, the single-channel results. A final analysis returns to the single-channel metrics to ask how many nights are required for a stable estimate.

All single-channel statistics, including the convergence analysis at the end, are computed over the sleep period only, on 88 nights assembled from 92 files; the rule that defines the sleep period, the merging of segmentally recorded nights, and the resulting sample sizes and trimmed durations are set out below.

## 3.1 Database, quality control and exclusions

Of the 101 recordings in the public archive, 94 retained a complete raw signal file. Two of these (Nathalie-43 and Nathalie-45) were unreadable and excluded, leaving 92 analysable records. Three of those records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to 88 independent nights. Segmentally recorded nights were assembled into single nights before analysis, so every statistic below is computed per night rather than per file; the recording period spanned 2 September to 11 December 2017.

The two analyses draw on the archive differently. The whole-brain analysis (sensor- and source-space) retains wake and rests on 87 nights: every night is used except Nathalie-3, whose interpolated channels generated the artefact described under epoch-level exclusions below. The single-channel analysis instead merges the segmental re-recordings into single nights and restricts every statistic to the sleep period defined below; its N is therefore 88 nights, and none of its numbers may be read as describing the whole recording of those nights. The two sets overlap substantially but are not interchangeable, and the night counts quoted in one part of this section do not apply to the other.

The sleep period. For the single-channel analysis, the sleep period of each night is defined by an explicit rule: scanning from the start of the recording, the first epoch of the first run of ten consecutive non-wake epochs (10 × 30 s = 5 min) marks sleep onset, and everything before that point is discarded; the record is then trimmed at the other end to the last non-wake epoch, so the final awakening is excluded as well. Intra-sleep wakefulness is retained, and no quantity describing the pre-sleep period (sleep-onset latency, or sleep efficiency expressed against the recording) is reported. Two consequences are stated explicitly. First, if a night contains no qualifying run, the whole night is retained: the absence of a sustained sleep sequence is itself the physiological finding — an insomnia-like night — rather than a reason to discard data; this applies to three nights (Nathalie-27, -67 and -95). Second, the three nights acquired in more than one segment (Nathalie-27, -34, -95) were assembled into single nights — segment membership by file name, segment order by the recording timestamp stored in each file — and the intervals between segments are filled with wake, since no signal exists there; night 95 is affected substantially (an 8.1-h interval). Applied to the 92 files, the procedure leaves 88 nights (85 single-file nights plus three multi-segment nights), trimmed by a median of 40.5 min at the start (range 0–236 min; 0 for the three nights retained in full) and 0.5 min at the end (range 0–263 min), and therefore retains 76,744 of 87,347 epochs (12.1% discarded); the retained total includes 1,306 epochs of inserted inter-segment intervals. The resulting sleep period lasted 7.27 ± 1.89 h per night (range 1.21–11.95 h) and contained 6.49 ± 1.99 h of scored sleep. Every single-channel statistic below is computed on that basis.

Channel quality. The conservative bad-channel detector described in Methods flagged channels on 1 of the 92 records: on Nathalie-3, three channels (E132, E186, E196) were near-flat (within-window variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation 0.00–0.14) and were interpolated. No other record required interpolation, and inter-channel correlations with local neighbours were 0.97–0.99 throughout. Removing the variance gate from the low-correlation criterion would have flagged 15 channels across 11 records, 14 of them vertex-adjacent electrodes (E45, E132, E81, E186, E9) attenuated by the Cz reference rather than defective; the gate thus eliminated ~93% of false positives while retaining all three genuinely dead channels. Nathalie-3 is included in the single-channel analysis, which uses E21 and E248 (neither interpolated), and excluded from the whole-brain analyses.

Recording artefacts. A second, independent artefact was identified in the raw signals: whole-montage dropouts, in which all 256 channels fall to exactly zero simultaneously. On Nathalie-38, every channel was exactly zero for 51.8% of a 26-min window (1.84–2.27 h), and zero fractions of 32–45% were found in the remaining half-hour windows scanned (1.50–2.00 h, 5.00–5.50 h, 5.50–6.00 h). Such segments contain no signal and yield undefined or near-zero values for every per-epoch feature, and they are a general caution for this dataset. A systematic screen across all records remains to be completed. The single-channel analysis is partly protected against this class of defect by construction: a dropout occurring before a qualifying onset run is discarded along with the rest of the pre-sleep period, and the inserted inter-segment intervals contain no signal that could be mistaken for activity.

Epoch-level exclusions. One record, Nathalie-3, was excluded from all epoch-level and whole-brain analyses before this step. Its three interpolated channels (E132, E186, E196) produced band power up to 270 times the montage median on that night, an artefact large enough to dominate any cross-night dispersion statistic. The remaining 87 nights contributed 85,159 epochs. Epochs whose feature vector was entirely zero were then removed (505, 0.6%), together with epochs whose across-band power fell below one-millionth of that night's median (a further 253), leaving 84,401 epochs from those 87 nights. These criteria target missing signal rather than physiological quiescence, and they deliberately retain motion artefacts, which reflect genuine brain activity; no stage-based selection was applied, so those epoch-level analyses remain wake-inclusive. Several epoch sets are reported and are not interchangeable: 78,766 sleep-period epochs from 88 nights form the fitting set for the single-channel clustering; 84,401 whole-record epochs from 87 nights underlie the epoch-level whole-brain analyses; and 66,770 sleep-period epochs from 85 nights are the subset on which the cluster-to-stage agreement was evaluated.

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

Wake within the sleep period was small but highly skewed: its mean share was 12.0 % against a median of 4.4 %, and its range spanned two orders of magnitude; the mean was dominated by the three nights retained in full for want of a qualifying onset run. The median is therefore the appropriate summary of intra-sleep wake (coefficient of variation, CV = 1.423). The sleep period itself varied more than threefold between nights (1.21–11.95 h), most of that range coming from the single inserted interval in night 95. Apart from N2, the night-to-night variability of every stage fraction was large (CV 0.35–1.42), and lag-1 autocorrelation was weak throughout (|r| ≤ 0.22; only N2 reached +0.219).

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

Bout-duration statistics are not reported: because the inserted inter-segment intervals are counted as wake, a single such interval (up to 8.1 h in night 95) would enter as one uninterrupted wake bout and dominate any bout-length summary.

**Sleep cycles.** Applying the Feinberg–Floyd definition to the 84 nights that contained at least one qualifying cycle yielded 334 cycles (3.98 per night); 269 were terminated by a REM period and 65 were truncated at the last NREM epoch. Mean cycle duration was 95.4 ± 47.7 min (median 85.0 min). Duration peaked at the second cycle (114.2 ± 46.7 min) and shortened thereafter (100.7, 75.9, 59.2 and 55.9 min for cycles 3 to 6), and the first cycle was shorter than the second (103.1 vs 114.2 min; medians 78.3 vs 105.2). Night-to-night variability was of the same order as that of the macrostructural metrics: the cross-night CV was 0.319 for the number of cycles, 0.364 for mean cycle duration and 0.587 for the duration of the first cycle, and the within-night CV of cycle duration (nights with at least three cycles, n = 75) was 0.384. Neither the number of cycles nor their mean duration drifted across the recording period (ρ = +0.11, p = 0.33; ρ = −0.13, p = 0.24; Fig. 12).

A fractal-cycle estimate derived from the aperiodic exponent [23] returned 2.31 cycles per night (median duration 91.2 min), with 70% of its peaks falling within 5 min of a REM period. Its cycle count did not exceed that of phase-randomised surrogates of the same series (2.31 vs 4.53; no night reached significance), and its duration correlated only weakly with the classical estimate (ρ = 0.17, p = 0.17). This analysis is therefore reported in the Supplementary Material and is not used as evidence in the main text.

For the stage metrics in Table 1, three derived quantities summarise how estimable these single-channel measures are in a single individual. Cross-night CV ranged from 0.229 (N2 share) to 1.423 (intra-sleep wake); N2 was the most stable stage fraction and wake the least. Lag-1 autocorrelation was weak for every metric (|r| ≤ 0.22; only N2 reached +0.219). The cumulative mean over the first ten nights deviated from the 88-night mean by 4.5 % for total sleep time, 3.7 % for N1 and 7.1 % for N3, but by 14.2 % for N2, 13.8 % for intra-sleep wake and 46.0 % for the REM fraction; the REM estimate was still 25.3 % from its 88-night value after thirty nights.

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

Variability was not a simple function of abundance: K-complex density (the sparsest class, CV 0.450) and arousal density (CV 0.732) exceed vertex sharp waves (0.296) and background (the most abundant class, 0.362) by factors of about 1.5–2.0. The CVs of event counts are also bounded below by sampling floor effects: a class detected 0.027 times/min (K-complexes) cannot be estimated as precisely as one detected 7.0 times/min (background), so the CV ranking is partly a ranking of abundance rather than of physiological stability.

## 3.4 Data-driven classification of single-channel epochs

Thirty-second epochs were clustered with k-means (k = 5) on the multi-domain single-channel feature set described in Methods, and each cluster was mapped to a stage through a fixed cluster→stage mapping. Agreement was evaluated within the sleep periods, on the 85 nights whose prediction indices could be verified against the staging sequence (66,770 epochs); the three multi-segment nights were excluded because the epoch indexing of a merged night could not be established with certainty.

Within the sleep periods the agreement was 0.569 overall (Cohen's κ = 0.432) — a substantial but partial correspondence. The spectral members of the feature set are band power expressed as a fraction of each window's total power, so the partition is driven by the distribution of power across frequencies rather than by its absolute level.

Table 4. Agreement between data-driven cluster labels and reference staging, within the sleep period (85 nights; 66,770 epochs).

| Reference stage | Recall | Precision | Dominant confusion       |
| :-------------- | :----- | :-------- | :----------------------- |
| Wake            | 0.418  | 0.301     | → N1 (31 %), REM (23 %)  |
| N1              | 0.198  | 0.083     | → REM (39 %), N2 (15 %)  |
| N2              | 0.468  | 0.842     | → REM (17 %), N3 (13 %)  |
| N3              | 0.867  | 0.807     | → N1 (8 %)               |
| REM             | 0.523  | 0.370     | → Wake (19 %), N1 (15 %) |

Agreement was strongly stage-dependent (Table 4): N3 was recovered well (recall 0.867), whereas N1 was largely missed (0.198) and REM was partially recovered (0.523) but split between itself, Wake and N1. Wake precision was lower inside the sleep period (0.301) than over the whole recording (0.646). The overall agreement is pooled over the 66,770 epochs of this 85-night subset and is therefore not reconstructable from the 88-night stage shares of Table 1.

The five clusters are labelled C0–C4 as arbitrary identifiers; the same label denotes the same cluster throughout, and no ordering is implied. Their per-night composition was computed over the same sleep periods, restricted to epochs carrying a complete feature vector (69,179 epochs from 88 nights), and summarised in the same way as Table 1.

Table 4b. Per-night composition of the data-driven clusters within the sleep period (88 nights; 69,179 epochs).

| Cluster | Mean ± SD (% of sleep period) | Median | Range        | CV    | lag-1         |
| :------ | :---------------------------- | :----- | :----------- | :---- | :------------ |
| C0      | 29.7 ± 14.2 %                 | 31.9 % | 0.0 – 62.4 % | 0.480 | −0.049 (n.s.) |
| C1      | 14.7 ± 25.7 %                 | 3.8 %  | 0.0 – 99.5 % | 1.742 | −0.046 (n.s.) |
| C2      | 12.3 ± 16.8 %                 | 6.5 %  | 0.0 – 83.2 % | 1.367 | −0.028 (n.s.) |
| C3      | 19.4 ± 7.8 %                  | 20.7 % | 0.4 – 35.7 % | 0.405 | +0.217        |
| C4      | 23.9 ± 12.3 %                 | 27.2 % | 0.0 – 47.2 % | 0.514 | +0.098 (n.s.) |

Note. The three multi-segment nights are included here, because this summary requires only each epoch's cluster label rather than a per-night prediction index; hence 88 nights and 69,179 epochs, against 85 nights and 66,770 epochs in Table 4. Epochs without a complete feature vector are absent by construction.

The clusters were far from equally represented: C0 and C4 together accounted for more than half of the sleep period (29.7 % and 23.9 % on average). Cross-night dispersion was strongly unequal: the CV spanned 0.405 (C3) to 1.742 (C1). C1 was the least stable quantity in the table — its median share was only 3.8 % yet it reached 99.5 % on at least one night, so its CV was dominated by a few nights on which this cluster absorbed almost the whole sleep period.

Although the feature set was selected using stage contrasts, the clusters were fitted without stage labels; their per-night composition therefore provides a complementary description of cross-night variability, of the same order as that of the staged fractions in Table 1 (CV 0.405–1.742 against 0.229–1.423).

Two qualifications apply. (i) 0.569 is an in-sample agreement, not a validated classification accuracy: both feature selection and the cluster→stage mapping used the same reference labels, and a held-out evaluation remains to be done. (ii) The reference labels are automatic and were not verified against human scoring, so the comparison constrains the internal consistency of two automatic methods, not their joint validity.

## 3.5 Whole-brain spectral power: night-to-night variability

Cross-night coefficients of variation for band power are summarised in Table 5a in two forms. Absolute power retains the estimated level: scalp power is expressed in V² (tabulated below in µV² for readability) and source power in dSPM². Relative power expresses each band as a fraction of the five-band total at the same location — 0.5–30 Hz at the electrode level, 0.5–40 Hz in a source region — so it describes spectral shape and discards overall amplitude; it is dimensionless. Neither form is normalised across nights. Power and source measures are based on the ear-region EMG-corrected data (Methods §2.11); scalp summaries use the 226 electrodes remaining after excluding the 30 EMG-heavy electrodes, and source estimates use a 226-electrode average reference excluding the same electrodes. Each CV is reported with the mean and standard deviation of the quantity it describes, evaluated for a typical electrode or region (median across locations of the per-location cross-night mean and SD).

Averaged over the montage, beta power was the least stable marker (median CV = 0.453; maximum 2.212) and theta the most stable (0.208), with alpha (0.214) close behind; the ordering was beta > delta (0.399) > sigma (0.260) > alpha (0.214) ≈ theta (0.208). The most volatile electrode reached about five times the median CV. Absolute levels differed widely: a typical electrode carried 86.2 ± 34.5 µV² of delta power against 0.562 ± 0.256 µV² of beta.

The relative form reorders this ranking. Expressed as a fraction of the five-band total, delta was by far the most stable band (median CV = 0.078 on a mean fraction of 0.808; maximum 0.128) and beta the least (0.979 on a mean fraction of 0.008; maximum 1.698), with theta (0.196), alpha (0.598) and sigma (0.690) intermediate. Two contrasts with absolute power stand out. First, the relative and absolute CVs of delta differ by a factor of 5.1 (0.078 vs 0.399): most of the cross-night variability of absolute delta power is a global amplitude effect that cancels when the spectrum is normalised. Second, the fast bands are two to three times more variable in relative than in absolute terms (beta 0.979 vs 0.453; sigma 0.690 vs 0.260). The spatial pattern also changed character: absolute beta was unstable chiefly at a focal left-temporal hotspot, whereas relative beta was diffusely unstable across the entire montage. Per-electrode CV topographies of both forms are displayed with a common logarithmic colour scale over the 226 retained electrodes, with the 30 excluded positions marked in grey (H1b, absolute; H1c, relative). Because the five fractions of a channel sum to one, the five relative CVs are not independent; they describe the lability of the spectral composition, which is dominated by a stable slow-activity share and labile fast-activity shares.

Table 5a. Cross-night variability of power-based markers (87 nights).

| Marker           | Type             | Units                      | Mean ± SD (typical electrode / region) | Median CV | Max CV across locations |
| :--------------- | :--------------- | :------------------------- | :------------------------------------- | :-------- | :---------------------- |
| Power_delta      | scalp topography | µV²                        | 86.2 ± 34.5                            | 0.399     | 0.850                   |
| Power_theta      | scalp topography | µV²                        | 10.66 ± 2.23                           | 0.208     | 0.482                   |
| Power_alpha      | scalp topography | µV²                        | 3.99 ± 0.84                            | 0.214     | 0.540                   |
| Power_sigma      | scalp topography | µV²                        | 0.384 ± 0.103                          | 0.260     | 1.526                   |
| Power_beta       | scalp topography | µV²                        | 0.562 ± 0.256                          | 0.453     | 2.212                   |
| Power_rel_delta  | scalp topography | fraction of 0.5–30 Hz power | 0.808 ± 0.064                         | 0.078     | 0.128                   |
| Power_rel_theta  | scalp topography | fraction of 0.5–30 Hz power | 0.128 ± 0.027                         | 0.196     | 0.287                   |
| Power_rel_alpha  | scalp topography | fraction of 0.5–30 Hz power | 0.051 ± 0.030                         | 0.598     | 1.296                   |
| Power_rel_sigma  | scalp topography | fraction of 0.5–30 Hz power | 0.0049 ± 0.0034                       | 0.690     | 0.982                   |
| Power_rel_beta   | scalp topography | fraction of 0.5–30 Hz power | 0.0076 ± 0.0071                       | 0.979     | 1.698                   |
| Source_rel_delta | source ROI       | fraction of regional power | 0.799 ± 0.058                          | 0.071     | 0.137                   |
| Source_rel_theta | source ROI       | fraction of regional power | 0.111 ± 0.020                          | 0.174     | 0.233                   |
| Source_rel_alpha | source ROI       | fraction of regional power | 0.0405 ± 0.0166                        | 0.401     | 0.977                   |
| Source_rel_sigma | source ROI       | fraction of regional power | 0.0078 ± 0.0045                        | 0.469     | 0.923                   |
| Source_rel_beta  | source ROI       | fraction of regional power | 0.0141 ± 0.0118                        | 0.767     | 1.555                   |
| Source_abs_delta | source ROI       | dSPM²                 | 750.0 ± 357.2                          | 0.437     | 0.713                   |
| Source_abs_theta | source ROI       | dSPM²                 | 108.2 ± 23.8                           | 0.232     | 0.735                   |
| Source_abs_alpha | source ROI       | dSPM²                 | 33.2 ± 7.2                             | 0.242     | 0.535                   |
| Source_abs_sigma | source ROI       | dSPM²                 | 5.60 ± 1.58                            | 0.245     | 0.604                   |
| Source_abs_beta  | source ROI       | dSPM²                 | 10.6 ± 6.2                             | 0.498     | 1.308                   |

Note. dSPM, dynamic statistical parametric mapping; ROI, region of interest. Power and source measures are based on the ear-region EMG-corrected data (Methods §2.11); scalp statistics use 226 electrodes after excluding the 30 EMG-heavy electrodes (pre-cleaning median relative beta > 0.016), and source estimates use a 226-electrode average reference excluding the same electrodes. The five relative fractions sum to one at every location-night, so the relative measures are coupled and describe spectral composition rather than five independent markers.

Table 5b. Cross-night variability of ratio and index markers (87 nights).

| Marker           | Type             | Units            | Mean ± SD           | Median CV | Max CV across locations | Interpretable     |
| :--------------- | :--------------- | :--------------- | :------------------ | :-------- | :---------------------- | :---------------- |
| Coupling_PAC     | scalp topography | modulation index | 0.001335 ± 0.000121 | 0.089     | 0.215                   | no — floor effect |
| APGradient_delta | global scalar    | ratio            | 1.397 ± 0.660       | 0.473     | —                       | yes               |
| APGradient_theta | global scalar    | ratio            | 0.642 ± 0.108       | 0.169     | —                       | yes               |
| APGradient_alpha | global scalar    | ratio            | 0.688 ± 0.083       | 0.120     | —                       | yes               |
| APGradient_sigma | global scalar    | ratio            | 0.379 ± 0.041       | 0.108     | —                       | yes               |
| APGradient_beta  | global scalar    | ratio            | 0.439 ± 0.086       | 0.195     | —                       | yes               |

Note. AP, antero-posterior; PAC, phase–amplitude coupling. The coefficient of variation is scale-free but not comparable across quantity types; the two tables are therefore not ranked against each other. Entries marked "no" are reported for completeness and excluded from the cross-marker comparison. Median CV is taken across spatial locations, and the preceding column gives the maximum across those locations.

### State-conditioned topographies

To ask whether the cross-night heterogeneity of the whole-brain spectrum depends on how sleep states are defined, the same analysis was repeated within each YASA stage and within each k-means cluster. For each state, per-night relative band-power maps were formed from all epochs assigned to that state, retaining state–night cells with at least ten 30-s epochs; cross-night similarity was computed as the Spearman correlation across the 256 electrodes and averaged over all night pairs. The two state definitions gave closely similar results. Averaged over the five states, mean within-state cross-night r was 0.887 (delta), 0.862 (theta), 0.829 (alpha), 0.861 (sigma) and 0.710 (beta) for the YASA stages, and 0.896, 0.884, 0.829, 0.871 and 0.722 for the k-means clusters (Figure 2). In both partitions beta was the least similar band and delta, theta and sigma the most similar; the largest difference between partitions in any band was 0.022.

Within-state similarity was therefore high in both partitions (0.71–0.90), and the band-wise ordering was preserved. Conditioning on a single state did not remove the cross-night correlation, and the close correspondence of the YASA and k-means results indicates that the heterogeneity of the whole-brain spectrum is not solely a consequence of changing state composition or of one particular state definition.

## 3.6 Phase–amplitude coupling between slow and spindle bands

The Tort modulation index (MI) is dimensionless. It was uniform and low: mean MI = 0.001335 ± 0.000121 for a typical electrode (median 0.001327, interquartile range [0.001244, 0.001421], maximum 0.004026; CV = 0.089), with the full montage range amounting to 3.03× the median.

To calibrate this, a synthetic 14 Hz oscillation with strong amplitude modulation (depth 0.9) by a 1 Hz phase, processed through the identical chain, yielded MI = 0.0025, roughly twice the observed level. A negative control (statistically independent phase and amplitude) was not implemented.

Whole-night, stage-agnostic coupling was spatially near-uniform. Across channels, MI CV correlated positively with MI (ρ = +0.613), so the channels with low CV were those where the index sat near the floor.

## 3.7 Hemispheric asymmetry and antero-posterior gradient

Both quantities are ratios — the laterality index (LI, (L − R)/(L + R)) and the antero-posterior (AP) gradient (mean anterior / mean posterior) — formed from the absolute band power described above, electrode by electrode and night by night. Because numerator and denominator are the same band measured at the two sites, a common scaling of power cancels in the ratio.

The antero-posterior gradient was band-specific (Table 6): delta power was strongly anterior-dominant (anterior/posterior ratio = 1.397 ± 0.660), whereas alpha (0.688 ± 0.083) and sigma (0.379 ± 0.041) were posterior-dominant. Because the ratio uses the extreme anterior and posterior quartiles, the sigma value quantifies the gradient across the montage rather than the location of the centro-parietal spindle maximum. Delta was the least stable of the set (CV = 0.473) and sigma the most stable (0.108).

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

Source-space power is reported in absolute and relative form. Relative source power normalises each region's five band values so that they sum to approximately 1 (the five band fractions in Table 5a sum to 0.973), describing the regional spectral shape; absolute source power retains the estimated regional level in dSPM². Mean levels and their dispersion for both forms are given in Table 5a.

Source reconstruction yielded a dissociation (Table 7). The relative spectral profile was highly reproducible for slow activity (delta mean 0.799 ± 0.058 of regional power, median CV = 0.071; theta 0.111 ± 0.020, CV = 0.174) but progressively unstable toward faster rhythms (alpha 0.0405 ± 0.0166, CV = 0.401; sigma 0.0078 ± 0.0045, CV = 0.469; beta 0.0141 ± 0.0118, CV = 0.767). The absolute power per region followed a different ordering, beta becoming least stable (10.6 ± 6.2 dSPM², CV 0.498), followed by delta (750.0 ± 357.2, CV 0.437), while theta, alpha and sigma were comparatively stable (108.2 ± 23.8, CV 0.232; 33.2 ± 7.2, CV 0.242; 5.60 ± 1.58, CV 0.245). Source estimates use the ear-region EMG-corrected data with a 226-electrode average reference excluding the 30 EMG-heavy electrodes (Methods §2.11). These estimates rest on a template head model, a diagonal noise covariance, and a roughly 10% subsample of each night except in the three multi-segment nights, which were inverted in full; the source-space re-filtering uses slightly different band edges. They are therefore exploratory.

Table 7. Source-space variability and spatial-pattern stability (87 nights, 68 Desikan–Killiany (DK) regions).

| Measure               | Mean pairwise r | SD    | Min   | Max   |
| :-------------------- | :-------------- | :---- | :---- | :---- |
| Stability_rel_profile | 0.993           | 0.015 | 0.912 | 1.000 |
| Stability_abs_spatial | 0.943           | 0.073 | 0.485 | 0.993 |
| Stability_abs_raw     | 0.948           | 0.080 | 0.460 | 0.996 |
| Stability_rel_spatial | 0.856           | 0.080 | 0.450 | 0.971 |

The per-region relative spectral profile correlated at r = 0.993 (min 0.912) across all 3,741 night pairs, which were formed from 87 nights and are therefore not independent. Removing global amplitude by band-wise normalisation reduced reproducibility to r = 0.943 (absolute) and r = 0.856 (relative).

## 3.9 Cross-marker comparison and temporal drift

Among the power-based markers (Table 5a), the lowest median CV belonged to source-relative delta (0.071, on a mean of 0.799), with the electrode-level relative delta close behind (0.078, on a mean fraction of 0.808), and the highest to electrode-level relative beta (0.979, on a mean fraction of 0.008), followed by source-relative beta (0.767, on a mean of 0.014); among the ratio and index markers (Table 5b), the sigma antero-posterior gradient was the most stable (0.108, on a mean ratio of 0.379). One entry in Table 5b is excluded from that comparison: PAC (0.089) is an artefact of a compressed dynamic range rather than evidence of stability.

Two markers also drifted monotonically across the recording period (night index vs marker, Spearman): delta power declined (ρ = −0.398, p = 1.3 × 10⁻⁴) and beta power increased (ρ = +0.392, p = 1.7 × 10⁻⁴). PAC (ρ = +0.030) showed no such trend.

This qualifies the CVs of delta and beta power: part of their cross-night dispersion is a slow systematic change rather than stationary noise. A linear trend accounted for at most 15% of each marker's cross-night variance, so the drift is real but not the dominant component.

## 3.10 Stability of an estimate as a function of the number of nights

Because part of the dispersion in the cross-marker comparison is non-stationary, "how many nights are needed" cannot be answered from a single CV. The six sleep-architecture metrics of the staging analysis and the six characteristic-wave counts — twelve metrics in total — were therefore characterised as a function of the number of nights, using the 88 nights of the single-channel set and, throughout, the sleep-period scope defined above.

A coefficient of variation computed over k consecutive nights, averaged over all 88 − k + 1 windows, did not stabilise for any of the twelve metrics: from k = 2 to k = 88 it rose from 0.267 to 0.308 for total sleep time, from 0.308 to 0.474 for N1%, from 0.153 to 0.208 for N2%, from 0.286 to 0.332 for N3%, from 0.384 to 0.477 for REM% and from 0.660 to 1.373 for Wake%, and likewise for all six characteristic-wave counts (0.361 → 0.390 for vertex sharp waves, 0.366 → 0.395 for slow waves, 0.385 → 0.608 for arousal, 0.406 → 0.449 for spindles, 0.454 → 0.476 for K-complexes and 0.470 → 0.509 for sawtooth waves) (Figure 1).

These figures are scoped to this individual and this recording period: they illustrate a design dependence, not a portable design rule.
