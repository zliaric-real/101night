# 2. Methods

## 2.1 Dataset

The present study analyzes the *101 Nights* dataset (Regard & Dumas, 2023; DOI: 10.5281/zenodo.7860588), a longitudinal single-subject sleep and dream study. Over 101 consecutive nights, dense-array electroencephalography (EEG) was recorded from a single participant (female, the first author N.R.) using a 256-channel EGI HydroCel Geodesic Sensor Net (Electrical Geodesics Inc., a division of Philips Healthcare, Eugene, OR, USA). In addition to continuous EEG, the dataset includes actimetry, infrared video recordings, computer-triggered auditory stimuli logs (word presentation with exact timestamps), and the participant's daily dream diary entries. The total raw data volume is approximately 952 GB. The project was launched on September 1, 2017, in Eugene, Oregon, USA.

Of the 101 recorded nights, 94 retained a complete raw signal file (`signal1.bin`) after download; the remaining seven nights were unavailable in the public archive. Two further nights (Nathalie-43 and Nathalie-45) proved unrecoverable during preprocessing, leaving **92 nights** with analysable high-density EEG (mean recording duration ± SD: 8.2 ± 1.0 h).

### 2.1.1 Electrode nomenclature and reference

The EGI HydroCel GSN 256 system does not map one-to-one onto the 10–20 system, and channel labels in this dataset therefore require explicit verification rather than assumption. Two independent lines of evidence were used.

*Hardware reference.* The amplifier's physical reference electrode is the **vertex (Cz position)**. This was established empirically: the channel labelled `VREF` (corresponding to sensor E257 in the manufacturer's `coordinates.xml`, positioned at x = 0.00, y = 0.00, z = 9.68 cm, the highest electrode in the net) was found to be **identically zero** across the entire recording (SD = 0.000 µV; peak-to-peak = 0.0 µV), which can only occur if it *is* the reference. All scalp channels are therefore expressed relative to the vertex.

*Channel identification.* Using the manufacturer-supplied digitized coordinates, the electrode at the vertex is E257 (= `VREF`); the scalp electrode closest to the vertex is **E81** (x = 0.00, y = −1.94, z = 9.46 cm, i.e. 1.9 cm posterior to the vertex), which also exhibits the *lowest* variance of all 256 scalp channels—consistent with its proximity to the reference point. **E21** (x = 0.00, y = +9.40, z = 4.66 cm) lies on the frontal midline and corresponds to **Fz**, not Cz (see Fig. S1). All channel-to-position assignments in this manuscript use the verified manufacturer coordinates rather than the MNE-Python standard `GSN-HydroCel-256` template, whose positions are a rescaled version of the same net.

> **Note.** An earlier draft of this manuscript described E21 as "approximating Cz" and used E67 as the EOG channel. Both statements are incorrect and have been corrected: E21 is Fz, and the ocular channel used throughout is **E248** (x = −6.74, y = +5.99, z = −5.83 cm; lower orbital rim, left eye), which was validated by its characteristic electro-oculographic waveform.

## 2.2 EEG Acquisition and Preprocessing

EEG data were stored in the EGI native `.mff` format. For each night, the sampling rate and channel count were determined from the recording metadata (`sensorLayout.xml` and `info1.xml`). Raw signals were loaded via the MNE-Python `read_raw_egi` function (Gramfort et al., 2013) with `preload=False`, because fully loading a whole night of 256-channel data at the native sampling rate exceeds available memory (≈15.5 GB).

The following preprocessing sequence was applied to every night:

1. **Channel selection.** Only the 256 scalp electrodes present in the manufacturer montage were retained; the four non-scalp channels (`VREF`, `DIN1`, `VBeg`, `VEnd`) were discarded. The montage was then attached with `set_montage(GSN-HydroCel-256)`.
2. **Resampling.** Data were down-sampled from the native 250 Hz to **100 Hz** using a polyphase resampler (`resample_poly`, up = 2, down = 5), applied in 5-minute blocks and concatenated, so that the full night is never held in memory at the native rate.
3. **Bad-channel detection** (Section 2.3), performed on a 1–45 Hz copy of the resampled data so that slow drifts do not bias the statistics.
4. **Band-pass filtering** between **0.1 and 40 Hz** using a zero-phase finite impulse response (FIR) filter (`firwin` design). A 0.1 Hz high-pass was retained because it matches the spectral range used by the deep-learning event detector (Section 2.5); for the event detectors that are sensitive to residual low-frequency power, an additional 0.5–35 Hz band-pass was applied locally (Section 2.14).
5. **Interpolation** of the channels flagged in step 3, using spherical spline interpolation (Perrin et al., 1989).
6. **No re-referencing**, preserving the vertex hardware reference for all scalp-level analyses. For topographic mapping and for source reconstruction, an average reference was instead applied at the point of use, as described in Sections 2.13 and 2.17. Note that the average reference is not merely preferable but *required* for EEG source modelling in MNE-Python, which enforces an average-reference projector during inverse computation (see Section 2.17).

All preprocessing was implemented in MNE-Python 1.12 (Gramfort et al., 2013) and the processed nights were cached as float32 `.fif` files to avoid repeated computation.

## 2.3 Conservative Bad-Channel Detection

Because artefact-contaminated channels inflate apparent cross-night variability, a *conservative* bad-channel detector was developed with the explicit design goal of minimising false positives (i.e. of never discarding a valid electrode). The procedure is related in spirit to the PREP pipeline (Bigdely-Shamlo et al., 2015) but adapted to the present dataset, whose reference scheme produces a characteristic and easily mislabelled pattern.

For each night, three statistics were computed per channel:

- **Amplitude.** The median across 5-second windows of the within-window variance, expressed as a robust z-score of log₁₀ variance (median/MAD based, with the MAD scaled by 1.4826).
- **Neighbour similarity.** Pearson's *r* between the channel and the median of its six nearest spatial neighbours (Euclidean distance in the montage coordinate frame), computed within each 5-second window; the median *r* across windows was retained.
- **Flatness.** The ratio of the channel's median variance to the median over all channels.

A channel was flagged only if it satisfied at least one *strong* criterion: (i) near-flat, i.e. median variance < 10⁻⁴ × the across-channel median; (ii) robust *z* of log₁₀ variance > +6 (one-sided); or (iii) median neighbour correlation < 0.30 **while its variance was at or above the across-channel median**.

Two design choices warrant explicit justification, because both were empirically necessary:

- **The variance criterion is deliberately one-sided.** Across the 92 nights, the channels with the *lowest* variance were consistently E45, E132, E81, E186 and E9—all vertex-adjacent electrodes. Because the vertex is the hardware reference, channels near it are legitimately attenuated, and a two-sided criterion would systematically mislabel them as defective.
- **The low-correlation criterion is gated on variance.** Low-amplitude channels necessarily have a lower signal-to-noise ratio and therefore a lower correlation with their neighbours, irrespective of data quality. Without the variance gate, a 2-hour screening pass over all 92 nights produced 15 flags, of which 14 were vertex-adjacent false positives; with the gate, the count fell to 4 (and to **3 genuine flags** under whole-night statistics).

The number of interpolated channels was additionally capped at 13 per night (5% of 256) to bound the influence of any single detection step. Applying the finalised procedure to all 92 nights flagged only **Nathalie-3**, where three channels (E132, E186, E196) were found to be near-flat (variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation < 0.15) and were interpolated. A per-night audit record containing all detection statistics was written to disk for every night, so that each decision is traceable.

## 2.4 Automated Sleep Staging

Sleep stages were classified using **YASA** (Yet Another Spindle Algorithm, version 0.7.0; Vallat & Walker, 2021), an open-source Python package for automated sleep scoring. The `SleepStaging` class was applied with its default pre-trained LightGBM classifier, using EEG channel E21 (Fz) and the ocular channel E248 as inputs. The classifier outputs five sleep stages per 30-second epoch following the American Academy of Sleep Medicine (AASM) criteria: Wake (W), N1, N2, N3, and REM (R) (Iber et al., 2007).

Because the overnight recordings invariably began before sleep onset, a sleep-onset detection procedure was applied: the first epoch at which six consecutive non-Wake epochs occurred was defined as sleep onset, and all preceding epochs were trimmed. This 3-minute (6 × 30 s) criterion was chosen empirically to exclude pre-sleep preparation periods while retaining all sleep architecture. Nights recorded across multiple `.mff` segments (due to recording interruptions) were stitched chronologically; temporal gaps between segments were filled as Wake epochs prior to sleep-onset trimming.

## 2.5 Feature Wave Detection with SSSM

Discrete sleep microstructural events (feature waves) were detected using **SSSM** (Sleep Spindle / Slow-wave / K-complex / Sawtooth / Vertex Sharp / Background / Arousal), a convolutional neural network implemented in PyTorch that classifies every time point into one of seven categories: Background, Spindle, Slow wave, K-complex, Sawtooth, Vertex sharp, and Arousal.

For wave detection, the filtered EEG signal was resampled to 100 Hz and converted to microvolts. The model processed the data using sliding windows of 300 samples (3 s) with a step of 300 samples (i.e. non-overlapping), because the architecture does not internally batch and a whole night cannot be passed through the network in a single call. Processing was therefore performed in 1-hour blocks, with block boundaries aligned to the 300-sample window grid. Predictions were made independently for each of the 256 channels. Feature-wave counts per channel were obtained by counting the number of 3-second windows assigned to each class; note that this yields a *window count* rather than a merged event count, so a spindle spanning two adjacent windows contributes two counts.

[*Note: SSSM is currently at the preprint stage; a formal citation will be added upon publication.*]

## 2.6 Aperiodic (1/f) Component Analysis

The aperiodic component of the EEG power spectrum was estimated using the **IRASA** (Irregular Resampling Auto-Spectral Analysis) method as implemented in YASA (`yasa.irasa`). For each 30-second epoch (E21 channel), IRASA decomposes the power spectrum into its aperiodic and periodic components. The aperiodic slope (exponent beta) and intercept (offset) were extracted as epoch-level features.

## 2.7 Comprehensive Feature Extraction

A broad set of features was extracted from the EEG (E21) and ocular (E248) channels independently at the 30-second epoch level. The feature groups are summarized in Table 1.

**Table 1. Feature groups extracted per 30-second epoch.**

| Group | Description | Source | Approx. Features |
|-------|-------------|--------|------------------|
| **PSD band power** | Absolute power in five frequency bands (delta: 0.5–4, theta: 4–8, alpha: 8–13, beta: 13–30, gamma: 30–45 Hz) computed via Welch method (6 s windows); mean and SD per band | E21 | 10 |
| **Spectral entropy** | Entropy of the normalized power spectrum | E21 | 1 |
| **Aperiodic** | IRASA slope and intercept (see Section 2.6) | E21 | 2 |
| **Hjorth parameters** | Mobility and complexity | E21, E248 | 4 (2 × 2) |
| **Statistical** | Mean, variance, skewness, kurtosis, RMS, line length, zero-crossing rate | E21, E248 | 14 (7 × 2) |
| **Entropy** | Sample entropy, permutation entropy, approximate entropy (via `antropy`) | E21, E248 | 6 (3 × 2) |
| **Complexity / Fractal** | Lempel-Ziv complexity, Higuchi fractal dimension, detrended fluctuation analysis (DFA) | E21, E248 | 6 (3 × 2) |
| **catch22** | 22 canonical time-series features (via `pycatch22`) | E21, E248 | 44 (22 × 2) |
| **Wavelet** | Mean power in 5 frequency bands from discrete wavelet decomposition | E21, E248 | 10 (5 × 2) |
| **RQA** | Recurrence quantification analysis: recurrence rate (RR), determinism (DET), laminarity (LAM), max/mean diagonal line length (L_max, L_mean), trapping time (TT), entropy (ENTR) | E21, E248 | 14 (7 × 2) |
| **Advanced spectral** | Spectral centroid, spread, skewness, kurtosis, SEF50/90/95, theta/beta ratio, delta/alpha ratio, alpha/beta ratio | E21, E248 | 20 (10 × 2) |
| **Autocorrelation** | ACF zero-crossing, first minimum, decay rate, lag-1, lag-10 | E21, E248 | 10 (5 × 2) |
| **tsfresh** | Comprehensive time-series feature library; all available features computed without pre-filtering (~770 per channel) | E21, E248 | ~1,540 |
| **SSSM waves** | Counts of 7 feature wave types per epoch (see Section 2.5) | E21 | 7 |

In total, approximately 1,688 features were extracted per 30-second epoch, spanning frequency-domain, time-domain, complexity, entropy, fractal, recurrence, and microstructural event domains.

## 2.8 Preprocessing Pipeline for Unsupervised Clustering

Prior to clustering, a six-step preprocessing pipeline was applied to the epoch-level feature matrix:

**Step 1 — Data cleaning.** Features with more than 50% missing values across epochs were removed. Epochs containing any remaining missing values were subsequently dropped.

**Step 2 — Log transformation.** Power-domain features (prefixed `psd_`, `wavelet_`, `adv_`) were log-transformed (x = log(max(x, epsilon)), where epsilon is the minimum non-zero absolute value in the column) to reduce the skewness inherent in power distributions.

**Step 3 — Zero-variance removal.** Features with standard deviation below 10⁻¹⁰ were removed.

**Step 4 — High-correlation removal.** Pairwise Pearson correlations were computed on a random subsample of 5,000 epochs (for computational efficiency). Feature pairs with |r| > 0.95 were identified, and one feature from each pair was dropped iteratively.

**Step 5 — Stage-discriminative feature selection.** To ensure that selected features capture differences across sleep stages rather than noise, ANOVA F-tests (p < 0.001) were performed on eight stage-pair contrasts: (W, REM), (W, N1), (N1, N2), (N2, N3), (N3, REM), (W, N2), (N1, N3), and (N2, REM). For each contrast, the top 20 features ranked by F-score were retained. The union of features selected across all contrasts formed the final feature set.

**Step 6 — Group-wise standardization and L2 normalization.** Features were grouped by their origin (feature type × channel), and each group was independently standardized to zero mean and unit variance using `StandardScaler`. The 15 feature groups were: `adv_eeg`, `adv_eog`, `sssm`, `psd`, `catch22_eeg`, `catch22_eog`, `rqa_eeg`, `rqa_eog`, `stat_eeg`, `stat_eog`, `wavelet_eeg`, `wavelet_eog`, `tsfresh_eeg`, `tsfresh_eog`, and a catch-all `other` group. After group-wise scaling, the full feature vector was L2-normalized to unit norm per epoch.

## 2.9 Optimal Cluster Number Determination (Elbow Method)

To determine the optimal number of clusters, both the elbow method and silhouette analysis were employed. K-means clustering (scikit-learn, `n_init=30`, `max_iter=300`) was performed on a random subsample of 15,000 epochs for k in {2, 3, ..., 15}. For each k, the within-cluster sum of squares (inertia) and the mean silhouette score were recorded. The elbow point was identified as the k at which the rate of inertia decline showed the largest deceleration. The optimal k from silhouette analysis was taken as the k with the maximum silhouette score. Given the five-stage structure of AASM sleep scoring, k=5 was also evaluated as a theoretically motivated choice.

## 2.10 K-Means Clustering

Based on the elbow and silhouette analyses, K-means clustering was performed with k=5 clusters. To prevent the over-representation of dominant sleep stages (N2, which accounts for approximately 50% of sleep time) from biasing the clustering solution, **balanced sampling** was applied: an equal number of epochs was randomly drawn from each of the five YASA-defined sleep stages (using the stage with the minimum epoch count as the per-class limit), yielding a balanced dataset.

K-means (`n_init=50`, `max_iter=500`, `random_state=42`) was fit on the balanced sample. Cluster quality was evaluated using:

- **Adjusted Rand Index (ARI)** between the cluster labels and YASA-predicted sleep stages, to quantify agreement with the established AASM staging framework.
- **Normalized Mutual Information (NMI)** as a complementary information-theoretic measure.
- **Hungarian algorithm** (linear sum assignment) to find the optimal one-to-one mapping between clusters and AASM stages, from which per-stage assignment accuracy was computed.

## 2.11 Cross-Night Coefficient of Variation (CV) Convergence Analysis

To assess the stability of sleep metrics across nights and to estimate the minimum number of recording nights required for reliable characterization of an individual sleep phenotype, a bootstrap-based coefficient of variation (CV) convergence analysis was performed.

For each sleep metric (including total duration, stage proportions and durations, key stage transition counts, and feature wave counts), the CV (σ / μ) was computed from random subsamples of nights drawn without replacement. For each subsample size N in {2, 3, ..., N_total}, where N_total is the total number of valid nights, 50 bootstrap resamples were drawn. The mean CV and its standard error of the mean (SEM) were recorded for each N. Convergence was visualized by plotting mean CV ± 1.96 × SEM against N, with stability defined as the N at which the CV curve flattened (i.e. additional nights produced negligible reduction in CV).

This analysis was applied to five metric groups: (1) sleep duration and efficiency, (2) stage proportions (%), (3) stage durations (minutes), (4) key stage transitions, and (5) feature wave counts.

---

# Part II — Whole-Brain and Source-Space Heterogeneity Analysis

Sections 2.12–2.18 describe the analysis pipeline developed to address Objective 4 (Introduction): the quantification of cross-night heterogeneity in the *spatially resolved* sleep EEG phenotype, using all 256 channels and source-space reconstruction. Unless stated otherwise, all operations are applied independently to each of the 92 analysable nights, with the per-night results then compared across nights.

## 2.12 Analysis Overview and Segmentation

Every analysis in Part II operates on the preprocessed 256-channel 100 Hz signals (Section 2.2) segmented into contiguous **30-second epochs**, matching the AASM scoring window (Iber et al., 2007). Because the record begins before sleep onset, epochs were analysed without stage selection: all sleep and wake epochs were retained. This was a deliberate choice. Stage-conditioned averaging would have required reliance on automated staging, and although YASA's classifier performed normally on this dataset, staging has itself been shown to vary across nights; retaining the full recording ensures that the heterogeneity measured here reflects the sleep record as a whole rather than the stability of a stager. Wherever a 30-second summary value was required, the **median across epochs** was used in preference to the mean, so that brief movement artefacts do not dominate the per-night estimate.

Each night yielded one result file per analysis module, and all modules for a given night were subsequently merged into a single per-night record (Section 2.19) so that intermediate outputs remain available for reanalysis.

## 2.13 Whole-Brain Spectral Power Topography

For the topographic analysis an **average reference** was applied to the cached data, because a vertex-referenced montage renders the power at the vertex itself identically zero and thereby distorts scalp maps.

Power spectral density was estimated for each 30-second epoch and each of the 256 channels using Welch's method with a single 30-second segment (`nperseg` = 3000 samples at 100 Hz, no overlap, linear detrending), giving a frequency resolution of 0.033 Hz. Five canonical bands were integrated by the trapezoidal rule: delta (0.5–4.5 Hz), theta (4.5–8 Hz), alpha (8–12 Hz), sigma (12–16 Hz), and beta (16–30 Hz). The result is a per-epoch tensor of shape (n_epochs × 5 bands × 256 channels).

Two of the eight target markers derive directly from this tensor: **slow-wave activity (SWA)**, taken as delta-band power, and **spindle expression measured spectrally**, taken as sigma-band power.

## 2.14 Whole-Brain Spindle and Slow-Wave Event Detection

Because spindle expression can be quantified in fundamentally different ways, and because automated detectors disagree substantially (Warby et al., 2014), two independent event detectors were applied in parallel to every channel of every night, and both are reported.

**(a) YASA.** YASA's `spindles_detect` and `sw_detect` functions (Vallat & Walker, 2021) were applied per channel. The spindle detector implements complex demodulation with individualized amplitude normalisation, an approach validated against both expert and crowd-sourced raters (Ray et al., 2015). Critically, an additional 0.5–35 Hz band-pass was applied before detection. A high-pass cut-off of at least 0.5 Hz is required: with a 0.1 Hz cut-off, residual low-frequency power dominates YASA's relative-power normalisation and the spindle detector fails almost completely (a 10-fold difference in detections was observed between the two settings in a preliminary test; see Section 4). A 60 Hz notch filter was *not* required, because the 0.5–35 Hz band-pass already attenuates mains interference, and adding a notch filter left the detection counts numerically identical. Detections were performed on the full night rather than epoch-by-epoch, so that the adaptive amplitude thresholds operate on stable statistics.

**(b) SSSM.** As described in Section 2.5, applied here to all 256 channels rather than to E21 alone.

The two detectors serve complementary roles. YASA implements an established, threshold-based algorithm whose behaviour is well characterised against expert scoring (Warby et al., 2014), while SSSM is a data-driven detector that additionally yields slow waves, K-complexes and arousals. Spindle *density* (detections per minute) was computed per channel for both detectors, and the agreement between the two is reported in Section 3.

## 2.15 Slow Wave–Spindle Phase–Amplitude Coupling

The temporal coupling between slow waves and spindles was quantified with the modulation index (MI) of Tort et al. (2010). For each channel, the delta band (0.5–4 Hz) was extracted as the phase-giving signal and the sigma band (12–16 Hz) as the amplitude-giving signal, using fourth-order Butterworth filters applied zero-phase (`filtfilt`). Analytic signals were obtained via the Hilbert transform, yielding instantaneous delta phase φ(t) and sigma amplitude A(t).

The MI was computed within each 30-second epoch. Phase was binned into 18 bins of 20° each; the mean sigma amplitude was computed for each bin and normalised to a probability distribution P(j) over bins; and MI was defined as

  MI = (log N − H) / log N,  where H = −Σⱼ P(j) log P(j) and N = 18,

so that MI = 0 indicates a uniform (uncoupled) distribution of amplitude across delta phase. Epoch-level MI values were summarised per channel by their median, providing a whole-brain map of slow-wave/spindle coupling for each night.

## 2.16 Hemispheric Asymmetry and Antero-Posterior Gradient

Two spatial descriptors were derived from the epoch-resolved band-power tensor of Section 2.13.

**Hemispheric asymmetry.** Left-hemisphere channels (x < 0 in the verified montage coordinates) were paired with the nearest mirrored right-hemisphere channel (mirror position (−x, y, z)), accepting pairs within 3 cm; this yielded 122 homologous pairs. For each pair and each band, a laterality index was computed from the epoch-median power as

  LI = (L − R) / (L + R),

with positive values indicating leftward dominance. Because LI is signed, its cross-night dispersion is reported as a standard deviation rather than a coefficient of variation, which would be undefined for a quantity whose mean may approach zero.

**Antero-posterior gradient.** Using the y coordinate of the verified montage (positive anterior, confirmed against the known Fz position of E21), the anterior-most 25% and posterior-most 25% of channels were selected, and the gradient was defined per band as the ratio of mean anterior to mean posterior power. A value above 1 indicates anterior predominance—the pattern expected for slow waves (Massimini et al., 2004).

## 2.17 Source-Space Analysis

To move from sensor space to the cortical generators of the sleep oscillations, each night was subjected to distributed source reconstruction.

**Forward model.** A cortical surface source space was defined on the **fsaverage** template brain (Fischl et al., 1999) with `oct5` spacing (2,052 sources), and a three-layer boundary-element model (BEM; conductivities 0.3 / 0.006 / 0.3 S·m⁻¹; Hämäläinen & Sarvas, 1989) was used for the volume conductor. The electrode positions were aligned to the template using an affine head-to-MRI transform estimated from the fiducial landmarks. Because the forward solution is identical across nights, it was computed once and stored for reuse.

**Inverse solution.** Prior to epoching, an average reference was declared on the data via an SSP projector (`set_eeg_reference('average', projection=True)`). This is mandatory rather than optional: MNE-Python refuses to compute an EEG inverse operator without an average-reference projector. The forward solution was computed from information carrying the same projector, ensuring consistency between the two. Data were band-pass filtered at 0.5–40 Hz, epoched into 30-second segments, and every tenth epoch was retained for inversion (`stride` = 10), yielding ≈107 epochs per night. A diagonal ad-hoc noise covariance was used, and the inverse operator was constructed with `loose = 0.2`, `depth = 0.8` and regularisation λ² = 0.25.

**Source estimation and ROI summarisation.** Current density was estimated with **dSPM** (Dale et al., 2000), retaining the component normal to the cortical surface. Time courses were then extracted for the 68 cortical regions of the **Desikan–Killiany** atlas (Desikan et al., 2006) using the `mean_flip` aggregation mode, which respects the sign convention of the surface normals. For each epoch and region, band power was computed by Welch's method (4-second windows) in the five bands of Section 2.13, together with the total 0.5–40 Hz power; band power was expressed **both** as an absolute value and as a **relative** value (band power divided by total power in the same region). Epoch-level values were summarised per region by their median.

This produced, for every night, two complementary 68 × 5 matrices: `roi_rel` (the relative spectral profile of each region) and `roi_abs` (the absolute power of each region). Both are reported, because they answer different questions: `roi_abs` reflects the spatial distribution of total oscillatory power, whereas `roi_rel` is insensitive to overall amplitude and captures the regional spectral *shape*.

## 2.18 Quantification of Cross-Night Heterogeneity

Two complementary statistics were used to quantify within-subject heterogeneity across the 92 nights.

**(a) Coefficient of variation.** For every scalar marker at every spatial location (channel or region), the CV was computed across nights as σ / |μ|, with σ the sample standard deviation (ddof = 1). Because CV is undefined or unstable for quantities whose mean approaches zero, it was applied only to strictly positive markers; for the signed laterality index a standard deviation is reported instead (Section 2.16). Across 256 channels a small number of artefact-prone locations can produce extreme CV values, so the **median CV across spatial locations** is used as the summary statistic for each marker, with the maximum reported separately for completeness.

**(b) Spatial-pattern stability.** To ask whether the *spatial pattern* of a marker is reproducible within an individual—independently of its amplitude—the per-night spatial maps were flattened into vectors and correlated pairwise across all 4,186 pairs of nights, and the mean Pearson correlation was reported. Four variants were computed, differing in which aspect of the pattern is preserved:

- the per-region relative spectral profile (`roi_rel`, unnormalised);
- the absolute source-power map (`roi_abs`, unnormalised), which is influenced by overall night-to-night amplitude differences;
- the absolute source-power pattern after dividing, within each band, by that band's mean across regions, thereby removing global amplitude and isolating the spatial shape;
- the analogous band-wise-normalised relative map.

Comparing the first and second variants against the third and fourth separates "the map moved" from "the map became stronger or weaker", which is the central distinction this study aims to draw.

## 2.19 Per-Night Result Records

To preserve intermediate data and to make every result traceable, the outputs of all analysis modules for a given night were merged into a single file per night (`results_pkl/{night}_results.pkl`), containing the per-epoch spectral tensors, the event-detection label matrices, the coupling maps, the laterality and gradient results, the source-space matrices, the list of interpolated channels, and a record of every processing parameter used. Cross-night tables were then generated by aggregating these per-night records, so that no intermediate quantity is discarded at any stage.

---

## Software and Reproducibility

Preprocessing, event detection, coupling analysis, source reconstruction and statistical summarisation were implemented in Python 3.11 using MNE-Python 1.12 (Gramfort et al., 2013), YASA 0.7.0 (Vallat & Walker, 2021), SciPy 1.14, NumPy 1.26, scikit-learn, and PyTorch (CPU) for the SSSM network. Every analysis module exists in two synchronised forms: a script used for batch execution and a Jupyter notebook used for interactive inspection. A memory-guard layer (subprocess isolation between modules, plus per-night free-memory checks) was added because whole-night 256-channel processing approaches the available 32 GB of system memory. All detection decisions, including the per-night bad-channel audit records, are retained on disk.

---

## References (Methods)

Bigdely-Shamlo, N., Mullen, T., Kothe, C., Su, K.-M., & Robbins, K. A. (2015). The PREP pipeline: standardized preprocessing for large-scale EEG analysis. *Frontiers in Neuroinformatics*, 9, 16. https://doi.org/10.3389/fninf.2015.00016

Dale, A. M., Liu, A. K., Fischl, B. R., Buckner, R. L., Belliveau, J. W., Lewine, J. D., & Halgren, E. (2000). Dynamic statistical parametric mapping: combining fMRI and MEG for high-resolution imaging of cortical activity. *Neuron*, 26(1), 55–67. https://doi.org/10.1016/S0896-6273(00)81138-1

Desikan, R. S., Ségonne, F., Fischl, B., Quinn, B. T., Dickerson, B. C., Blacker, D., Buckner, R. L., Dale, A. M., Maguire, R. P., Hyman, B. T., Albert, M. S., & Killiany, R. J. (2006). An automated labeling system for subdividing the human cerebral cortex on MRI scans into gyral based regions of interest. *NeuroImage*, 31(3), 968–980. https://doi.org/10.1016/j.neuroimage.2006.01.021

Fischl, B., Sereno, M. I., Tootell, R. B. H., & Dale, A. M. (1999). High-resolution intersubject averaging and a coordinate system for the cortical surface. *Human Brain Mapping*, 8(4), 272–284. https://doi.org/10.1002/(SICI)1097-0193(1999)8:4<272::AID-HBM10>3.0.CO;2-4

Gramfort, A., Luessi, M., Larson, E., Engemann, D. A., Strohmeier, D., Brodbeck, C., Goj, R., Jas, M., Brooks, T., Parkkonen, L., & Hämäläinen, M. (2013). MEG and EEG data analysis with MNE-Python. *Frontiers in Neuroscience*, 7, 267. https://doi.org/10.3389/fnins.2013.00267

Hämäläinen, M. S., & Sarvas, J. (1989). Realistic conductivity geometry model of the human head for interpretation of neuromagnetic data. *IEEE Transactions on Biomedical Engineering*, 36(2), 165–171. https://doi.org/10.1109/10.16463

Iber, C., Ancoli-Israel, S., Chesson, A., & Quan, S. F. (2007). *The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications*. American Academy of Sleep Medicine.

Massimini, M., Huber, R., Ferrarelli, F., Hill, S., & Tononi, G. (2004). The sleep slow oscillation as a traveling wave. *Journal of Neuroscience*, 24(31), 6862–6870. https://doi.org/10.1523/JNEUROSCI.1318-04.2004

Perrin, F., Pernier, J., Bertrand, O., & Echallier, J. F. (1989). Spherical splines for scalp potential and current density mapping. *Electroencephalography and Clinical Neurophysiology*, 72(2), 184–187. https://doi.org/10.1016/0013-4694(89)90180-6

Regard, N., & Dumas, G. (2023). *101 Nights — sleep and dream study* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7860588

Tort, A. B. L., Komorowski, R., Eichenbaum, H., & Kopell, N. (2010). Measuring phase-amplitude coupling between neuronal oscillations of different frequencies. *Journal of Neurophysiology*, 104(2), 1195–1210. https://doi.org/10.1152/jn.00106.2010

Vallat, R., & Walker, M. P. (2021). An open-source, high-performance tool for automated sleep staging. *eLife*, 10, e70092. https://doi.org/10.7554/eLife.70092

Ray, L. B., Sockeel, S., Soon, M., Deliens, G., Bobo, E., Rossion, B., & Peigneux, P. (2015). Expert and crowd-sourced validation of an individualized sleep spindle detection method employing complex demodulation and individualized normalization. *Frontiers in Human Neuroscience*, 9, 507. https://doi.org/10.3389/fnhum.2015.00507

Warby, S. C., Wendt, S. L., Welinder, P., Munk, E. G. S., Carrillo, O., Sorensen, H. B. D., Jennum, P., Peppard, P. E., Perona, P., Mignot, E., & Fernandez, N. F. (2014). Sleep-spindle detection: crowdsourcing and evaluating performance of experts, non-experts and automated methods. *Nature Methods*, 11(4), 385–392. https://doi.org/10.1038/nmeth.2855

---

## Supplementary / additional references cited in Part II

Cox, R., Schapiro, A. C., Manoach, D. S., & Stickgold, R. (2017). Individual differences in frequency and topography of slow and fast sleep spindles. *Frontiers in Human Neuroscience*, 11, 433. https://doi.org/10.3389/fnhum.2017.00433

Ferrara, M., De Gennaro, L., Curcio, G., Cristiani, R., Corvasce, C., & Bertini, M. (2002). Interhemispheric asymmetry of human sleep EEG in response to selective slow-wave sleep deprivation. *Behavioral Neuroscience*, 116(6), 976–981. https://doi.org/10.1037/0735-7044.116.6.976

Gumenyuk, V., Roth, T., Moran, J. E., Jefferson, C., Bowyer, S. M., & Drake, C. L. (2009). Cortical locations of maximal spindle activity: magnetoencephalography (MEG) study. *Journal of Sleep Research*, 18(2), 245–250. https://doi.org/10.1111/j.1365-2869.2008.00717.x

Klinzing, J. G., Mölle, M., Weber, F., Supp, G., Hipp, J. F., Engel, A. K., & Born, J. (2016). Spindle activity phase-locked to sleep slow oscillations. *NeuroImage*, 134, 607–616. https://doi.org/10.1016/j.neuroimage.2016.04.031

Mölle, M., Marshall, L., Gais, S., & Born, J. (2002). Grouping of spindle activity during slow oscillations in human non-rapid eye movement sleep. *Journal of Neuroscience*, 22(24), 10941–10947. https://doi.org/10.1523/JNEUROSCI.22-24-10941.2002

Murphy, M., Riedner, B. A., Huber, R., Massimini, M., Ferrarelli, F., & Tononi, G. (2009). Source modeling sleep slow waves. *Proceedings of the National Academy of Sciences*, 106(5), 1608–1613. https://doi.org/10.1073/pnas.0807933106

Pascual-Marqui, R. D., Lehmann, D., Koukkou, M., Kochi, K., Anderer, P., Saletu, B., Tanaka, H., Hirata, K., John, E. R., Prichep, L., Biscay-Lirio, R., & Kinoshita, T. (2011). Assessing interactions in the brain with exact low-resolution electromagnetic tomography. *Philosophical Transactions of the Royal Society A*, 369(1952), 3768–3784. https://doi.org/10.1098/rsta.2011.0081

Riedner, B. A., Vyazovskiy, V. V., Huber, R., Massimini, M., Esser, S., Murphy, M., & Tononi, G. (2007). Sleep homeostasis and cortical synchronization: III. A high-density EEG study of sleep slow waves in humans. *SLEEP*, 30(12), 1643–1657. https://doi.org/10.1093/sleep/30.12.1643

Urigüen, J. A., & Garcia-Zapirain, B. (2015). EEG artifact removal—state-of-the-art and guidelines. *Journal of Neural Engineering*, 12(3), 031001. https://doi.org/10.1088/1741-2560/12/3/031001

---

*Note: Software versions, ethics statement, and the SSSM citation will be added upon finalization.*
