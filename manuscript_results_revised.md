<!--
修订说明 (Results, 按 Introduction 的标准: 逐句必要性 + 认识论收缩 + 数字与现行分析一致)
1. 【数字更正, 贯穿全文】"92 nights" 实为【92 条记录 = 88 个独立夜晚】。Nathalie-27/-34/-95
   为多段录制, 各占多个文件, 故记录数 > 夜晚数。已在 3.1 声明, 并把各表标题改为
   "92 records / 88 nights"; 同时声明多段夜违反独立性 (重复计入 CV 与跨夜稳定性相关)。
2. 【新增披露】原始录音存在【全头恒零断档】: 已在 Nathalie-38 上实测确认 (256 通道全部
   恰好为 0, 占某一 26 分钟窗口的 51.8%)。此类片段会污染逐 epoch 特征, 是本数据集的
   一般性警示。⚠ 全数据集系统性筛查尚未完成, 见待办。
3. 【新增披露】源空间分析的三项实现限制 (与 Introduction 的收缩一致): 模板头模型、
   对角噪声协方差、每夜仅用约 10% 数据 —— 故源级结果视为探索性。
4. 【新增】§3.4 补上缺失的【阴性对照】说明: 现有仅正对照, 无法判定 0.0013 究竟代表
   真实耦合还是方法学下限。这一点必须写明, 否则"MI 接近噪声底"的论断缺少依据。
5. 【压缩】删去与结论无关的复述; §3.1 的判据验证压为一句; §3.7 增加指向 §3.4 的
   限流效应提示 (避免读者把 PAC 的 0.093 当作"最稳定标记")。
6. 所有数值原样保留 (均已与 heterogeneity_results.xlsx 核对), 未新造任何数字。
-->

# 3. Results

## 3.1 Data completeness and channel quality

Of the 101 recordings, 94 retained a complete raw signal file in the public archive. Two of these (Nathalie-43 and Nathalie-45) were unreadable and excluded, leaving **92 analysable records**. Three of these records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to **88 independent nights**. Unless stated otherwise, statistics below are computed over records; the three repeated nights are therefore weighted more heavily and are not independent observations. Mean duration was 8.2 ± 1.0 h (range 5.4–11.0 h) over the recording period 2 September – 11 December 2017.

The conservative bad-channel detector (Section 2.3) flagged channels on **1 of the 92 records**: on Nathalie-3, three channels (E132, E186, E196) were near-flat (within-window variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation 0.00–0.14) and were interpolated. No other record required interpolation, and median inter-channel correlation with local neighbours was 0.97–0.99 throughout. Removing the variance gate from the low-correlation criterion would have flagged 15 channels across 11 records, **14 of them vertex-adjacent electrodes** (E45, E132, E81, E186, E9) attenuated by the Cz reference rather than defective; the gate thus eliminated ~93% of false positives while retaining all three genuinely dead channels — a caution for vertex-referenced dense-array data.

A second, independent recording artefact was identified in the raw signals: **whole-montage dropouts**, in which all 256 channels fall to exactly zero simultaneously. On Nathalie-38, every channel was exactly zero for 51.8% of a 26-min window (1.84–2.27 h), and zero fractions of 32–45% were found in the remaining half-hour windows scanned (1.50–2.00 h, 5.00–5.50 h, 5.50–6.00 h). Such segments contain no signal and yield undefined or near-zero values for every per-epoch feature; they are a general caution for this dataset. A systematic screen across all records, and a decision on whether to exclude or interpolate these segments, remains to be completed.

## 3.2 Whole-brain spectral power: night-to-night variability

Cross-night coefficients of variation for band power are summarised in Table 2. Averaged over the montage, **beta power was the least stable marker (median CV = 0.492; range 0.318–7.667)** and **theta the most stable (0.215)**; the ordering was beta > delta > alpha > theta ≈ sigma. CV maxima were 10–20× the medians (up to 7.67), indicating a small number of spatially localised, highly volatile electrode sites rather than a globally unstable signal.

**Table 2. Cross-night coefficient of variation of whole-brain markers (92 records / 88 nights).**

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

The *spatial* pattern of instability was band-specific. Delta power was most reproducible over postero-lateral sites (lowest CV at E226, E231, E236; CV ≈ 0.32) and most volatile anteriorly; beta showed the opposite gradient (lowest CV at E15, E8, E16; ≈ 0.32). Across channels, CV correlated positively with mean power for theta (Spearman ρ = +0.526, p = 1.4 × 10⁻¹⁹), alpha (+0.426, p = 1.1 × 10⁻¹²) and delta (+0.248, p = 6.1 × 10⁻⁵): the highest-amplitude locations also fluctuate most in relative terms.

## 3.3 Spindle and slow-wave event detection

The two detectors diverged substantially (Table 3). SSSM yielded a median density of 0.174 detections/min per channel (range 0.000–0.369), consistent with conventional spindle-density estimates; YASA yielded a median of only **0.004 detections/min**, with **zero detections in 36.6% of all night × channel cells**.

**Table 3. Agreement between the two spindle detectors (92 records × 256 channels).**

| Comparison | Statistic | Value |
|---|---|---|
| Per-channel density (across-night median) | SSSM median | 0.174 /min |
| | YASA median | 0.004 /min |
| Channel-level agreement (n = 256) | Pearson *r* | **−0.244** (p = 7.9 × 10⁻⁵) |
| | Spearman ρ | **−0.299** (p = 1.1 × 10⁻⁶) |
| Night-level agreement (n = 92) | Spearman ρ | +0.066 (p = 0.53, n.s.) |
| Zero detections | share of night × channel cells | 36.6% |

The channel-level correlation is **negative**: channels that SSSM identifies as spindle-rich are, if anything, those where YASA detects fewer. The night-level correlation is indistinguishable from zero. The two detectors therefore do not index the same phenomenon here, and the CV for YASA spindle density (1.234, the highest of all markers) should be read as **detection instability rather than biological variability**.

A **count floor effect** affected the SSSM markers: across channels, CV was almost perfectly inversely related to detection rate (spindle density ρ = **−0.951**, p = 5.4 × 10⁻¹³²; slow-wave density ρ = −0.864, p = 1.5 × 10⁻⁷⁷). Channels with few events necessarily fluctuate more in relative terms, so the CV of count-based markers overstates heterogeneity unless the floor is accounted for. Slow-wave density correlated strongly with spindle density across channels (ρ = +0.89), as expected given that both labels come from a single detector.

## 3.4 Slow wave–spindle coupling

The Tort modulation index was **uniform and low**: median MI = 0.001336, interquartile range [0.001284, 0.001378], maximum 0.001543 (CV = 0.093, the lowest of all markers), with the full montage range amounting to only **1.155× the median**.

To calibrate this, a **positive control** was constructed: a synthetic 14 Hz oscillation with strong amplitude modulation (depth 0.9) by a 1 Hz phase, processed through the identical chain, yielded MI = 0.0025. The observed values thus lie at roughly half the level produced by deliberately strong coupling and occupy an extremely narrow dynamic range. **A negative control (statistically independent phase and amplitude) was not implemented**, so we cannot determine from the present analysis whether 0.0013 reflects genuine coupling or the methodological floor of the estimator; this is a limitation of the index values themselves, not only of their interpretation.

Two consequences follow. First, whole-night, stage-agnostic coupling is **spatially near-uniform**, limiting the utility of an MI map as a spatial marker; coupling is stage-dependent (Mölle et al., 2002; Klinzing et al., 2016) and pooling stages dilutes it. Second, the low CV of MI (0.093) is **not** evidence of a stable trait: a quantity whose dynamic range is compressed by construction shows low variance irrespective of reliability. Across channels, MI CV correlated positively with MI (ρ = +0.501, p = 1.2 × 10⁻¹⁷), so the apparently stable channels are those where the index sits near the floor.

## 3.5 Hemispheric asymmetry and antero-posterior gradient

The antero-posterior gradient showed the expected physiological pattern (Table 4): **delta power was strongly anterior-dominant (anterior/posterior ratio = 1.448 ± 0.768)**, whereas alpha (0.681 ± 0.092) and sigma (0.379 ± 0.042) were posterior-dominant, consistent with the occipital concentration of alpha and the centro-parietal maximum of spindles (Zeitlhofer et al., 1997). Delta was the least stable marker of the set in relative terms (CV = 0.531; its night-to-night SD exceeded half its mean) and sigma the most stable scalar (0.110).

**Table 4. Antero-posterior gradient and hemispheric asymmetry (92 records / 88 nights).**

| Band | AP gradient (mean ± SD) | AP CV | LI: median abs. mean | LI: median cross-night SD | LI: max abs. mean |
|---|---|---|---|---|---|
| delta | **1.448 ± 0.768** | **0.531** | 0.012 | 0.051 | 0.049 |
| theta | 0.642 ± 0.106 | 0.165 | 0.018 | 0.057 | 0.143 |
| alpha | 0.681 ± 0.092 | 0.136 | 0.027 | 0.057 | 0.194 |
| sigma | 0.379 ± 0.042 | **0.110** | 0.017 | 0.053 | 0.081 |
| beta | 0.442 ± 0.089 | 0.200 | 0.006 | 0.034 | 0.066 |

Hemispheric asymmetry was small in magnitude in every band (median absolute laterality index 0.006–0.027, i.e. below a 3% side-to-side difference) while fluctuating with a median cross-night SD of ~0.03–0.06. There was therefore no consistent left–right dominance, and the night-to-night fluctuation was of the same order as the effect itself.

## 3.6 Source-space power and the stability of spatial patterns

Source reconstruction yielded a dissociation (Table 5). The **relative** spectral profile was highly reproducible for slow activity (delta median CV = 0.108, theta = 0.195) but progressively unstable toward faster rhythms (alpha = 0.506, sigma = 0.481, beta = 0.854). The **absolute** power per region followed a *different* ordering, delta becoming least stable (0.469) and alpha/sigma comparatively stable (0.290/0.292). These source-space estimates rest on a template head model, a diagonal noise covariance, and a subsample of roughly 10% of each night's data (Section 2.17); they are therefore presented as exploratory rather than definitive, and their CVs should be interpreted with that qualification in mind.

**Table 5. Source-space variability and spatial-pattern stability (92 records / 88 nights, 68 DK regions).**

| Measure | Mean pairwise *r* | SD | Min | Max |
|---|---|---|---|---|
| Stability_rel_profile | **0.983** | 0.043 | 0.721 | 1.000 |
| Stability_abs_spatial | 0.939 | 0.080 | 0.501 | 0.994 |
| Stability_abs_raw | 0.934 | 0.100 | 0.446 | 0.997 |
| Stability_rel_spatial | 0.848 | 0.096 | 0.258 | 0.974 |

The per-region relative spectral profile correlated at **r = 0.983** (min 0.721) across all 4,186 record pairs, the highest reproducibility of any marker measured. Isolating the *spatial* pattern by removing global amplitude (band-wise normalisation) left reproducibility high but reduced it to r = 0.939 (absolute) and r = 0.848 (relative). That drop quantifies the distinction motivating this analysis: **the regional spectral shape of this individual's brain is almost invariant across three months, whereas the spatial distribution of power within that shape varies meaningfully from night to night.**

## 3.7 Cross-marker comparison and temporal drift

Ranking markers by median CV (Table 2, Figure X) gives a hierarchy whose extremes must be read in light of the caveats above. The lowest values belonged to PAC (0.093), source-relative delta (0.108) and the sigma AP gradient (0.110); the highest to YASA spindle density (1.234), source-relative beta (0.854) and source-absolute beta (0.665). The PAC value, however, is an artefact of a compressed dynamic range (Section 3.4) rather than evidence of stability, and the YASA value is detector instability (Section 3.3) rather than biology; neither should be read as a statement about sleep physiology.

Several markers also drifted monotonically across the recording period (night index vs marker, Spearman): delta power declined (ρ = **−0.412**, p = 4.6 × 10⁻⁵), beta power increased (ρ = **+0.383**, p = 1.6 × 10⁻⁴), and slow-wave event density declined (ρ = **−0.345**, p = 7.5 × 10⁻⁴). Spindle density (SSSM ρ = −0.073; YASA ρ = −0.066) and PAC (ρ = −0.008) showed no such trend.

This qualifies every CV reported above: the cross-night dispersion of delta, beta and slow-wave markers is **not** stationary night-to-night noise. Part of it is a slow, systematic change across the three months of recording, which CV cannot distinguish from random fluctuation and which additional nights within the same season would not remove.

---

*Note: figure numbers and final cross-references will be fixed when the figures are produced. Table 2–5 values are computed from `heterogeneity_results.xlsx`; the detector-agreement, floor-effect, positive-control and drift statistics are computed from the per-night records and the asymmetry/coupling arrays.*
