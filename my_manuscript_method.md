# 2. Methods

&#x20;

## Part I — Staging, Microstructural Events and Feature-Based Analysis

## 2.1 Dataset

The present study analyses the 101 Nights dataset [16], a longitudinal single-subject sleep and dream study. Over 101 consecutive nights, dense-array electroencephalography (EEG) was recorded from a single participant (female, the first author N.R.) using a 256-channel EGI HydroCel Geodesic Sensor Net (Electrical Geodesics Inc., a division of Philips Healthcare, Eugene, OR, USA). The dataset also includes actimetry and infrared video recordings. The project was launched on September 1, 2017, in Eugene, Oregon, USA.

Of the 101 recorded nights, 94 retained a complete raw signal file after download; the remaining seven were unavailable in the public archive. Two further nights (Nathalie-43 and Nathalie-45) proved unrecoverable during preprocessing, leaving 92 analysable records (mean recording duration ± SD: 8.2 ± 1.0 h). Three of these records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to 88 independent nights. The segmental records were assembled chronologically into single nights before analysis, with inter-segment gaps filled as wake. Night-level statistics were computed per assembled night.

### 2.1.1 Electrode nomenclature and reference

Channel labels were verified using two independent lines of evidence.

Hardware reference. The amplifier's physical reference electrode is the vertex (Cz position). This was established empirically: the channel labelled VREF (sensor E257 in the manufacturer's coordinate file, located at x = 0.00, y = 0.00, z = 9.68 cm, the most superior electrode in the net) was identically zero across the entire recording (SD = 0.000 µV; peak-to-peak = 0.0 µV). All scalp channels are expressed relative to the vertex.

Channel identification. Using the manufacturer-supplied digitized coordinates, the electrode at the vertex is E257; the scalp electrode closest to the vertex is E81 (x = 0.00, y = −1.94, z = 9.46 cm, i.e. 1.9 cm posterior to the vertex). E21 (x = 0.00, y = +9.40, z = 4.66 cm) lies on the frontal midline and corresponds to Fz (see Fig. S1). All channel-to-position assignments in this manuscript use the manufacturer-supplied coordinates. The ocular channel used throughout is E248 (x = −6.74, y = +5.99, z = −5.83 cm; lower orbital rim, left eye).

## 2.2 EEG Acquisition and Preprocessing

EEG data were stored in the EGI native.mff format. For each night, the sampling rate and channel count were determined from the recording metadata (sensorLayout.xml and info1.xml). Raw signals were loaded via MNE-Python [18].

The following preprocessing sequence was applied to every night:

1. Channel selection. Only the 256 scalp electrodes present in the manufacturer montage were retained; the four non-scalp channels (VREF, DIN1, VBeg, VEnd) were discarded. The montage was then attached using the GSN-HydroCel-256 standard montage.

2. Resampling. Data were down-sampled from the native 250 Hz to 100 Hz using a polyphase resampler, upsampling by a factor of 2 and downsampling by a factor of 5, applied in 5-minute blocks and concatenated.

3. Bad-channel detection (described below), performed on a 1–40 Hz copy of the resampled data.

4. Band-pass filtering between 0.1 and 40 Hz using a zero-phase finite impulse response (FIR) filter. For the event detectors that are sensitive to residual low-frequency power, an additional 0.5–35 Hz band-pass was applied locally.

5. Interpolation of the channels flagged in step 3, using spherical spline interpolation over the montage [19]. 

6. No re-referencing, preserving the vertex hardware reference for all scalp-level analyses. An average reference was applied at the point of use for topographic mapping and source reconstruction.

For the single-channel analyses (Part I), corrections were limited to bad-channel interpolation and filtering; no independent-component or regression-based artefact removal was applied. Residual ocular and muscular artefact is retained in that signal [20]. The whole-brain and source-space analyses (Part II) additionally used the lateral temporal–facial EMG correction and electrode exclusion described in §2.12.

Preprocessing was implemented in MNE-Python 1.12 [18] and the processed nights were cached as float32 .fif files. Whole-montage dropouts were not corrected; affected epochs were retained in all analyses except the clustering, where all-zero epochs and epochs of near-zero amplitude were excluded.

## 2.3 Bad-Channel Detection

A bad-channel detector was applied, related in spirit to the PREP pipeline [21] and adapted to the present dataset.

For each record, three statistics were computed per channel:

* Amplitude. The median across 5-second windows of the within-window variance, expressed as a robust z-score of log₁₀ variance (median/MAD based, with the MAD scaled by 1.4826).

* Neighbour similarity. Pearson's r between the channel and the median of its six nearest spatial neighbours (Euclidean distance in the montage coordinate frame), computed within each 5-second window; the median r across windows was retained.

* Flatness. The ratio of the channel's median variance to the median over all channels.

A channel was flagged if it satisfied at least one of three criteria: (i) near-flat, i.e. median variance < 10⁻⁴ × the across-channel median; (ii) robust z of log₁₀ variance > +6 (one-sided); or (iii) median neighbour correlation < 0.30 while its variance was at or above the across-channel median.

The number of interpolated channels was capped at 13 per night (5% of 256). An audit record containing all detection statistics was written to disk for every record.

## 2.4 Cross-Night Coefficient of Variation

Cross-night dispersion of a marker is expressed as the coefficient of variation,

CV = |σ / μ|,

where σ is the cross-night sample standard deviation (n − 1 denominator) and μ is the cross-night mean. CV was applied to strictly positive markers; for the signed laterality index, whose mean may cross zero, the standard deviation is reported instead.

## 2.5 Automated Sleep Staging

Sleep stages were classified using YASA [17] (Yet Another Spindle Algorithm, version 0.7.0), an open-source Python package for automated sleep scoring. The SleepStaging class was applied with its default pre-trained LightGBM classifier, using EEG channel E21 (Fz) and the ocular channel E248 as inputs. The classifier outputs five sleep stages per 30-second epoch following the American Academy of Sleep Medicine (AASM) criteria: Wake (W), N1, N2, N3, and REM (R) [1].

A sleep-period detection procedure was applied. The first epoch of the first run of ten consecutive non-Wake epochs was taken as sleep onset and all preceding epochs were discarded. The end of the sleep period was defined symmetrically, as the last non-Wake epoch of the night. Every single-channel statistic reported in Results is computed over this sleep period only. In the three nights in which no run of ten consecutive non-Wake epochs occurred, the night was analysed in full. Records spanning multiple .mff segments (due to recording interruptions) were stitched chronologically by their internal recording_date, with temporal gaps between segments filled as Wake epochs and the onset search performed only within the earliest segment.

## 2.6 Characteristic-Wave Detection with SSSM

Discrete sleep microstructural events (characteristic waves) were detected using SSSM, a convolutional neural network implemented in PyTorch that classifies every time point into one of seven categories. The model's outputs are indexed as 0 Spindle, 1 K-complex, 2 Slow wave, 3 Sawtooth, 4 Vertex sharp, 5 Background, 6 Arousal; this ordering is the model's own and is used throughout the analysis.

For wave detection, the filtered EEG signal was resampled to 100 Hz and converted to microvolts. The model processed the data using sliding windows of 300 samples (3 s) with a step of 300 samples (i.e. non-overlapping). Processing was performed in 1-hour blocks, with block boundaries aligned to the 300-sample window grid. Predictions were made independently for each of the 256 channels. Characteristic-wave counts per channel were obtained by counting the number of 3-second windows assigned to each class; a wave spanning two adjacent windows contributes two counts.

## 2.7 Sleep Cycle Analysis

Sleep cycles were identified from the hypnogram.

**Classical cycles.** Following Feinberg and Floyd [22], a cycle begins at the first N2 or N3 epoch of a NREM period and ends at the last epoch of the ensuing REM period, within the sleep period defined above. REM periods shorter than 2 min were not accepted as cycle terminators, and REM interrupted by 5 min or less of non-REM was treated as continuous. An awakening lasting 10 min or more terminated the cycle at the last NREM epoch. A terminal NREM period without a qualifying REM was truncated at its last NREM epoch and retained as an incomplete cycle; cycles shorter than 15 min were discarded as fragments. For each cycle we recorded its duration and the time spent in each stage, together with the NREM interval preceding REM. Nights recorded in more than one segment (nights 27, 34 and 95) were excluded.

**Fractal cycles (supplementary).** As a supplementary alternative, an aperiodic-activity-based cycle estimate was computed following Rosenblum et al. [23]. The epoch-level aperiodic exponent of E21 was obtained with IRASA (yasa.irasa) over 0.3–35 Hz; within each night the series was restricted to the sleep period, z-normalised, and smoothed with a Savitzky–Golay filter (polynomial order 5, frame of 101 epochs, ≈50 min). Peaks were detected with a minimum peak distance of 40 epochs (20 min) and a minimum prominence of 0.9 z, with no constraint on peak height; a cycle was the interval between two consecutive peaks, and wake epochs within the sleep period were retained. Observed peak counts were compared, night by night, with 200 phase-randomised surrogates of the same series processed identically. These results are reported in the Supplementary Material.

For the classical analysis we computed, per night, the number of cycles, the mean cycle duration and the duration of the first cycle. Heterogeneity was summarised by the cross-night coefficient of variation and, for nights with at least three cycles, by the within-night coefficient of variation; drift over the recording period was tested with Spearman's rank correlation against night index.

## 2.8 Comprehensive Feature Extraction

A broad set of features was extracted from the EEG (E21) and ocular (E248) channels independently at each 30-second epoch. These comprised frequency-domain measures (PSD band power, spectral entropy, wavelet band power, advanced spectral descriptors and autocorrelation), time-domain statistics, Hjorth parameters, entropy and complexity/fractal measures, recurrence quantification analysis (RQA), the catch22 and tsfresh feature libraries, and counts of the seven SSSM characteristic-wave classes. In total, approximately 1,688 features were extracted per epoch. A detailed listing of feature groups, sources and approximate counts is provided in Supplementary Table S1.

## 2.9 Preprocessing Pipeline for Clustering

Prior to clustering, a six-step preprocessing pipeline was applied to the epoch-level feature matrix:

Step 1 — Data cleaning. Features with more than 50% missing values across epochs were removed. Epochs containing any remaining missing values were subsequently dropped.

Step 2 — Log transformation. Power-domain features were log-transformed ( ), where epsilon is the minimum non-zero absolute value in the column).

Step 3 — Zero-variance removal. Features with standard deviation below 10⁻¹⁰ were removed.

Step 4 — High-correlation removal. Pairwise Pearson correlations were computed on a random subsample of 5,000 epochs. Feature pairs with |r| > 0.95 were identified, and one feature from each pair was dropped iteratively.

Step 5 — Stage-discriminative feature selection. ANOVA F-tests[cz2]  (p < 0.001) were performed on eight stage-pair contrasts: (W, REM), (W, N1), (N1, N2), (N2, N3), (N3, REM), (W, N2), (N1, N3), and (N2, REM). For each contrast, the top 20 features ranked by F-score were retained. The union of features selected across all contrasts formed the final feature set. The clustering itself did not use stage labels; they entered only through this selection step.

Step 6 — Within-domain standardisation and vector normalisation. Features were divided into families by measurement domain — spectral power and spectral-shape descriptors, time-domain statistics, entropy measures, fractal and complexity measures, recurrence quantification, wavelet band power, the catch22 canonical set, the tsfresh library, and the detected wave counts — and, within each domain, by signal source (EEG or EOG). Each domain-and-source block was standardised separately to zero mean and unit variance. The standardised blocks were then concatenated, and each epoch's full feature vector was rescaled to unit L2 norm. The six steps reduced the 1,688 candidate features to 42 dimensions; one selected feature was the sole member of its domain-and-source block, could not be standardised within that block, and was therefore not carried forward.

## 2.10 Optimal Cluster Number Determination (Elbow Method)

The number of clusters was determined from the inertia curve. K-means was run for k = 2 to 15 on a random subsample of 15,000 epochs. For each k the within-cluster sum of squares was recorded, and the elbow was taken as the point at which its decline decelerated most sharply.

The inertia curve flattened between k = 5 and k = 6; k = 5 was adopted and carried forward to the final fit.

## 2.11 K-Means Clustering

The final model was fitted with k = 5 on all sleep-period epochs of the 88 nights (n = 78,766), without subsampling or class reweighting. Clustering used 50 independent initialisations, at most 500 iterations and a fixed random seed.

Evaluation addressed two separate questions. Internal cohesion was summarised by the mean silhouette coefficient, which measures how well an epoch fits its own cluster relative to the nearest alternative. Agreement with the automated staging was described by the adjusted Rand index (ARI) and normalised mutual information (NMI), with the Hungarian algorithm giving the optimal one-to-one assignment between clusters and stages and the resulting per-stage agreement.

## Part II — Whole-Brain and Source-Space Analyses

The whole-montage analyses below differ from the single-channel analyses in three respects. First, sleep staging does not enter except in two places: the state-conditioned analyses, which apply the same tensor to the epochs of a given stage or cluster, and the stage-stratified phase–amplitude coupling analysis (§2.13); elsewhere stage labels are used only to set the Wake versus non-Wake threshold of the EMG correction (§2.12). Second, beyond the bad-channel step above and the lateral temporal–facial EMG correction (§2.12), no ocular or movement artefact rejection is applied. Third, band power is defined on the five bands above; the source-space analysis below re-filters the data and uses slightly different band edges.

## 2.12 Whole-Brain Spectral Power Topography

For the topographic analysis an average reference was applied to the cached 256-channel data.

**Lateral temporal–facial EMG correction.** The whole-brain and source-space analyses used data corrected for myogenic contribution in two steps. Within each 30-s epoch, the signal was adaptively regressed against the first 12 principal components of the 32 lateral temporal–facial reference electrodes (over the bilateral temporal and cheek regions) in the 12–40 Hz band. Residual epochs exceeding a stage-specific threshold (0.2 during Wake, 0.1 in the other stages) were then interpolated epoch by epoch; an epoch in which more than 10% of electrodes exceeded the threshold was marked as a bad segment and left uninterpolated.

**Exclusion of EMG-heavy electrodes.** Thirty electrodes with the strongest myogenic leakage before correction (median relative beta > 0.016 across the 87 nights) were excluded from electrode-level band-power statistics and topographic maps (226 electrodes retained). Source reconstruction used the same 226-electrode subset for the average reference and the forward solution.

Power spectral density was estimated for each 30-second epoch and each of the 226 retained electrodes using Welch's method with a single 30-second segment (nperseg = 3000 samples at 100 Hz, no overlap, linear detrending), giving a frequency resolution of 0.033 Hz. Five study-wide bands were integrated by the trapezoidal rule: delta (0.5–4 Hz), theta (4–8 Hz), alpha (8–12 Hz), sigma (12–16 Hz), and beta (16–30 Hz); the same five bands are used throughout Part II. The result is a per-epoch tensor of shape (n_epochs × 5 bands × 226 channels). Per-night values were summarised, at each channel and band, by the median across all 30-second epochs of that night.

Band power was analysed in absolute and relative form. The absolute form retains the estimated power (V²). For the electrode-level relative form, the per-night value of a band was its median absolute power divided by the sum of the five bands' median absolute powers at the same electrode; the five bands are contiguous and together span 0.5–30 Hz; the five relative values of a channel-night sum to one. (In the source-space pipeline, the fraction is formed per epoch before the nightly median; at the electrode level the nightly medians were normalised directly.) Both forms are reported.

**State-conditioned topographies.** The band-power tensor described above was also analysed one state at a time. Two partitions of the same epochs were used: the five YASA stages and the five k-means clusters. For each night and each state, the epochs assigned to that state were retained, each epoch's band powers at each of the 226 retained electrodes (§2.12) were converted to fractions of that epoch's five-band total, and these epoch-level relative maps were averaged across epochs to give one 226-electrode × 5-band map per state and night. A state–night cell entered the analysis only if it contained at least ten 30-second epochs (5 min); cells below this threshold were treated as missing. These maps are normalised epoch by epoch, whereas the electrode-level relative form described above normalises nightly median absolute powers after averaging. In the topographic figures, the 30 excluded electrodes are omitted from interpolation and marked in grey.

For each state and band, the per-night maps were correlated pairwise across the 226 retained electrodes using Spearman's rank correlation, and the mean correlation over all night pairs was taken as the summary. The state-averaged summary for each band was computed on the nights common to all five states: the five state-specific correlation matrices were formed on that common set and averaged, giving one value per band and partition.

## 2.13 Phase–Amplitude Coupling between Slow and Spindle Bands

The temporal coupling between slow waves and spindles was quantified with the modulation index (MI) of Tort et al. [24], using the lateral temporal–facial EMG-corrected, average-referenced data and the 226 retained electrodes of §2.12 (87 nights; Nathalie-3 excluded as in all whole-brain analyses).

For each channel, the delta band (0.5–4 Hz) was extracted as the phase-giving signal and the sigma band (12–16 Hz) as the amplitude-giving signal, using fourth-order Butterworth filters applied zero-phase. Filtering and the Hilbert transform were performed on 50-epoch blocks (25 min) flanked by 10 epochs (5 min) of cleaned signal on each side (reflection padding at the night edges), and the central 50 epochs were retained, so that epoch-level phase and amplitude were not affected by block edges. Analytic signals yielded instantaneous delta phase φ(t) and sigma amplitude A(t).

MI was computed within each 30-second epoch. Phase was binned into 18 bins of 20° each; the mean sigma amplitude was computed for each bin and normalised to a probability distribution P(j) over bins; and MI was defined as

MI = (log N − H)/log N, where

H = −Σ_{j=1}^{N} P(j) log P(j) and N = 18,

so that MI = 0 indicates a uniform (uncoupled) distribution of amplitude across delta phase. Per-channel values were summarised by the median across epochs. The whole-night value used all 30-second epochs of a night; stage-stratified values used the epochs assigned by YASA (Wake, N1, N2, N3, REM; NREM = N1–N3), requiring at least ten 30-second epochs (5 min) in a stage–night cell, as in the state-conditioned analyses. Cells below this threshold were treated as missing; 85–87 nights contributed per stage.

**Controls.** A positive control was generated as a synthetic signal combining a 1 Hz slow oscillation with a 14 Hz oscillation whose amplitude was modulated at 1 Hz (modulation depth 0.9), s(t) = sin(2π·1·t) + 0.3·sin(2π·14·t)[1 + 0.9·sin(2π·1·t)], and processed through the identical filtering, Hilbert-transform and binning chain; its median MI was 0.078. For the negative control, sigma amplitude was circularly shifted within each epoch by 8 random lags drawn uniformly from 3–27 s (300–2,700 samples at 100 Hz), with lags redrawn for each epoch; the mean surrogate MI was recorded per epoch and channel. The paired excess MI was defined as observed MI minus surrogate MI, and its significance across nights was assessed with a two-sided Wilcoxon signed-rank test on the per-night median across electrodes of the paired excess.

## 2.14 Hemispheric Asymmetry and Antero-Posterior Gradient

Two spatial descriptors were derived from the epoch-resolved band-power tensor described above.

Hemispheric asymmetry. Left-hemisphere channels (x < 0 in the verified montage coordinates) were paired with the nearest mirrored right-hemisphere channel (mirror position (−x, y, z)), accepting pairs within 3 cm; this yielded 122 homologous pairs. For each pair and each band, a laterality index was computed from the epoch-median power as

LI = (L − R)/(L + R),

with positive values indicating leftward dominance. Its cross-night dispersion is reported as a standard deviation.

Antero-posterior gradient. Using the y coordinate of the verified montage (positive anterior, confirmed against the known Fz position of E21), the anterior-most and posterior-most quartiles of channels (64 electrodes each) were selected, and the gradient was defined per band, per night, as the ratio of mean power in the anterior quartile to mean power in the posterior quartile. A value above 1 indicates anterior predominance.

## 2.15 Source-Space Analysis

To move from sensor space to the cortical generators of the sleep oscillations, each night was subjected to distributed source reconstruction.

Forward model. A cortical surface source space was defined on the fsaverage template brain [25] using an octahedral grid at subdivision level 5, which yields 2,052 sources at an average spacing of about 8–10 mm. The volume conductor was modelled with a three-layer boundary-element model, with conductivities of 0.3, 0.006 and 0.3 S/m for scalp, skull and brain [26]. Electrode positions were aligned to the template using an affine head-to-MRI transform estimated from the fiducial landmarks. The forward solution was computed once and stored for reuse.

Inverse solution. Thirty EMG-heavy electrodes identified before correction (median relative beta > 0.016; §2.12) were removed, and an average reference was computed across the remaining 226 electrodes. The average reference was represented as a projection and applied at analysis time. The forward solution was built for the same 226 electrodes with the same projection. Data were then segmented into 30-second epochs, and every tenth epoch was submitted to the inverse operator (approximately 107 epochs per night, or about 53 min of data). The spectral estimate for each selected epoch used the full 30-second segment.

Source estimation and ROI summarisation. Current density was estimated with dynamic statistical parametric mapping (dSPM) [27], with each source loosely constrained to the cortical surface (loose orientation 0.2) and its normal component retained. Source time courses were sign-aligned within each region before averaging (mean-flip aggregation). Time courses were extracted for the 68 cortical regions of the Desikan–Killiany atlas [28]. For each epoch and region, band power was computed by Welch's method with 4-second windows in five bands (delta 0.5–4 Hz, theta 4–8 Hz, alpha 8–12 Hz, sigma 12–16 Hz, beta 16–30 Hz). Band power was expressed both in absolute terms and as a fraction of the sum of the five bands in the same region. Epoch-level values were summarized per region by the median.

Each night thus yielded two 68-region × 5-band matrices: an absolute matrix that retains both regional power and its spatial distribution, and a relative matrix that depends only on spectral shape. Both are reported.

## 2.16 Cross-Night Heterogeneity of Sleep Metrics

Cross-night heterogeneity was quantified at three levels: the dispersion of the whole-brain markers across the 87 whole-brain nights (at the scalp-electrode and source-ROI levels), the spatial reproducibility of the source-space ROI power matrices, and the dependence of sleep-metric and cluster-composition estimates on the number of nights averaged.

**Dispersion.** Cross-night dispersion was quantified with the coefficient of variation (CV) defined in §2.4. For scalp markers, CVs were computed at each of the 226 retained electrodes (following exclusion of the 30 EMG-heavy electrodes, §2.12) and summarised by their median and maximum over electrodes. For source-space ROI markers, CVs were computed at each of the 68 regions and summarised in the same way. Both absolute and relative power forms were subjected to the same statistic.

**Spatial reproducibility.** Spatial reproducibility was evaluated for the two source-space ROI matrices only (68 Desikan–Killiany regions × 5 bands): relative and absolute source band power. For each matrix, the per-night maps were flattened into vectors and correlated pairwise across all 3,741 pairs of nights, with the mean Pearson correlation taken as the summary. Two variants were computed: (i) the relative spectral profile of each region (relative source power) and (ii) the absolute source-power map (unnormalised absolute source power).

**Dependence on the number of nights.** To describe how the estimate of each sleep metric behaves as recording nights accumulate, a deterministic sliding-window analysis was used. For each metric m, let x₁, x₂, …, x_N be the per-night values in chronological order. For every k from 2 to N, the coefficient of variation CV(k) = |SD/mean| (sample SD, ddof = 1) was computed within each consecutive window of k nights and averaged over all N − k + 1 windows, giving a trajectory of expected dispersion as a function of the number of nights averaged. In addition, the relative deviation of the cumulative mean over the first k nights from the full-sample mean, |μ(k) − μ(N)|/|μ(N)|, was recorded for the cumulative-mean summary. No convergence threshold was imposed; the full trajectory was retained.

The analysis was applied to twelve metrics: total sleep time and the five stage proportions (Wake, N1, N2, N3 and REM), together with the counts of six characteristic-wave classes (spindle, K-complex, slow wave, sawtooth, vertex sharp and arousal). The same sliding-window CV was applied to the per-night composition of the five k-means clusters described above, using the 88-night clustering set (n = 78,766 epochs): for each night, the number of epochs assigned to each cluster and that number as a percentage of the night's epochs were computed, and CV(k) was evaluated over all 88 − k + 1 consecutive windows for each of the five clusters in both forms, giving ten trajectories.

## 2.17 Residual-EMG Sensitivity Analyses

Two analyses tested whether the cross-night instability of beta activity depended on sleep state or on residual myogenic burden.

**Stage-stratified beta variability and spatial pattern.** Using the EMG-corrected PSD tensor and the 226 retained electrodes (§2.12), each 30-second epoch was assigned to its YASA stage; stage–night cells with fewer than ten epochs were treated as missing, as above. Within each state and night, the median absolute power of each band across the state's epochs was computed per electrode, and relative beta was formed as the beta median divided by the sum of the five band medians. Cross-night CV was then computed per electrode across nights with a valid cell (85–87 nights per stage), and summarised by the median and maximum across the 226 electrodes. State-conditioned relative beta maps were constructed as in §2.12 (epoch-level relative power averaged across epochs within each state–night), and their spatial reproducibility was quantified by the mean pairwise Spearman correlation across electrodes over nights; for comparability with the five-state average of §2.12, per-state correlations were also computed on the 83 nights common to all five states.

**Direct EMG-band measure.** Because the raw recordings were acquired at 250 Hz (Nyquist 125 Hz) with full bandwidth, EMG-band power was extracted directly from the raw `.mff` signals rather than estimated with a proxy. The 30–45 Hz band, which lies above the beta range and is dominated by scalp muscle activity [42–45], was computed per 30-second epoch at the 32 lateral temporal–facial electrodes used to define the EMG correction (§2.12). Raw `signal1.bin` blocks were parsed directly; for each block only the left (E48–E75) and right (E177–E212) lateral channel clusters were read; epochs of 7,500 samples (30 s at 250 Hz) were aligned to the preprocessed epoch grid, including the concatenated segments of Nathalie-27, -34 and -95. For each epoch and lead, spectral power in 30–45 Hz was estimated with Welch's method (4-s Hann windows, 50% overlap, linear detrend) and the epoch's EMG-band value was the median across the 32 leads. Sensitivity metrics used the same spectra integrated over 30–40 and 40–45 Hz, and raw (uncleaned) 16–30 Hz beta power at the same 32 leads. Per night, 30–45 Hz EMG power was summarised by the median across all epochs; per state it was the median across that state's epochs (≥10 epochs), as above. Because these values come from raw data before the 40-Hz low-pass and before the EMG regression, they are unaffected by EEG cleaning.

For each night, whole-night relative beta was computed per electrode from the median absolute band powers across all 30-second epochs (§2.12) and summarised across the 226 electrodes by its median, its across-electrode coefficient of variation, and its median absolute relative deviation from the 87-night electrode-wise median map; whole-night absolute beta was summarised by its median across electrodes. Associations between direct EMG-band power and beta metrics across the 87 nights were quantified with two-sided Spearman rank correlations, and per-electrode across-night Spearman correlations were computed for each of the 226 electrodes. The same night-level correlation between relative beta and EMG-band power was also computed within each YASA stage.

## 2.18 Software and Reproducibility

Preprocessing, event detection, coupling analysis, source reconstruction and statistical summarisation were implemented in Python 3.11 using MNE-Python 1.12 [18], YASA 0.7.0 [17], SciPy 1.14, NumPy 1.26, scikit-learn, and PyTorch (CPU) for the SSSM network. Every analysis module exists in two synchronised forms: a script used for batch execution and a Jupyter notebook used for interactive inspection. A memory-guard layer (subprocess isolation between modules, plus per-night free-memory checks) was used. All detection decisions, including the per-night bad-channel audit records, are retained on disk.

***


 
