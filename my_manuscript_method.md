# 2. Methods

&#x20;

## Part I — Staging, Microstructural Events and Feature-Based Analysis

## 2.1 Dataset

The present study analyses the 101 Nights dataset18 (Regard & Dumas, 2023; DOI: 10.5281/zenodo.7860588), a longitudinal single-subject sleep and dream study. Over 101 consecutive nights, dense-array electroencephalography (EEG) was recorded from a single participant (female, the first author N.R.) using a 256-channel EGI HydroCel Geodesic Sensor Net (Electrical Geodesics Inc., a division of Philips Healthcare, Eugene, OR, USA). The dataset also includes actimetry and infrared video recordings. The project was launched on September 1, 2017, in Eugene, Oregon, USA.

Of the 101 recorded nights, 94 retained a complete raw signal file after download; the remaining seven were unavailable in the public archive. Two further nights (Nathalie-43 and Nathalie-45) proved unrecoverable during preprocessing, leaving 92 analysable records (mean recording duration ± SD: 8.2 ± 1.0 h). Three of these records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to 88 independent nights. The segmental records were assembled chronologically into single nights before analysis, with inter-segment gaps filled as wake, so every night-level statistic is computed per night rather than per file.

### 2.1.1 Electrode nomenclature and reference

The EGI HydroCel GSN 256 system does not map one-to-one onto the 10–20 system, so channel labels in this dataset require explicit verification rather than assumption. Two independent lines of evidence were used.

Hardware reference. The amplifier's physical reference electrode is the vertex (Cz position). This was established empirically: the channel labelled VREF (sensor E257 in the manufacturer's coordinate file, located at x = 0.00, y = 0.00, z = 9.68 cm, the most superior electrode in the net) was identically zero across the entire recording (SD = 0.000 µV; peak-to-peak = 0.0 µV), which can only occur if it is the reference. All scalp channels are therefore expressed relative to the vertex.

Channel identification. Using the manufacturer-supplied digitized coordinates, the electrode at the vertex is E257; the scalp electrode closest to the vertex is E81 (x = 0.00, y = −1.94, z = 9.46 cm, i.e. 1.9 cm posterior to the vertex), which also exhibits the lowest variance of all 256 scalp channels, consistent with its proximity to the reference point. E21 (x = 0.00, y = +9.40, z = 4.66 cm) lies on the frontal midline and corresponds to Fz, not Cz (see Fig. S1). All channel-to-position assignments in this manuscript use the verified manufacturer coordinates rather than the MNE-Python standard GSN-HydroCel-256 template, whose positions are a rescaled version of the same net. The ocular channel used throughout is E248 (x = −6.74, y = +5.99, z = −5.83 cm; lower orbital rim, left eye), validated by its characteristic electro-oculographic waveform.

## 2.2 EEG Acquisition and Preprocessing

EEG data were stored in the EGI native.mff format. For each night, the sampling rate and channel count were determined from the recording metadata (sensorLayout.xml and info1.xml). Raw signals were loaded via the MNE-Python19.

The following preprocessing sequence was applied to every night:

1. Channel selection. Only the 256 scalp electrodes present in the manufacturer montage were retained; the four non-scalp channels (VREF, DIN1, VBeg, VEnd) were discarded. The montage was then attached using the GSN-HydroCel-256 standard montage.

2. Resampling. Data were down-sampled from the native 250 Hz to 100 Hz using a polyphase resampler, upsampling by a factor of 2 and downsampling by a factor of 5, applied in 5-minute blocks and concatenated, so that the full night is never held in memory at the native rate.

3. Bad-channel detection (described below), performed on a 1–40 Hz copy of the resampled data so that slow drifts do not bias the statistics while the band remains aligned with the global analysis band-pass below.

4. Band-pass filtering between 0.1 and 40 Hz using a zero-phase finite impulse response (FIR) filter. A 0.1 Hz high-pass was retained because it matches the spectral range used by the deep-learning event detector; for the event detectors that are sensitive to residual low-frequency power, an additional 0.5–35 Hz band-pass was applied locally.

5. Interpolation of the channels flagged in step 3, using spherical spline interpolation over the montage 20. 

6. No re-referencing, preserving the vertex hardware reference for all scalp-level analyses. An average reference was applied at the point of use for topographic mapping and source reconstruction.

Corrections were limited to bad-channel interpolation and filtering. No independent-component or regression-based artefact removal was applied, so residual ocular and muscular artefact is retained in the signal 21.

Preprocessing was implemented in MNE-Python 1.12 19(Gramfort et al., 2013) and the processed nights were cached as float32 .fif files to avoid repeated computation. Whole-montage dropouts were not corrected; affected epochs were retained in all analyses except the clustering, where all-zero epochs and epochs of near-zero amplitude were excluded.

## 2.3 Conservative Bad-Channel Detection

Because artefact-contaminated channels inflate apparent cross-night variability, a conservative bad-channel detector was developed with the explicit design goal of minimising false positives (i.e. of never discarding a valid electrode). The procedure is related in spirit to the PREP pipeline22 (Bigdely-Shamlo et al., 2015) but adapted to the present dataset, whose reference scheme produces a characteristic and easily mislabelled pattern.

For each record, three statistics were computed per channel:

* Amplitude. The median across 5-second windows of the within-window variance, expressed as a robust z-score of log₁₀ variance (median/MAD based, with the MAD scaled by 1.4826).

* Neighbour similarity. Pearson's r between the channel and the median of its six nearest spatial neighbours (Euclidean distance in the montage coordinate frame), computed within each 5-second window; the median r across windows was retained.

* Flatness. The ratio of the channel's median variance to the median over all channels.

A channel was flagged only if it satisfied at least one strong criterion: (i) near-flat, i.e. median variance < 10⁻⁴ × the across-channel median; (ii) robust z of log₁₀ variance > +6 (one-sided); or (iii) median neighbour correlation < 0.30 while its variance was at or above the across-channel median.

Two design choices were necessary:

* The variance criterion is deliberately one-sided. The channels with the lowest variance were consistently vertex-adjacent. Because the vertex is the hardware reference, channels near it are legitimately attenuated, and a two-sided criterion would systematically mislabel them as defective.

* The low-correlation criterion is gated on variance. Low-amplitude channels necessarily have a lower signal-to-noise ratio and therefore a lower correlation with their neighbours. Without the variance gate, vertex-adjacent channels were repeatedly flagged; with the gate, only genuinely flat channels remained.

The number of interpolated channels was capped at 13 per night (5% of 256) to bound the influence of any single detection step. An audit record containing all detection statistics was written to disk for every record.

## 2.4 Automated Sleep Staging

Sleep stages were classified using YASA17 (Yet Another Spindle Algorithm, version 0.7.0; Vallat & Walker, 2021), an open-source Python package for automated sleep scoring. The SleepStaging class was applied with its default pre-trained LightGBM classifier, using EEG channel E21 (Fz) and the ocular channel E248 as inputs. The classifier outputs five sleep stages per 30-second epoch following the American Academy of Sleep Medicine (AASM) criteria: Wake (W), N1, N2, N3, and REM (R) 1(Iber et al., 2007).

Because the overnight recordings invariably began before sleep onset, a sleep-period detection procedure was applied. The first epoch of the first run of ten consecutive non-Wake epochs was taken as sleep onset and all preceding epochs were discarded; this 5-minute (10 × 30 s) criterion was chosen empirically to exclude the pre-sleep preparation period while retaining all sleep architecture. The end of the sleep period was defined symmetrically, as the last non-Wake epoch of the night, so that terminal wake was excluded as well: every single-channel statistic reported in Results is computed over this sleep period only. In the three nights in which no run of ten consecutive non-Wake epochs occurred, the night was analysed in full rather than trimmed, so that a genuinely fragmented, insomnia-like night is retained rather than discarded. Records spanning multiple .mff segments (due to recording interruptions) were stitched chronologically by their internal recording_date, with temporal gaps between segments filled as Wake epochs and the onset search performed only within the earliest segment.

## 2.5 Characteristic-Wave Detection with SSSM

Discrete sleep microstructural events (characteristic waves) were detected using SSSM, a convolutional neural network implemented in PyTorch that classifies every time point into one of seven categories. The model's outputs are indexed as 0 Spindle, 1 K-complex, 2 Slow wave, 3 Sawtooth, 4 Vertex sharp, 5 Background, 6 Arousal; this ordering is the model's own and is used throughout the analysis.

For wave detection, the filtered EEG signal was resampled to 100 Hz and converted to microvolts. The model processed the data using sliding windows of 300 samples (3 s) with a step of 300 samples (i.e. non-overlapping). Processing was performed in 1-hour blocks, with block boundaries aligned to the 300-sample window grid. Predictions were made independently for each of the 256 channels. Characteristic-wave counts per channel were obtained by counting the number of 3-second windows assigned to each class; This yields a window count rather than a merged event count, so a spindle spanning two adjacent windows contributes two counts.

[Note: SSSM is currently at the preprint stage; a formal citation will be added upon publication.]

## 2.6 Sleep Cycle Analysis

Sleep cycles were identified from the hypnogram.

**Classical cycles.** Following Feinberg and Floyd (1979), a cycle begins at the first N2 or N3 epoch of a NREM period and ends at the last epoch of the ensuing REM period, within the sleep period defined above. REM periods shorter than 2 min were not accepted as cycle terminators, and REM interrupted by 5 min or less of non-REM was treated as continuous. An awakening lasting 10 min or more terminated the cycle at the last NREM epoch. A terminal NREM period without a qualifying REM was truncated at its last NREM epoch and retained as an incomplete cycle; cycles shorter than 15 min were discarded as fragments. For each cycle we recorded its duration and the time spent in each stage, together with the NREM interval preceding REM. Nights recorded in more than one segment (nights 27, 34 and 95) were excluded, because joining segments across acquisition gaps introduces artificial boundaries into any within-night temporal measure.

**Fractal cycles (supplementary).** As a supplementary alternative, an aperiodic-activity-based cycle estimate was computed following Rosenblum et al. (2024). The epoch-level aperiodic exponent of E21 was obtained with IRASA (yasa.irasa) over 0.3–35 Hz; within each night the series was restricted to the sleep period, z-normalised, and smoothed with a Savitzky–Golay filter (polynomial order 5, frame of 101 epochs, ≈50 min). Peaks were detected with a minimum peak distance of 40 epochs (20 min) and a minimum prominence of 0.9 z, with no constraint on peak height; a cycle was the interval between two consecutive peaks, and wake epochs within the sleep period were retained. Because the number of peaks returned by such a procedure is not by itself evidence for a periodic process, observed peak counts were compared, night by night, with 200 phase-randomised surrogates of the same series processed identically. These results are reported in the Supplementary Material and are not used as evidence in the main text.

For the classical analysis we computed, per night, the number of cycles, the mean cycle duration and the duration of the first cycle. Heterogeneity was summarised by the cross-night coefficient of variation and, for nights with at least three cycles, by the within-night coefficient of variation; drift over the recording period was tested with Spearman's rank correlation against night index.

## 2.7 Comprehensive Feature Extraction

A broad set of features was extracted from the EEG (E21) and ocular (E248) channels independently at the 30-second epoch level. The feature groups are summarized in Table 1.

Table 1. Feature groups extracted per 30-second epoch.

| Group                | Description                                                                                                                                                                                  | Source    | Approx. Features |
| :------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------- | :--------------- |
| PSD band power       | Absolute power in the five study-wide bands (delta 0.5–4.5, theta 4.5–8, alpha 8–12, sigma 12–16, beta 16–30 Hz) computed via Welch method (6 s windows); mean and SD per band | E21       | 10               |
| Spectral entropy     | Entropy of the normalized power spectrum                                                                                                                                                     | E21       | 1                |
| Hjorth parameters    | Mobility and complexity                                                                                                                                                                      | E21, E248 | 4 (2 × 2)        |
| Statistical          | Mean, variance, skewness, kurtosis, RMS, line length, zero-crossing rate                                                                                                                     | E21, E248 | 14 (7 × 2)       |
| Entropy              | Sample entropy, permutation entropy, approximate entropy (via antropy)                                                                                                                       | E21, E248 | 6 (3 × 2)        |
| Complexity / Fractal | Lempel-Ziv complexity, Higuchi fractal dimension, detrended fluctuation analysis (DFA)                                                                                                       | E21, E248 | 6 (3 × 2)        |
| catch22              | 22 canonical time-series features (via pycatch22)                                                                                                                                            | E21, E248 | 44 (22 × 2)      |
| Wavelet              | Mean power in 5 frequency bands from discrete wavelet decomposition                                                                                                                          | E21, E248 | 10 (5 × 2)       |
| RQA                  | Recurrence quantification analysis: recurrence rate (RR), determinism (DET), laminarity (LAM), max/mean diagonal line length (L_max, L_mean), trapping time (TT), entropy (ENTR)             | E21, E248 | 14 (7 × 2)       |
| Advanced spectral    | Spectral centroid, spread, skewness, kurtosis, SEF50/90/95, theta/beta ratio, delta/alpha ratio, alpha/beta ratio                                                                            | E21, E248 | 20 (10 × 2)      |
| Autocorrelation      | ACF zero-crossing, first minimum, decay rate, lag-1, lag-10                                                                                                                                  | E21, E248 | 10 (5 × 2)       |
| tsfresh              | Comprehensive time-series feature library; all available features computed without pre-filtering (~770 per channel)                                                                          | E21, E248 | ~1,540           |
| SSSM waves           | Counts of 7 characteristic-wave types per epoch (see above)                                                                                                                                   | E21       | 7                |

Note. RMS, root mean square; SEF, spectral edge frequency; ACF, autocorrelation function; RQA, recurrence quantification analysis; DFA, detrended fluctuation analysis.

In total, approximately 1,688 features were extracted per 30-second epoch, spanning frequency-domain, time-domain, complexity, entropy, fractal, recurrence, and microstructural event domains.

## 2.8 Preprocessing Pipeline for Clustering

Prior to clustering, a six-step preprocessing pipeline was applied to the epoch-level feature matrix:

Step 1 — Data cleaning. Features with more than 50% missing values across epochs were removed. Epochs containing any remaining missing values were subsequently dropped.

Step 2 — Log transformation. Power-domain features were log-transformed ( ), where epsilon is the minimum non-zero absolute value in the column) to reduce the skewness inherent in power distributions.

Step 3 — Zero-variance removal. Features with standard deviation below 10⁻¹⁰ were removed.

Step 4 — High-correlation removal. Pairwise Pearson correlations were computed on a random subsample of 5,000 epochs (for computational efficiency). Feature pairs with |r| > 0.95 were identified, and one feature from each pair was dropped iteratively.

Step 5 — Stage-discriminative feature selection. To ensure that selected features capture differences across sleep stages rather than noise, ANOVA F-tests[cz2]  (p < 0.001) were performed on eight stage-pair contrasts: (W, REM), (W, N1), (N1, N2), (N2, N3), (N3, REM), (W, N2), (N1, N3), and (N2, REM). For each contrast, the top 20 features ranked by F-score were retained. The union of features selected across all contrasts formed the final feature set. The clustering itself did not use stage labels; they entered only through this selection step.

Step 6 — Within-domain standardisation and vector normalisation. Feature families differ widely both in scale and in the number of variables they contribute: spectral power yields five band values per channel, whereas the tsfresh library contributes several hundred descriptors per channel. Standardising the pooled vector would therefore allow the largest families to dominate the representation. Features were instead divided into families by measurement domain — spectral power and spectral-shape descriptors, time-domain statistics, entropy measures, fractal and complexity measures, recurrence quantification, wavelet band power, the catch22 canonical set, the tsfresh library, and the detected wave counts — and, within each domain, by signal source (EEG or EOG). Each domain-and-source block was standardised separately to zero mean and unit variance, so that every family contributes on an equal footing irrespective of how many variables it contains. The standardised blocks were then concatenated, and each epoch's full feature vector was rescaled to unit L2 norm, so that epochs are compared on the shape of their feature profile rather than on its overall magnitude. The six steps reduced the 1,688 candidate features to 42 dimensions; one selected feature was the sole member of its domain-and-source block, could not be standardised within that block, and was therefore not carried forward.

## 2.9 Optimal Cluster Number Determination (Elbow Method)

The number of clusters was determined from the inertia curve. K-means was run for k = 2 to 15 on a random subsample of 15,000 epochs. For each k the within-cluster sum of squares was recorded, and the elbow was taken as the point at which its decline decelerated most sharply.

Because AASM defines five stages, k = 5 was also evaluated as a theory-driven candidate. The inertia curve flattens between k = 5 and k = 6, so the elbow does not identify a single value unambiguously; the theory-driven candidate k = 5 was therefore adopted and carried forward to the final fit.

## 2.10 K-Means Clustering

The final model was fitted with k = 5 on all sleep-period epochs of the 88 nights (n = 78,766), without subsampling or class reweighting. Clustering used 50 independent initialisations, at most 500 iterations and a fixed random seed.

Evaluation addressed two separate questions. Internal cohesion was summarised by the mean silhouette coefficient, which measures how well an epoch fits its own cluster relative to the nearest alternative. Agreement with the automated staging was described by the adjusted Rand index (ARI) and normalised mutual information (NMI), with the Hungarian algorithm giving the optimal one-to-one assignment between clusters and stages and the resulting per-stage agreement. Agreement measures how closely two automatic partitions coincide; it does not establish that either is correct.

## Part II — Whole-Brain and Source-Space Analyses

The whole-montage analyses below differ from the single-channel analyses in three respects. First, no sleep staging enters: every 30-second epoch of every night is included, so the quantities mix wake and all sleep stages. The state-conditioned analyses below are the one exception: they apply the same tensor to the epochs of a given stage or cluster. Second, no artefact rejection is applied beyond the bad-channel step above, so ocular and muscular artefacts remain. Third, band power is defined on the five bands above; the source-space analysis below re-filters the data and therefore uses slightly different band edges.

## 2.11 Whole-Brain Spectral Power Topography

For the topographic analysis an average reference was applied to the cached data, because a vertex-referenced montage renders the power at the vertex itself identically zero and thereby distorts scalp maps.

Power spectral density was estimated for each 30-second epoch and each of the 256 channels using Welch's method with a single 30-second segment (nperseg = 3000 samples at 100 Hz, no overlap, linear detrending), giving a frequency resolution of 0.033 Hz. Five study-wide bands were integrated by the trapezoidal rule: delta (0.5–4.5 Hz), theta (4.5–8 Hz), alpha (8–12 Hz), sigma (12–16 Hz), and beta (16–30 Hz); the same five bands are used throughout Part II. The result is a per-epoch tensor of shape (n_epochs × 5 bands × 256 channels). Per-night values were summarised, at each channel and band, by the median across all 30-second epochs of that night — the same robust summary as in the source-space analysis — because brief movement artefacts can inflate a mean.

Band power was analysed in absolute and relative form. The absolute form retains the estimated power (V²). For the electrode-level relative form, the per-night value of a band was its median absolute power divided by the sum of the five bands' median absolute powers at the same electrode; the five bands are contiguous and together span 0.5–30 Hz, so the five relative values of a channel-night sum to one and depend only on the spectral shape. (In the source-space pipeline, the fraction is formed per epoch before the nightly median; at the electrode level the nightly medians were normalised directly.) The two forms are reported side by side because they separate a change in spectral profile from a change in total power.

Four of the ten target markers derive directly from this tensor: slow-wave activity (SWA), taken as delta-band power; spindle expression measured spectrally, taken as sigma-band power; and the state-conditioned topographies, which apply the same tensor to the epochs of a given stage or cluster.

**State-conditioned topographies.** The band-power tensor described above was also analysed one state at a time, to ask whether the cross-night heterogeneity of the whole-brain spectrum depends on how states are defined. Two partitions of the same epochs were used: the five YASA stages and the five k-means clusters. For each night and each state, the epochs assigned to that state were retained, each epoch's band powers at each electrode were converted to fractions of that epoch's five-band total, and these epoch-level relative maps were averaged across epochs to give one 256-electrode × 5-band map per state and night. A state–night cell entered the analysis only if it contained at least ten 30-second epochs (5 min); cells below this threshold were treated as missing. Because these maps are normalised epoch by epoch, they differ slightly in construction from the electrode-level relative form described above, in which the nightly median absolute powers were normalised after averaging.

For each state and band, the per-night maps were correlated pairwise across the 256 electrodes using Spearman's rank correlation, and the mean correlation over all night pairs was taken as the summary. As the number of contributing nights differed among states, the state-averaged summary for each band was computed on the nights common to all five states: the five state-specific correlation matrices were formed on that common set and averaged, giving one value per band and partition. The k-means partition was built from a feature set restricted to stage-discriminative features, so the two partitions are not independent; their comparison tests whether the heterogeneity is tied to one particular state definition rather than whether two independent methods agree.

## 2.12 Phase–Amplitude Coupling between Slow and Spindle Bands

The temporal coupling between slow waves and spindles was quantified with the modulation index (MI) of Tort et al. (2010)24. For each channel, the delta band (0.5–4 Hz, slightly narrower than the 0.5–4.5 Hz power band) was extracted as the phase-giving signal and the sigma band (12–16 Hz) as the amplitude-giving signal, using fourth-order Butterworth filters applied zero-phase. Analytic signals were obtained via the Hilbert transform, yielding instantaneous delta phase φ(t) and sigma amplitude A(t).

MI was computed within each 30-second epoch. Phase was binned into 18 bins of 20° each; the mean sigma amplitude was computed for each bin and normalised to a probability distribution P(j) over bins; and MI was defined as

MI = (log N − H)/log N, where

H = −Σ_{j=1}^{N} P(j) log P(j) and N = 18,

so that MI = 0 indicates a uniform (uncoupled) distribution of amplitude across delta phase. Epoch-level MI values were summarised per channel by their median, giving a whole-brain map of coupling between the slow and spindle bands for each night.

## 2.13 Hemispheric Asymmetry and Antero-Posterior Gradient

Two spatial descriptors were derived from the epoch-resolved band-power tensor described above.

Hemispheric asymmetry. Left-hemisphere channels (x < 0 in the verified montage coordinates) were paired with the nearest mirrored right-hemisphere channel (mirror position (−x, y, z)), accepting pairs within 3 cm; this yielded 122 homologous pairs. For each pair and each band, a laterality index was computed from the epoch-median power as

LI = (L − R)/(L + R),

with positive values indicating leftward dominance. Because LI is signed, its cross-night dispersion is reported as a standard deviation rather than a coefficient of variation, which would be undefined for a quantity whose mean may approach zero.

Antero-posterior gradient. Using the y coordinate of the verified montage (positive anterior, confirmed against the known Fz position of E21), the anterior-most and posterior-most quartiles of channels (64 electrodes each) were selected, and the gradient was defined per band, per night, as the ratio of mean power in the anterior quartile to mean power in the posterior quartile. A value above 1 indicates anterior predominance.

## 2.14 Source-Space Analysis

To move from sensor space to the cortical generators of the sleep oscillations, each night was subjected to distributed source reconstruction.

Forward model. A cortical surface source space was defined on the fsaverage template brain25 using an octahedral grid at subdivision level 5, which yields 2,052 sources at an average spacing of about 8–10 mm. The volume conductor was modelled with a three-layer boundary-element model, with conductivities of 0.3, 0.006 and 0.3 S/m for scalp, skull and brain26. Electrode positions were aligned to the template using an affine head-to-MRI transform estimated from the fiducial landmarks. Because the forward solution is identical across nights, it was computed once and stored for reuse.

Inverse solution. Before epoching, an average reference was applied to the data. MNE-Python represents this reference as a projection applied to the signals at analysis time rather than as a permanent change to the recording, and an EEG inverse operator cannot be computed unless the data carry such a projection; the forward solution was therefore built from information carrying the same projection, so that the two remain consistent. Data were then segmented into 30-second epochs, and every tenth epoch was submitted to the inverse operator (approximately 107 epochs per night, or about 53 min of data); this decimation bounds memory and computation, while the spectral estimate for each selected epoch still uses the full 30-second segment.

Source estimation and ROI summarisation. Current density was estimated with dynamic statistical parametric mapping (dSPM)27, with each source loosely constrained to the cortical surface (loose orientation 0.2) and its normal component retained. Because the sign of that normal depends on the vertex ordering of the surface mesh and is not consistent within a region, source time courses were sign-aligned within each region before averaging (a mean-flip aggregation), which reduces cancellation between sources with opposing orientations. Time courses were extracted for the 68 cortical regions of the Desikan–Killiany atlas 28(Desikan et al., 2006); the atlas covers the cortical mantle only, and subcortical structures are not represented. For each epoch and region, band power was computed by Welch's method with 4-second windows in the five study-wide bands, together with the total 0.5–40 Hz power. Band power was expressed both in absolute terms and as a fraction of the total power in the same region. Epoch-level values were summarized per region by the median, which is less sensitive than the mean to brief movement artefacts.

Each night thus yielded two 68-region × 5-band matrices: an absolute matrix that retains both regional power and its spatial distribution, and a relative matrix that depends only on spectral shape. Both are reported because they separate a shift in spectral profile from a change in total power.

## 2.15 Cross-Night Heterogeneity of Sleep Metrics

Cross-night heterogeneity was quantified at two levels: the dispersion and spatial reproducibility of the whole-brain markers across the 87 whole-brain nights, and the dependence of sleep-metric and cluster-composition estimates on the number of nights averaged.

**Dispersion and spatial reproducibility.** The first statistic described dispersion in magnitude: the coefficient of variation, computed for every scalar marker at every spatial location as the ratio of the cross-night sample standard deviation (n − 1 denominator) to the absolute mean. Because this ratio is undefined or unstable when the mean approaches zero, it was applied only to strictly positive markers, and for the signed laterality index, whose mean may cross zero, the standard deviation is reported instead. Across 256 channels a few artefact-prone locations can generate extreme values, so each marker is summarised by the median coefficient of variation over spatial locations, with the maximum reported separately. Both power forms described above were subjected to the same statistic; for the relative measures the five fractions of a location sum to one, so their dispersions are coupled and are read as a description of spectral-shape variability rather than as five independent markers.

The second statistic asked whether the spatial pattern of a marker is reproducible within the individual, independently of its amplitude: the per-night maps were flattened into vectors and correlated pairwise across all 3,741 pairs of nights, with the mean Pearson correlation taken as the summary. Four variants were computed: (i) the relative spectral profile of each region without further normalisation; (ii) the unnormalised absolute source-power map; (iii) the absolute map divided, within each band, by that band's mean across regions; and (iv) the same band-wise normalisation applied to the relative map. The first two retain overall amplitude; the last two isolate spatial shape.

**Dependence on the number of nights.** To describe how the estimate of each sleep metric behaves as recording nights accumulate, a deterministic sliding-window analysis was used. For each metric m, let x₁, x₂, …, x_N be the per-night values in chronological order. For every k from 2 to N, the coefficient of variation CV(k) = |SD/mean| (sample SD, ddof = 1) was computed within each consecutive window of k nights and averaged over all N − k + 1 windows, giving a trajectory of expected dispersion as a function of the number of nights averaged. In addition, the relative deviation of the cumulative mean over the first k nights from the full-sample mean, |μ(k) − μ(N)|/|μ(N)|, was recorded for the cumulative-mean summary. No convergence threshold was imposed: the full trajectory was retained, and the analysis reports how dispersion changes with k rather than a single minimum number of nights.

The analysis was applied to twelve metrics: total sleep time and the five stage proportions (Wake, N1, N2, N3 and REM), together with the counts of six characteristic-wave classes (spindle, K-complex, slow wave, sawtooth, vertex sharp and arousal). The same sliding-window CV was applied to the per-night composition of the five k-means clusters described above, using the 88-night clustering set (n = 78,766 epochs): for each night, the number of epochs assigned to each cluster and that number as a percentage of the night's epochs were computed, and CV(k) was evaluated over all 88 − k + 1 consecutive windows for each of the five clusters in both forms, giving ten trajectories. Because the windows are specified by the data rather than drawn at random, the procedure requires no resampling.

These values are scoped to this individual and are not a prescription for how many nights a future study should record.

## 2.16 Software and Reproducibility

Preprocessing, event detection, coupling analysis, source reconstruction and statistical summarisation were implemented in Python 3.11 using MNE-Python 1.12 (Gramfort et al., 2013), YASA 0.7.0 (Vallat & Walker, 2021), SciPy 1.14, NumPy 1.26, scikit-learn, and PyTorch (CPU) for the SSSM network. Every analysis module exists in two synchronised forms: a script used for batch execution and a Jupyter notebook used for interactive inspection. A memory-guard layer (subprocess isolation between modules, plus per-night free-memory checks) was added because whole-night 256-channel processing approaches the available 32 GB of system memory. All detection decisions, including the per-night bad-channel audit records, are retained on disk.

***


 [cz2]须详细了解




## References

&#x20;

1.      Iber, C., Ancoli-Israel, S., Chesson, A., & Quan, S. F. The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications.

2.      Agnew, H. W., Webb, W. B. & Williams, R. L. THE FIRST NIGHT EFFECT: AN EEG STUDYOF SLEEP. Psychophysiology 2, 263–266 (1966).

3.      Ding, L., Chen, B., Dai, Y. & Li, Y. A meta-analysis of the first-night effect in healthy individuals for the full age spectrum. Sleep Med. 89, 159–165 (2022).

4.      Levendowski, D. J. et al. The Accuracy, Night-to-Night Variability, and Stability of Frontopolar Sleep Electroencephalography Biomarkers. J. Clin. Sleep Med. 13, 791–803 (2017).

5.      Bei, B., Wiley, J. F., Trinder, J. & Manber, R. Beyond the mean: A systematic review on the correlates of daily intraindividual variability of sleep/wake patterns. Sleep Med. Rev. 28, 108–124 (2016).

6.      Zeitlhofer, J. et al. Topographic distribution of sleep spindles in young healthy subjects. J. Sleep Res. 6, 149–155 (1997).

7.      De Gennaro, L. & Ferrara, M. Sleep spindles: an overview. Sleep Med. Rev. 7, 423–440 (2003).

8.      Cox, R., Schapiro, A. C., Manoach, D. S. & Stickgold, R. Individual Differences in Frequency and Topography of Slow and Fast Sleep Spindles. Front. Hum. Neurosci. 11, 433 (2017).

9.      Andrillon, T. et al. Sleep Spindles in Humans: Insights from Intracranial EEG and Unit Recordings. J. Neurosci. 31, 17821–17834 (2011).

10.   Massimini, M., Huber, R., Ferrarelli, F., Hill, S. & Tononi, G. The Sleep Slow Oscillation as a Traveling Wave. J. Neurosci. 24, 6862–6870 (2004).

11.   Mölle, M., Marshall, L., Gais, S. & Born, J. Grouping of Spindle Activity during Slow Oscillations in Human Non-Rapid Eye Movement Sleep. J. Neurosci. 22, 10941–10947 (2002).

12.   Klinzing, J. G. et al. Spindle activity phase-locked to sleep slow oscillations. NeuroImage 134, 607–616 (2016).

13.   Ferrara, M., De Gennaro, L., Curcio, G., Cristiani, R. & Bertini, M. Interhemispheric asymmetry of human sleep EEG in response to selective slow-wave sleep deprivation. Behav. Neurosci. 116, 976–981 (2002).

14.   Murphy, M. et al. Source modeling sleep slow waves. Proc. Natl. Acad. Sci. 106, 1608–1613 (2009).

15.   Riedner, B. A. et al. Sleep Homeostasis and Cortical Synchronization: III. A High-Density EEG Study of Sleep Slow Waves in Humans. Sleep 30, 1643–1657 (2007).

16.   Regard, N. & Dumas, G. 101-nights -sleep and dream study night 101. Zenodo https://doi.org/10.5281/ZENODO.7860588 (2023).

17.   Vallat, R. & Walker, M. P. An open-source, high-performance tool for automated sleep staging. eLife 10, e70092 (2021).

18.   Regard, N., & Dumas, G. (2023). 101 Nights — sleep and dream study [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7860588.

19.   Gramfort, A. MEG and EEG data analysis with MNE-Python. Front. Neurosci. 7, (2013).

20.   Perrin, F., Pernier, J., Bertrand, O. & Echallier, J. F. Spherical splines for scalp potential and current density mapping. Electroencephalogr. Clin. Neurophysiol. 72, 184–187 (1989).

21.   Urigüen, J. A. & Garcia-Zapirain, B. EEG artifact removal—state-of-the-art and guidelines. J. Neural Eng. 12, 031001 (2015).

22.   Bigdely-Shamlo, N., Mullen, T., Kothe, C., Su, K.-M. & Robbins, K. A. The PREP pipeline: standardized preprocessing for large-scale EEG analysis. Front. Neuroinformatics 9, (2015).

23.   Rosenblum, Y. et al. Fractal cycles of sleep, a new aperiodic activity-based definition of sleep cycles. eLife 13, RP96784 (2025).

24.   Tort, A. B. L., Komorowski, R., Eichenbaum, H. & Kopell, N. Measuring Phase-Amplitude Coupling Between Neuronal Oscillations of Different Frequencies. J. Neurophysiol. 104, 1195–1210 (2010).

25.   Fischl, B., Sereno, M. I., Tootell, R. B. H. & Dale, A. M. High-resolution intersubject averaging and a coordinate system for the cortical surface. Hum. Brain Mapp. 8, 272–284 (1999).

26.   Hamalainen, M. S. & Sarvas, J. Realistic conductivity geometry model of the human head for interpretation of neuromagnetic data. IEEE Trans. Biomed. Eng. 36, 165–171 (1989).

27.   Dale, A. M. et al. Dynamic Statistical Parametric Mapping. Neuron 26, 55–67 (2000).

28.   Desikan, R. S. et al. An automated labeling system for subdividing the human cerebral cortex on MRI scans into gyral based regions of interest. NeuroImage 31, 968–980 (2006).

29.   Chouraki, A., Tournant, J., Arnal, P., Pépin, J.-L. & Bailly, S. Objective multi-night sleep monitoring at home: variability of sleep parameters between nights and implications for the reliability of sleep assessment in clinical trials. SLEEP 46, zsac319 (2023).

30.   Leota, J. et al. How many nights are needed? The short-term stability of intraindividual variability in sleep parameters derived from accelerometry data in a cohort of normal sleepers. SLEEP zsag040 (2026) doi:10.1093/sleep/zsag040.

31.   Purcell, S. M. et al. Characterizing sleep spindles in 11,630 individuals from the National Sleep Research Resource. Nat. Commun. 8, 15930 (2017).

32.   Warby, S. C. et al. Sleep-spindle detection: crowdsourcing and evaluating performance of experts, non-experts and automated methods. Nat. Methods 11, 385–392 (2014).

33.   Ray, L. B. et al. Expert and crowd-sourced validation of an individualized sleep spindle detection method employing complex demodulation and individualized normalization. Front. Hum. Neurosci. 9, (2015).

34.   Pascual-Marqui, R. D. et al. Assessing interactions in the brain with exact low-resolution electromagnetic tomography. Philos. Trans. R. Soc. Math. Phys. Eng. Sci. 369, 3768–3784 (2011).

 
