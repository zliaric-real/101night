<!--
修订说明 (Methods, 按 Introduction 的标准)
1. 【事实更正】SSSM 类别顺序: 稿子原写 "Background, Spindle, Slow wave, K-complex, Sawtooth,
   Vertex sharp, Arousal"; 经核对 sssm.py 的 LABEL_LONG, 模型真实索引序为
   Spindle(0), K-complex(1), Slow wave(2), Sawtooth(3), Vertex Sharp(4), Background(5),
   Arousal(6)。顺序错位会导致复现者按错索引取标签, 已按模型定义更正并标明索引。
2. 【重写 §2.11】原稿描述 bootstrap 收敛法 (50 次重抽样 / mean CV ± 1.96·SEM / 估计
   "所需最少夜晚数")。该方案已被弃用, 现行方法为【累积窗口】法。且 "minimum number of
   recording nights required" 是可推广口径, 与 Introduction 的单被试收缩矛盾, 已一并改写。
3. 【数字更正】"92 nights" -> "92 records (88 independent nights)"; 独立性说明已加入。
4. 【移出稿件】§2.1.1 末尾的 "Note. An earlier draft of this manuscript described E21 as
   approximating Cz..." 是内部勘误语, 不应出现在投稿正文; 已移至本注释, 正文只保留结论。
5. 【新增披露】(a) 频段定义在 Part I 与 Part II 不一致 (Part I delta 0.5-4, Part II 0.5-4.5;
   Part II 内部 §2.13 与 §2.15 亦有差异); (b) 全头恒零断档未做剔除或校正。
6. 【修复两条未引用文献】Gumenyuk (2009) 原仅列于文献表未被引用 -> 引于 §2.14 (纺锤波
   空间分布, 支持逐通道定量); Urigüen & Garcia-Zapirain (2015) 同 -> 引于 §2.2 (伪迹处理
   边界的说明)。
7. 【结构】补 "Part I" 标题, 与 "Part II" 对称。
8. 【压缩】删去 §2.2 与 §2.17 关于平均参考的重复表述; 收紧各处赘语。
9. 全部参数值 (滤波/阈值/步长/正则化等) 原样保留, 未改动任何数值。
-->

<!--
v2 修订说明 (2026-10; 与 Results/Discussion v2 及现行代码对齐, 参数值一律未改)
1. 【★硬伤修复 §2.4】原写"六连非清醒 epoch(3 分钟)"为入睡判据 —— 与现行实现不符。
   正式口径为【十连非清醒 epoch(5 分钟)】, 且【终点 = 该记录最后一个非清醒 epoch】
   (晨醒同样切掉), 另加两条: "无符合起点者整夜纳入(保留失眠夜真实生理)" 与
   "多段记录按内部 recording_date 拼接、空白填清醒、只在最早片段内搜索起点"。
   这是 Methods 与 Results §3.2–3.6 / §3.13 之间的口径不一致, 已按代码与实际口径更正。
2. 【更正 §2.2】原写断档 epoch "retained in all analyses" —— 与 Part II 聚类线的实际
   做法矛盾(那里必须剔除全零/近零 epoch), 已限定为"除聚类外"并指向 §2.8。
3. 【待补】§3.12 的趋势份额与 §3.13 的"所需夜数"尚无对应 Methods 小节;
   需在 Part I 末尾补一小节(累积窗口 / 随机起点 / ±10% 判据 / 参照值定义),
   否则这些数字在方法上无出处。
4. 【待核】§2.1 的"94 个保留 raw 文件 / 7 个不可用"与单通道分析集(90 文件 → 86 夜)、
   正式全脑集(88 夜 → 87 夜)之间的对应关系未在 Methods 交代;
   另与其它记录中"9 个夜缺 signal1.bin"存在出入 —— 需先统一再写入正文。
-->

<!--
v5 修订说明 (2026-10-17; 仅改方法学表述与结构, 未改动任何已产出的数值)
1. 【★逻辑硬伤 §2.8 Step 5】原稿把"按 8 个 stage-pair 对比做 ANOVA 选特征"写成中性的特征筛选,
   未披露这一步使用了 YASA 参考分期标签。已补 Step 5 disclosure: 明确该步 label-dependent,
   并声明因此后续与同一标签的一致性不能当作样本外验证; 同时【规定】label-free 敏感性分析
   (方差排序 / |r|>0.95 去冗余 / 前 50 个主成分)。★该敏感性分析【尚未运行】, 正文已如实标注
   "has not yet been run", 属投稿前必补项 —— 不要在没有结果时把它写成已完成。★
2. 【★删除平衡采样 §2.10】原稿 "按 YASA 五类等量抽样 (min_count) 后再聚类" 被删除, 理由三条:
   (i) 重采样改变 P(x), 聚类解本身成为标签的函数, 不再是 unsupervised;
   (ii) 抹掉 N2 约占一半这一真实宏观结构;
   (iii) 双方都被压成近似均匀后, ARI/NMI 上升与"特征是否真的区分分期"无关。
   现改为全量拟合、不重采样, 与全脑线 (§2.20) 口径统一。
3. 【★口径降级 §2.10】单通道 k=5 线明确定位为 exploratory / in-sample, 不再承担"数据驱动有效"
   的举证责任; 评价只作描述性一致度 (agreement / Cohen's κ / recall-precision), 禁止称 accuracy。
4. 【★补全缺失节 §2.20】新增 "Whole-Brain Pattern Clustering (k = 4)" —— 论文正式聚类口径
   (256 导 × 5 频段 = 1,280 维, band-major, 逐导相对功率 + RobustScaler, 去全零 epoch,
   不分期 / 不等权, 84,264 epochs / 87 夜) 此前完全未写入 Methods。k 的四条独立证据
   (Kneedle+CLR-DB / bootstrap ARI 0.9956 / 跨夜分半 0.997 / Ward ARI 0.83) 一并补入。
   ★所有数值均取自 heterogeneity_formal/clusters/k4_model/ 的 model_recipe.json 与 README,
   未重新计算; 若日后重跑模型, 本节数字须同步更新。★
5. 【§2.9 重写】原节只描述肘部+轮廓并默认 k=5, 与正式口径 k=4 冲突。现按两个特征空间分别
   陈述 k 的确定, 并显式说明 k=5 在全脑空间被拒绝 (bootstrap 崩塌至 0.5506, Ward 0.48)。
6. 【§2.12 交叉引用】补一句指向 §2.20, 避免全脑聚类"无人认领"。
7. 【未改动】所有滤波/阈值/正则化/样本量等数值原样保留; 结果数字 (0.521 / κ=0.353 / 表4)
   未改动, 仅调整其方法学定位与措辞边界。
-->

# 2. Methods

## Part I — Staging, Microstructural Events and Feature-Based Analysis

## 2.1 Dataset

The present study analyses the *101 Nights* dataset (Regard & Dumas, 2023; DOI: 10.5281/zenodo.7860588), a longitudinal single-subject sleep and dream study. Over 101 consecutive nights, dense-array electroencephalography (EEG) was recorded from a single participant (female, the first author N.R.) using a 256-channel EGI HydroCel Geodesic Sensor Net (Electrical Geodesics Inc., a division of Philips Healthcare, Eugene, OR, USA). In addition to continuous EEG, the dataset includes actimetry, infrared video recordings, computer-triggered auditory stimulus logs, and daily dream diary entries. The total raw data volume is approximately 952 GB. The project was launched on September 1, 2017, in Eugene, Oregon, USA.

Of the 101 recorded nights, 94 retained a complete raw signal file (`signal1.bin`) after download; the remaining seven were unavailable in the public archive. Two further nights (Nathalie-43 and Nathalie-45) proved unrecoverable during preprocessing, leaving **92 analysable records** (mean recording duration ± SD: 8.2 ± 1.0 h). Three of these records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to **88 independent nights**. Where night-level statistics are reported, they are computed over records; the three repeated nights therefore carry double weight and are not independent observations.

### 2.1.1 Electrode nomenclature and reference

The EGI HydroCel GSN 256 system does not map one-to-one onto the 10–20 system, so channel labels in this dataset require explicit verification rather than assumption. Two independent lines of evidence were used.

*Hardware reference.* The amplifier's physical reference electrode is the **vertex (Cz position)**. This was established empirically: the channel labelled `VREF` (corresponding to sensor E257 in the manufacturer's `coordinates.xml`, positioned at x = 0.00, y = 0.00, z = 9.68 cm, the highest electrode in the net) was **identically zero** across the entire recording (SD = 0.000 µV; peak-to-peak = 0.0 µV), which can only occur if it *is* the reference. All scalp channels are therefore expressed relative to the vertex.

*Channel identification.* Using the manufacturer-supplied digitized coordinates, the electrode at the vertex is E257 (= `VREF`); the scalp electrode closest to the vertex is **E81** (x = 0.00, y = −1.94, z = 9.46 cm, i.e. 1.9 cm posterior to the vertex), which also exhibits the *lowest* variance of all 256 scalp channels, consistent with its proximity to the reference point. **E21** (x = 0.00, y = +9.40, z = 4.66 cm) lies on the frontal midline and corresponds to **Fz**, not Cz (see Fig. S1). All channel-to-position assignments in this manuscript use the verified manufacturer coordinates rather than the MNE-Python standard `GSN-HydroCel-256` template, whose positions are a rescaled version of the same net. The ocular channel used throughout is **E248** (x = −6.74, y = +5.99, z = −5.83 cm; lower orbital rim, left eye), validated by its characteristic electro-oculographic waveform.

## 2.2 EEG Acquisition and Preprocessing

EEG data were stored in the EGI native `.mff` format. For each night, the sampling rate and channel count were determined from the recording metadata (`sensorLayout.xml` and `info1.xml`). Raw signals were loaded via the MNE-Python `read_raw_egi` function (Gramfort et al., 2013) with `preload=False`, because fully loading a whole night of 256-channel data at the native sampling rate exceeds available memory (≈15.5 GB).

The following preprocessing sequence was applied to every night:

1. **Channel selection.** Only the 256 scalp electrodes present in the manufacturer montage were retained; the four non-scalp channels (`VREF`, `DIN1`, `VBeg`, `VEnd`) were discarded. The montage was then attached with `set_montage(GSN-HydroCel-256)`.
2. **Resampling.** Data were down-sampled from the native 250 Hz to **100 Hz** using a polyphase resampler (`resample_poly`, up = 2, down = 5), applied in 5-minute blocks and concatenated, so that the full night is never held in memory at the native rate.
3. **Bad-channel detection** (Section 2.3), performed on a 1–40 Hz copy of the resampled data so that slow drifts do not bias the statistics while the band remains aligned with the global analysis band-pass below.
4. **Band-pass filtering** between **0.1 and 40 Hz** using a zero-phase finite impulse response (FIR) filter (`firwin` design). A 0.1 Hz high-pass was retained because it matches the spectral range used by the deep-learning event detector (Section 2.5); for the event detectors that are sensitive to residual low-frequency power, an additional 0.5–35 Hz band-pass was applied locally (Section 2.14).
5. **Interpolation** of the channels flagged in step 3, using spherical spline interpolation (Perrin et al., 1989).
6. **No re-referencing**, preserving the vertex hardware reference for all scalp-level analyses. An average reference was applied at the point of use for topographic mapping and source reconstruction (Sections 2.13 and 2.17).

Corrections were limited to bad-channel interpolation and filtering. No independent-component or regression-based artefact removal was applied, so residual ocular and muscular artefact is retained in the signal; a full survey of EEG artefact-removal strategies is outside our scope (Urigüen & Garcia-Zapirain, 2015).

Preprocessing was implemented in MNE-Python 1.12 (Gramfort et al., 2013) and the processed nights were cached as float32 `.fif` files to avoid repeated computation. No correction was applied for the whole-montage dropouts described in Section 3.1, in which all channels fall simultaneously to zero; the affected epochs are retained in the spectral, cortical-gradient, source-space and cross-marker analyses reported here. The data-driven clustering of Part II is the one exception: epochs that are identically zero across the whole montage carry no spatial information and are therefore excluded there, together with epochs of near-zero amplitude (Section 2.8).

## 2.3 Conservative Bad-Channel Detection

Because artefact-contaminated channels inflate apparent cross-night variability, a *conservative* bad-channel detector was developed with the explicit design goal of minimising false positives (i.e. of never discarding a valid electrode). The procedure is related in spirit to the PREP pipeline (Bigdely-Shamlo et al., 2015) but adapted to the present dataset, whose reference scheme produces a characteristic and easily mislabelled pattern.

For each record, three statistics were computed per channel:

- **Amplitude.** The median across 5-second windows of the within-window variance, expressed as a robust z-score of log₁₀ variance (median/MAD based, with the MAD scaled by 1.4826).
- **Neighbour similarity.** Pearson's *r* between the channel and the median of its six nearest spatial neighbours (Euclidean distance in the montage coordinate frame), computed within each 5-second window; the median *r* across windows was retained.
- **Flatness.** The ratio of the channel's median variance to the median over all channels.

A channel was flagged only if it satisfied at least one *strong* criterion: (i) near-flat, i.e. median variance < 10⁻⁴ × the across-channel median; (ii) robust *z* of log₁₀ variance > +6 (one-sided); or (iii) median neighbour correlation < 0.30 **while its variance was at or above the across-channel median**.

Two design choices warrant explicit justification, because both were empirically necessary:

- **The variance criterion is deliberately one-sided.** Across the 92 records, the channels with the *lowest* variance were consistently E45, E132, E81, E186 and E9, all vertex-adjacent electrodes. Because the vertex is the hardware reference, channels near it are legitimately attenuated, and a two-sided criterion would systematically mislabel them as defective.
- **The low-correlation criterion is gated on variance.** Low-amplitude channels necessarily have a lower signal-to-noise ratio and therefore a lower correlation with their neighbours, irrespective of data quality. Without the variance gate, a 2-hour screening pass over all 92 records produced 15 flags, of which 14 were vertex-adjacent false positives; with the gate, the count fell to 4 (and to **3 genuine flags** under whole-night statistics).

The number of interpolated channels was additionally capped at 13 per night (5% of 256) to bound the influence of any single detection step. Applying the finalised procedure to all 92 records flagged only **Nathalie-3**, where three channels (E132, E186, E196) were near-flat (variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation < 0.15) and were interpolated. A per-night audit record containing all detection statistics was written to disk for every record, so that each decision is traceable.

## 2.4 Automated Sleep Staging

Sleep stages were classified using **YASA** (Yet Another Spindle Algorithm, version 0.7.0; Vallat & Walker, 2021), an open-source Python package for automated sleep scoring. The `SleepStaging` class was applied with its default pre-trained LightGBM classifier, using EEG channel E21 (Fz) and the ocular channel E248 as inputs. The classifier outputs five sleep stages per 30-second epoch following the American Academy of Sleep Medicine (AASM) criteria: Wake (W), N1, N2, N3, and REM (R) (Iber et al., 2007).

Because the overnight recordings invariably began before sleep onset, a sleep-period detection procedure was applied. The first epoch of the first run of **ten consecutive non-Wake epochs** was taken as sleep onset and all preceding epochs were discarded; this 5-minute (10 × 30 s) criterion was chosen empirically to exclude the pre-sleep preparation period while retaining all sleep architecture. The end of the sleep period was defined symmetrically, as the **last non-Wake epoch** of the record, so that terminal wake was excluded as well: every single-channel statistic reported in Sections 3.2–3.6 and 3.13 is computed over this sleep period only. In the three records in which no run of ten consecutive non-Wake epochs occurred (Section 3.1), the record was analysed in full rather than trimmed, so that a genuinely fragmented, insomnia-like night is retained rather than discarded. Records spanning multiple `.mff` segments (due to recording interruptions) were stitched chronologically by their internal `recording_date`, with temporal gaps between segments filled as Wake epochs and the onset search performed only within the earliest segment.

## 2.5 Feature Wave Detection with SSSM

Discrete sleep microstructural events (feature waves) were detected using **SSSM**, a convolutional neural network implemented in PyTorch that classifies every time point into one of seven categories. The model's outputs are indexed as **0 Spindle, 1 K-complex, 2 Slow wave, 3 Sawtooth, 4 Vertex sharp, 5 Background, 6 Arousal**; this ordering is the model's own and is used throughout the analysis.

For wave detection, the filtered EEG signal was resampled to 100 Hz and converted to microvolts. The model processed the data using sliding windows of 300 samples (3 s) with a step of 300 samples (i.e. non-overlapping), because the architecture does not internally batch and a whole night cannot be passed through the network in a single call. Processing was therefore performed in 1-hour blocks, with block boundaries aligned to the 300-sample window grid. Predictions were made independently for each of the 256 channels. Feature-wave counts per channel were obtained by counting the number of 3-second windows assigned to each class; note that this yields a *window count* rather than a merged event count, so a spindle spanning two adjacent windows contributes two counts.

[*Note: SSSM is currently at the preprint stage; a formal citation will be added upon publication.*]

## 2.6 Aperiodic (1/f) Component Analysis

The aperiodic component of the EEG power spectrum was estimated using **IRASA** (Irregular Resampling Auto-Spectral Analysis) as implemented in YASA (`yasa.irasa`). For each 30-second epoch (E21 channel), IRASA decomposes the power spectrum into its aperiodic and periodic components; the aperiodic slope (exponent beta) and intercept (offset) were extracted as epoch-level features.

In addition, the epoch-level slope series was used to derive an aperiodic-activity–based estimate of sleep-cycle duration, following the fractal-cycle formulation of Rosenblum et al. (2024). Within each night the slope series was restricted to the sleep period (Section 2.4) and z-normalised within the night, so that amplitude-related quantities are not comparable across nights; only cycle **duration** and **count** are used here. The z-series was smoothed with a 20-min moving average and searched for alternating local maxima and minima using a **prominence** criterion (prominence ≥ 0.6 z, peaks required to be positive), a cycle being the interval between two consecutive accepted maxima separated by at least one accepted minimum. As a sensitivity analysis, the smoothed series was additionally band-passed (second-order Butterworth, zero-phase, 40–150 min) before peak detection; because the band-pass presupposes the time scale of interest, the resulting durations are reported only as a band-limited sensitivity analysis and never as independent evidence for cyclicity in this frequency range.

For comparison, a staging-based ("classical") cycle duration was derived from the same night's hypnogram: REM runs interrupted by ≤10 min of non-REM were merged, REM runs shorter than 1.5 min were discarded, and a cycle was defined as the interval from the end of the preceding REM run to the end of the current REM run, with intervals shorter than 20 min discarded. Epochs for which IRASA returned no estimate (flat or near-zero segments; 23 of 90 files, median 2.79% of epochs per affected file) were linearly interpolated over the finite samples, and the per-file fraction was recorded as a data-quality measure. Nights recorded in more than one segment (n = 3; nights 27, 34 and 95) were excluded from this analysis, since joining segments with Wake-filled gaps introduces artificial boundaries into any within-night temporal measure, leaving 83 nights.

The two per-night duration series were then summarised by their cross-night coefficient of variation, and their night-to-night association was quantified with Spearman's rank correlation. Because both quantities depend on their respective algorithms (staging-based and spectral parameterisation–based), these analyses are treated as a supplementary cross-check only: the extent to which the two independent estimation routes agree is reported as a consistency indication for the staging-based cycle estimates. No further inference — in particular none concerning cross-night trends or the number of nights required — is drawn from these quantities.

## 2.7 Comprehensive Feature Extraction

A broad set of features was extracted from the EEG (E21) and ocular (E248) channels independently at the 30-second epoch level. The feature groups are summarized in Table 1.

**Table 1. Feature groups extracted per 30-second epoch.**

| Group | Description | Source | Approx. Features |
|-------|-------------|--------|------------------|
| **PSD band power** | Absolute power in the five study-wide bands (delta 0.5–4.5, theta 4.5–8, alpha 8–12, sigma 12–16, beta 16–30 Hz; Section 2.12) computed via Welch method (6 s windows); mean and SD per band | E21 | 10 |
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

**Step 5 — Stage-discriminative feature selection.** To ensure that the selected features capture differences across sleep stages rather than noise, ANOVA F-tests (p < 0.001) were performed on eight stage-pair contrasts: (W, REM), (W, N1), (N1, N2), (N2, N3), (N3, REM), (W, N2), (N1, N3), and (N2, REM). For each contrast, the top 20 features ranked by F-score were retained, and the union across contrasts formed the final feature set.

**Step 5 disclosure — this step is label-dependent.** The contrasts above are defined by the automated staging, so the reference labels enter the pipeline at feature selection, before any clustering and before any evaluation. Two consequences are stated explicitly rather than left implicit. First, the retained features are by construction the subset of the 1,688 that best *separate the reference stages*; a clustering solution built on them is therefore not an independent unsupervised discovery of sleep structure, and a later agreement between that solution and the same staging cannot be treated as out-of-sample validation. Second, to make the size of this dependence measurable rather than assumed, a **label-free sensitivity analysis** is specified as a required addition: features are to be ranked and selected by unsupervised criteria only (variance ranking, |r| > 0.95 redundancy pruning, and retention of the first 50 principal components), Steps 6 and §2.10 re-applied unchanged, and the agreement with the reference staging recomputed for comparison. **This sensitivity analysis has not yet been run**; the specification is recorded here so that the omission is visible, and the result is to be reported alongside the primary figure before submission.

**Step 6 — Group-wise standardization and L2 normalization.** Features were grouped by their origin (feature type × channel), and each group was independently standardized to zero mean and unit variance using `StandardScaler`. The 15 feature groups were: `adv_eeg`, `adv_eog`, `sssm`, `psd`, `catch22_eeg`, `catch22_eog`, `rqa_eeg`, `rqa_eog`, `stat_eeg`, `stat_eog`, `wavelet_eeg`, `wavelet_eog`, `tsfresh_eeg`, `tsfresh_eog`, and a catch-all `other` group. After group-wise scaling, the full feature vector was L2-normalized to unit norm per epoch.

## 2.9 Optimal Cluster Number (Determined Separately for Each Feature Space)

Two clustering analyses with different feature spaces are reported — an exploratory single-channel analysis (§2.10) and the primary whole-brain analysis (§2.20). The number of clusters was determined separately for each, and the two determinations are not interchangeable.

**Single-channel feature space (§2.10).** Both the elbow method and silhouette analysis were used. K-means (scikit-learn, `n_init=30`, `max_iter=300`) was run on a random subsample of 15,000 epochs for k in {2, 3, …, 15}; for each k the within-cluster sum of squares (inertia) and the mean silhouette score were recorded. The elbow was taken as the k at which inertia decline decelerated most sharply, and the silhouette optimum as the k with the highest mean score. Because the AASM framework defines five stages, k = 5 was also evaluated as a theory-driven candidate, and it is the solution reported for this feature space.

**Whole-brain feature space (§2.20).** Here k was fixed by four independent criteria that had to converge. (i) Kneedle applied to the inertia curve and the Davies–Bouldin minimum computed after CLR transformation both selected k = 4. (ii) Bootstrap stability over 30 resamples at 60% subsampling gave a mean adjusted Rand index (ARI) of 0.9956 ± 0.0023 at k = 4, against a minimum ARI of 0.5506 at k = 5. (iii) Split-half reproducibility across nights, after Hungarian matching of cluster centres, gave a median centre correlation of 0.997. (iv) Ward hierarchical clustering reproduced the k = 4 partition at ARI = 0.83, falling to 0.48 at k = 5. Silhouette, Davies–Bouldin and Calinski–Harabasz indices preferred k = 2 in this space, but that two-way split corresponds to the coarse wake-versus-sleep division and does not contradict k = 4: the k = 2 and k = 4 bootstrap solutions differ by ARI = 0.0026, well within the 0.002 SD, and are therefore statistically indistinguishable. k = 4 is used, and k = 5 is explicitly rejected for this feature space because it is not reproducible across resamples of the same data.

These four criteria are deliberately **internal**: none of them refers to the automated staging. Given that the staging is itself unverified (Section 2.4), agreement with it cannot serve as the criterion for choosing k.

## 2.10 Exploratory Single-Channel Clustering (k = 5)

This analysis asks a deliberately limited question: do multi-domain features computed from a single EEG channel and one EOG channel carry *any* of the stage structure on their own? It is reported as an exploratory, in-sample description and is **not** used as evidence that the data-driven approach is valid.

**Fitting.** K-means (`n_init=50`, `max_iter=500`, `random_state=42`) was fitted with k = 5 on the **full** preprocessed epoch set, with no resampling of any kind.

An earlier version of this section described balanced sampling — drawing an equal number of epochs from each of the five defined stages, using the smallest class as the per-class limit, and fitting on that balanced subset. That procedure has been **removed**, for three reasons that apply to any label-conditioned resampling in a nominally unsupervised analysis. (i) Resampling changes the marginal distribution P(x) to which K-means is fitted, so the cluster solution itself becomes a function of the reference labels and the procedure is no longer unsupervised. (ii) Equalising the priors erases the real macrostructure of the record — N2 occupying roughly half of sleep time — which is one of the most robust properties of the data. (iii) It inflates agreement indices mechanically: with both partitions forced to be nearly uniform, ARI and NMI rise for reasons unrelated to how well the features separate stages. The primary whole-brain analysis (§2.20) likewise uses the natural class proportions, so the two analyses are now consistent on this point.

**Evaluation, and what it does and does not establish.** Labels are compared **descriptively only**. Agreement with the reference staging is summarised as overall agreement and Cohen's κ, computed under two epoch sets: over the whole recordings, and within the sleep period on the 83 nights whose prediction indices could be verified against the staging sequence (64,797 epochs). Per-stage recall, precision and the dominant confusion are tabulated, and Hungarian assignment is used to fix the cluster→stage mapping where one is needed for display. The three nights assembled from several segments (nights 27, 34 and 95) are excluded from the sleep-period figures, because the stored prediction indices index nights rather than files and the epoch indexing of a merged night could not be established with certainty.

Because feature selection (§2.8, Step 5) and the cluster→stage mapping were both derived from the same reference labels, these figures are **in-sample agreement, not classification performance**. No held-out or leave-one-night-out evaluation is presented for this feature space, and the values must not be described as accuracy. The reference staging is itself automatic and was not verified by a human scorer, so agreement constrains the *internal consistency* of two automatic procedures, not their joint validity against polysomnography.

**Arrow of inference.** This analysis supports the statement that single-channel features retain part of the stage structure. It does not support the statement that the algorithm recovers the true architecture of sleep, and it is not used as a substitute for, or a validation of, the automated staging.

## 2.11 Cross-Night Convergence of Sleep Metrics

To describe how the estimate of each sleep metric settles as recording nights accumulate, we used a deterministic cumulative-window analysis rather than a resampling scheme.

For each metric *m* (total duration, stage proportions and durations, key stage transition counts, and feature-wave counts), let x₁, x₂, …, x_K be the per-night values in chronological order, and let

  μ(k) = (1/k) Σᵢ₌₁ᵏ xᵢ   and   σ(k) = SD(x₁…x_k)  (ddof = 1)

be the cumulative mean and standard deviation over the first k nights. For every k from 2 to K, the coefficient of variation CV(k) = |σ(k) / μ(k)| and the relative deviation of the running mean from the full-sample mean, |μ(k) − μ(K)| / |μ(K)|, were recorded. The minimum k at which the running mean both enters and thereafter remains within ±5% of the full-sample mean was taken as the convergence point for that metric; the full trajectory was retained rather than only the endpoint, so that the rate of settling is visible as well as its asymptote.

Because the windows are nested, this procedure is fully determined by the data and requires no random draws; it also directly exposes residual variability, since a metric whose nights are non-stationary will enter the tolerance band late or repeatedly leave it. The analysis was applied to five metric groups: (1) sleep duration and efficiency, (2) stage proportions (%), (3) stage durations (minutes), (4) key stage transitions, and (5) feature wave counts.

**A note on interpretation.** With a single participant, the resulting convergence points describe how estimates behave *within this individual*. Individual variability is itself idiosyncratic, so these values are a reference point and a template for posing the question, not a generalizable prescription of how many nights a future study should record.

---

# Part II — Whole-Brain and Source-Space Heterogeneity Analysis

Sections 2.12–2.19 describe the analysis pipeline developed to address Objective 4 (Introduction): the quantification of cross-night heterogeneity in the *spatially resolved* sleep EEG phenotype, using all 256 channels and source-space reconstruction. The clustering of whole-brain spatial patterns, which also uses the full montage, is described separately in Section 2.20. Unless stated otherwise, all operations are applied independently to each of the 92 analysable records, with the per-record results then compared across records.

## 2.12 Analysis Overview and Segmentation

Every analysis in Part II operates on the preprocessed 256-channel 100 Hz signals (Section 2.2), segmented into contiguous **30-second epochs**, matching the AASM scoring window (Iber et al., 2007). Because the record begins before sleep onset, epochs were analysed without stage selection: all sleep and wake epochs were retained. This was a deliberate choice. Stage-conditioned averaging would require reliance on automated staging, and retaining the full record ensures that the heterogeneity measured here reflects the sleep record as a whole rather than the properties of a stager. Wherever a 30-second summary value was required, the **median across epochs** was used in preference to the mean, so that brief movement artefacts do not dominate the per-night estimate.

Each record yielded one result file per analysis module, and all modules for a given record were subsequently merged into a single per-record output (Section 2.19) so that intermediate results remain available for reanalysis.

**Band definitions are study-wide.** A single analysis band set — delta 0.5–4.5, theta 4.5–8, alpha 8–12, sigma 12–16 and beta 16–30 Hz — is used wherever band power is reported, clustered or compared, in Part I and Part II alike. Two departures from that set are named and justified at their point of use instead of being left implicit: (i) the slow-wave/spindle coupling analysis (Section 2.15) extracts the phase-giving slow-oscillation signal in the 0.5–4 Hz band and the amplitude-giving spindle signal in the 12–16 Hz band; these are signal-extraction bands, not power bands, and no power is reported from them; and (ii) the automated event detector (Section 2.14) applies its own local 0.5–35 Hz pre-filter, which follows from the detector's amplitude-normalisation requirements. Processing band-passes are technical prerequisites rather than analysis bands: a single global 0.1–40 Hz band-pass is used throughout (Section 2.2), also for the data entering the inverse solution (Section 2.17).

## 2.13 Whole-Brain Spectral Power Topography

For the topographic analysis an **average reference** was applied to the cached data, because a vertex-referenced montage renders the power at the vertex itself identically zero and thereby distorts scalp maps.

Power spectral density was estimated for each 30-second epoch and each of the 256 channels using Welch's method with a single 30-second segment (`nperseg` = 3000 samples at 100 Hz, no overlap, linear detrending), giving a frequency resolution of 0.033 Hz. Five study-wide bands (Section 2.12) were integrated by the trapezoidal rule: delta (0.5–4.5 Hz), theta (4.5–8 Hz), alpha (8–12 Hz), sigma (12–16 Hz), and beta (16–30 Hz). The result is a per-epoch tensor of shape (n_epochs × 5 bands × 256 channels).

Two of the eight target markers derive directly from this tensor: **slow-wave activity (SWA)**, taken as delta-band power, and **spindle expression measured spectrally**, taken as sigma-band power.

## 2.14 Whole-Brain Spindle and Slow-Wave Event Detection

Spindle expression can be quantified in fundamentally different ways, and automated detectors disagree substantially (Warby et al., 2014). Spindle activity also has a characteristic topography, with maximal amplitude over centro-parietal sites (Gumenyuk et al., 2009), so it was quantified per channel rather than globally. Two independent event detectors were applied in parallel to every channel of every record, and both are reported.

**(a) YASA.** YASA's `spindles_detect` and `sw_detect` functions (Vallat & Walker, 2021) were applied per channel. The spindle detector implements complex demodulation with individualized amplitude normalisation, an approach validated against both expert and crowd-sourced raters (Ray et al., 2015). Critically, an additional 0.5–35 Hz band-pass was applied before detection. A high-pass cut-off of at least 0.5 Hz is required: with a 0.1 Hz cut-off, residual low-frequency power dominates YASA's relative-power normalisation and the spindle detector fails almost completely (a 10-fold difference in detections was observed between the two settings in a preliminary test; see Section 4). A 60 Hz notch filter was *not* required, because the 0.5–35 Hz band-pass already attenuates mains interference, and adding a notch filter left the detection counts numerically identical. Detections were performed on the full night rather than epoch-by-epoch, so that the adaptive amplitude thresholds operate on stable statistics.

**(b) SSSM.** As described in Section 2.5, applied here to all 256 channels rather than to E21 alone.

The two detectors serve complementary roles: YASA implements an established, threshold-based algorithm whose behaviour is well characterised against expert scoring (Warby et al., 2014), whereas SSSM is a data-driven detector that additionally yields slow waves, K-complexes and arousals. Spindle *density* (detections per minute) was computed per channel for both detectors, and their agreement is reported in Section 3.

## 2.15 Slow Wave–Spindle Phase–Amplitude Coupling

The temporal coupling between slow waves and spindles was quantified with the modulation index (MI) of Tort et al. (2010). For each channel, the delta band (0.5–4 Hz) was extracted as the phase-giving signal and the sigma band (12–16 Hz) as the amplitude-giving signal, using fourth-order Butterworth filters applied zero-phase (`filtfilt`). Analytic signals were obtained via the Hilbert transform, yielding instantaneous delta phase φ(t) and sigma amplitude A(t).

MI was computed within each 30-second epoch. Phase was binned into 18 bins of 20° each; the mean sigma amplitude was computed for each bin and normalised to a probability distribution P(j) over bins; and MI was defined as

  MI = (log N − H) / log N,  where H = −Σⱼ P(j) log P(j) and N = 18,

so that MI = 0 indicates a uniform (uncoupled) distribution of amplitude across delta phase. Epoch-level MI values were summarised per channel by their median, giving a whole-brain map of slow-wave/spindle coupling for each night. No negative control (statistically independent phase and amplitude) was constructed, a limitation discussed in Section 3.4.

## 2.16 Hemispheric Asymmetry and Antero-Posterior Gradient

Two spatial descriptors were derived from the epoch-resolved band-power tensor of Section 2.13.

**Hemispheric asymmetry.** Left-hemisphere channels (x < 0 in the verified montage coordinates) were paired with the nearest mirrored right-hemisphere channel (mirror position (−x, y, z)), accepting pairs within 3 cm; this yielded 122 homologous pairs. For each pair and each band, a laterality index was computed from the epoch-median power as

  LI = (L − R) / (L + R),

with positive values indicating leftward dominance. Because LI is signed, its cross-night dispersion is reported as a standard deviation rather than a coefficient of variation, which would be undefined for a quantity whose mean may approach zero.

**Antero-posterior gradient.** Using the y coordinate of the verified montage (positive anterior, confirmed against the known Fz position of E21), the anterior-most 25% and posterior-most 25% of channels were selected, and the gradient was defined per band as the ratio of mean anterior to mean posterior power. A value above 1 indicates anterior predominance, the pattern expected for slow waves (Massimini et al., 2004).

## 2.17 Source-Space Analysis

To move from sensor space to the cortical generators of the sleep oscillations, each record was subjected to distributed source reconstruction.

**Forward model.** A cortical surface source space was defined on the **fsaverage** template brain (Fischl et al., 1999) with `oct5` spacing (2,052 sources), and a three-layer boundary-element model (BEM; conductivities 0.3 / 0.006 / 0.3 S·m⁻¹; Hämäläinen & Sarvas, 1989) was used for the volume conductor. Electrode positions were aligned to the template using an affine head-to-MRI transform estimated from the fiducial landmarks. Because the forward solution is identical across records, it was computed once and stored for reuse.

**Inverse solution.** Prior to epoching, an average reference was declared on the data via an SSP projector (`set_eeg_reference('average', projection=True)`); MNE-Python refuses to compute an EEG inverse operator without such a projector, and the forward solution was therefore computed from information carrying the same projector. Data were band-pass filtered at 0.1–40 Hz, matching the global band-pass of Section 2.2, then epoched into 30-second segments, and every tenth epoch retained for inversion (`stride` = 10), yielding ≈107 epochs per record. A diagonal ad-hoc noise covariance was used, and the inverse operator was constructed with `loose` = 0.2, `depth` = 0.8 and regularisation λ² = 0.25.

**Source estimation and ROI summarisation.** Current density was estimated with **dSPM** (Dale et al., 2000), retaining the component normal to the cortical surface. Time courses were extracted for the 68 cortical regions of the **Desikan–Killiany** atlas (Desikan et al., 2006) using the `mean_flip` aggregation mode, which respects the sign convention of the surface normals. For each epoch and region, band power was computed by Welch's method (4-second windows) in the five study-wide bands (Section 2.12), together with the total 0.1–40 Hz power; band power was expressed **both** as an absolute value and as a **relative** value (band power divided by total power in the same region). Epoch-level values were summarised per region by their median.

This produced, for every record, two complementary 68 × 5 matrices: `roi_rel` (the relative spectral profile of each region) and `roi_abs` (the absolute power of each region). Both are reported, because they answer different questions: `roi_abs` reflects the spatial distribution of total oscillatory power, whereas `roi_rel` is insensitive to overall amplitude and captures the regional spectral *shape*.

## 2.18 Quantification of Cross-Night Heterogeneity

Two complementary statistics were used to quantify within-subject heterogeneity across the 92 records.

**(a) Coefficient of variation.** For every scalar marker at every spatial location (channel or region), the CV was computed across nights as σ / |μ|, with σ the sample standard deviation (ddof = 1). Because CV is undefined or unstable for quantities whose mean approaches zero, it was applied only to strictly positive markers; for the signed laterality index a standard deviation is reported instead (Section 2.16). Across 256 channels a small number of artefact-prone locations can produce extreme CV values, so the **median CV across spatial locations** is used as the summary statistic for each marker, with the maximum reported separately for completeness.

**(b) Spatial-pattern stability.** To ask whether the *spatial pattern* of a marker is reproducible within an individual, independently of its amplitude, the per-night spatial maps were flattened into vectors and correlated pairwise across all 4,186 pairs of records, and the mean Pearson correlation was reported. Four variants were computed, differing in which aspect of the pattern is preserved:

- the per-region relative spectral profile (`roi_rel`, unnormalised);
- the absolute source-power map (`roi_abs`, unnormalised), which is influenced by overall night-to-night amplitude differences;
- the absolute source-power pattern after dividing, within each band, by that band's mean across regions, thereby removing global amplitude and isolating the spatial shape;
- the analogous band-wise-normalised relative map.

Comparing the first and second variants against the third and fourth separates "the map moved" from "the map became stronger or weaker", which is the central distinction this study aims to draw.

## 2.19 Per-Night Result Records

To preserve intermediate data and make every result traceable, the outputs of all analysis modules for a given record were merged into a single file (`results_pkl/{night}_results.pkl`) containing the per-epoch spectral tensors, the event-detection label matrices, the coupling maps, the laterality and gradient results, the source-space matrices, the list of interpolated channels, and a record of every processing parameter used. Cross-night tables were then generated by aggregating these per-record outputs, so that no intermediate quantity is discarded at any stage.

## 2.20 Whole-Brain Pattern Clustering (k = 4)

**Question and feature space.** This is the primary clustering analysis. It asks whether the *spatial spectral pattern* of an epoch — not its overall level, and not a single channel — falls into a small number of recurring modes. The feature vector for each 30-s epoch is the 5-band × 256-channel power tensor of Section 2.13, flattened band-major (`idx = band × 256 + channel`), giving 1,280 dimensions.

**Per-channel relative power.** Raw band power cannot be clustered directly: a single electrode losing signal would contribute an arbitrarily large value once the vector is normalised, and that value would then dominate the fit. Each epoch's tensor was therefore converted to per-channel relative power,

  rel[b, c] = P[b, c] / max(Σ_b P[b, c], ε_den),

where ε_den = 10⁻⁶ × the median of that night's and that channel's positive five-band sums, and the result was clipped to [0, 1]. The denominator floor is not cosmetic: without it, single-channel dropouts produced astronomical relative-power values (603 such events were observed) that dominated the scaling. Because each channel's five bands sum to at most one, the vector encodes spectral *shape* per electrode and discards absolute amplitude; the amplitude information is retained separately, as the per-epoch amplitude ratio described below.

**Epoch exclusion.** Epochs in which the great majority of channels fell simultaneously to zero or near-zero (the whole-montage dropouts described in Section 2.2) carry no spatial pattern and were removed before fitting: 137 of 84,401 epochs, spread over 5 nights, with a median amplitude ratio of 12.2. The model was fitted on the remaining **84,264 epochs from 87 nights**. The 137 excluded epochs are retained in the output with the label −1 and are the only epochs carrying that label.

**No stage stratification and no class balancing.** Unlike the exploratory single-channel analysis, this pipeline imposes **no stage-based resampling and no class weighting**. Two reasons. First, the analysis is explicitly stage-agnostic: it describes how the spatial pattern of a record varies across the night as a whole, and conditioning it on automated staging would reintroduce exactly the stage model whose reliability is in question. Second, K-means is fitted to the empirical P(x); reweighting classes changes the objective and therefore the solution, so a balanced fit would no longer describe the record as it actually occurred. The natural proportions are therefore preserved and are part of the result rather than a nuisance to be removed.

**Scaling and fitting.** Features were scaled with `RobustScaler(unit_variance=True)` fitted on the 84,264 fitting epochs, which centres and scales each of the 1,280 dimensions by its median and interquartile range and is therefore insensitive to the residual amplitude outliers surviving the relative-power step. K-means was then fitted with k = 4, `n_init=20`, `random_state=42` (final inertia 7.07 × 10⁷).

**Why k = 4.** The determination is given in Section 2.9 and rests on four internal criteria that converged: Kneedle and CLR-Davies–Bouldin; bootstrap ARI 0.9956 ± 0.0023 across 30 × 60% resamples; split-half centre correlation 0.997; and Ward ARI 0.83. k = 5 was rejected because its bootstrap stability collapsed (minimum ARI 0.5506) and its Ward agreement fell to 0.48, i.e. the five-way solution is not reproducible across resamples of the same data.

**Validation by internal stability, and the deliberate absence of a staging benchmark.** Cluster quality is assessed by internal stability — bootstrap resampling, split-half reproducibility across nights, and agreement with an independent hierarchical solution — and **not** by agreement with the automated staging. This follows directly from the premise stated in the Introduction: the automated staging is itself unverified, so agreement with it cannot serve as the criterion of validity. Where agreement with the staged record is reported in the Results, it is a *descriptive* comparison indicating where the modes sit relative to conventional sleep architecture; it is not a validation statistic and was not used to select k, to select features, or to tune the model.

**Interpretation limits carried into the Results.** Two properties of this solution constrain what it can be said to mean, and both are stated here rather than deferred to the Discussion. (a) Because the analysis is stage-agnostic, the modes mix the wake–sleep macrostructure with any finer structure; a mode is not a sleep stage and must not be read as one. (b) Movement artefact was retained by design (Section 2.2), and the highest-amplitude mode carries its long tail (95th percentile of the amplitude ratio = 30.7). That mode, and the −1 label, must not be interpreted as brain states; a per-epoch amplitude-ratio column is retained in the output so that they can be identified after the fact. The lowest-separation mode (mean silhouette = 0.020) is reported with an explicit caution about its boundary.

---

## Software and Reproducibility

Preprocessing, event detection, coupling analysis, source reconstruction and statistical summarisation were implemented in Python 3.11 using MNE-Python 1.12 (Gramfort et al., 2013), YASA 0.7.0 (Vallat & Walker, 2021), SciPy 1.14, NumPy 1.26, scikit-learn, and PyTorch (CPU) for the SSSM network. Every analysis module exists in two synchronised forms: a script used for batch execution and a Jupyter notebook used for interactive inspection. A memory-guard layer (subprocess isolation between modules, plus per-night free-memory checks) was added because whole-night 256-channel processing approaches the available 32 GB of system memory. All detection decisions, including the per-night bad-channel audit records, are retained on disk.

<!-- 内部勘误记录 (非稿件正文, 投稿前请删除)
原 §2.1.1 末尾曾有一处投稿正文中的勘误语, 已从正文移出至此:
"An earlier draft of this manuscript described E21 as 'approximating Cz' and used E67 as the
EOG channel. Both statements are incorrect and have been corrected: E21 is Fz, and the ocular
channel used throughout is E248 (x = -6.74, y = +5.99, z = -5.83 cm; lower orbital rim, left
eye), which was validated by its characteristic electro-oculographic waveform."
移出理由: 稿件正文不应叙述自身草稿的错误; 结论 (E21=Fz, EOG=E248) 已保留在 §2.1.1。
-->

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
