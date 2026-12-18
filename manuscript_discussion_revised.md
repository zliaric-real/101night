<!--
修订说明 (Discussion, 按 Introduction 的标准: 逐句必要性 + 严格认识论收缩 + 数字一致)
1. 【数字更正】"92 consecutive nights" -> "92 records encompassing 88 nights"
   (Nathalie-27/-34/-95 为多段录制; 记录数 92, 独立夜晚 88)= "4,186 night pairs" -> "record pairs"。
2. 【删除悬空引用】Tucker (2007) 与 Buckelmüller (2006) 已从 Introduction 文献表删除
   (理由同 Introduction: 被试间特质框架非本文目的, 且 N=1 无法支撑), 但 §4.2/§4.5 仍在引用。
   本稿删除这两处引用; 其所在句改写为不依赖两者。Purcell (2017) 保留, 改引于 §4.5 纺锤波
   个体差异处 (更贴切)。
3. 【删除不成立的论断】§4.2 原写 "two nights in the same person can differ by more than the
   between-person differences reported in group studies" —— 本研究【没有任何被试间数据】,
   该比较无从成立, 已删除并改为可支撑的表述。
4. 【收缩过度推广】§4.2 的实务含义改为被试内口径 + 明确标注为待外部样本检验的假设。
5. 【更正陈旧表述】§4.3 的 "bootstrap convergence approach of Section 2.11" ->
   累积窗口收敛法 (与现行 §2.11 一致)。
6. 【精确化】§4.4(1) 指明 E21 为额中线 (Fz), 避免与"中央导联"混淆; §4.4(4) 明确"无分期"
   仅适用于 Part II (Part I 使用 YASA 分期)。
7. 【新增必要披露】全头恒零断档 (Results §3.1 已述) 作为新的方法学条目纳入。
8. 【压缩】删去与结论无关的重复与展开; 全部数值原样保留。
-->

# 4. Discussion

## 4.1 Principal findings

Across 92 records of 256-channel hd-EEG — 88 nights and three nights recorded in multiple segments — from a single individual, we quantified the night-to-night heterogeneity of eight spatially resolved sleep-EEG markers. Four findings stand out.

First, **the spatial shape of an individual's cortical spectral organisation is extraordinarily reproducible, while the amplitude of that organisation is not.** The per-region relative spectral profile correlated at r = 0.983 across all 4,186 record pairs, whereas the marker amplitudes comprising that profile carried coefficients of variation from 0.09 to 1.23. Factoring out global amplitude left spatial-pattern reproducibility high but reduced it to r = 0.939 (absolute) and r = 0.848 (relative). A single night therefore characterises *where* an individual's sleep oscillations live almost perfectly, but characterises *how strong* they are only to within a factor that varies substantially from night to night.

Second, **fast activity is less stable than slow activity.** Beta power had the highest CV of any spectral marker (median 0.492) and source-relative beta the highest of any source marker (0.854), exceeding delta, alpha and sigma; the ordering held in both sensor and source space. Delta dominated in relative terms only in the source ROI analysis, where it was the *most* stable (0.108) — a reversal we return to in §4.4.

Third, **the two spatial-gradient markers behaved reciprocally and physiologically.** Delta power was anterior-dominant (AP ratio 1.448 ± 0.768), whereas alpha (0.681) and sigma (0.379) were posterior-dominant, matching the classical topography of slow waves (Massimini et al., 2004; Murphy et al., 2009) and of spindles and alpha (Zeitlhofer et al., 1997; De Gennaro & Ferrara, 2003). The delta gradient was simultaneously the least stable scalar in the set (CV = 0.531) and the sigma gradient the most stable (0.110).

Fourth, **hemispheric asymmetry was negligible in this individual.** Median absolute laterality indices were below 3% in every band, with cross-night fluctuations of the same magnitude as the asymmetry itself. Whatever interhemispheric asymmetry is measurable in group studies, and however it responds to sleep deprivation (Ferrara et al., 2002), it is not a stable feature of this participant's sleep.

## 4.2 The shape–amplitude dissociation and what it implies for phenotyping

The central quantitative result — r = 0.983 for shape versus CV ≈ 0.1–1.2 for amplitude — has a direct methodological consequence. A marker's reliability *as a spatial phenotype* and its reliability *as a quantitative phenotype* are separable properties, and single-night topographic maps are a defensible basis for the former but not the latter.

This reframes the question posed in the Introduction. The literature on the minimum number of nights has largely been framed in terms of scalar sleep metrics (Levendowski et al., 2017; Bei et al., 2016), and individual differences have been documented for spectral profiles and spindle characteristics (Cox et al., 2017; Purcell et al., 2017). Our results suggest that these strands describe different things: a spectral *profile* is essentially a shape, and shapes are what this individual reproduces most faithfully across three months, whereas a spectral *amplitude* is a scalar, and scalars fluctuate.

The practical implication, for this participant, is that shape-normalised spatial markers are the more promising target for individual phenotyping: a shape-normalised phenotype is far more reproducible across nights than an amplitude-based one, so it should in principle require fewer nights to estimate. Conversely, treating a single night's absolute topographic map as an individual biomarker is not supported, since absolute amplitudes carry the full dispersion documented above. Because this reasoning rests on one participant, it is a hypothesis to be tested in samples large enough to compare within- and between-person variance, not a design recommendation.

## 4.3 The temporal drift, and why CV is not the whole story

Delta power declined monotonically across the recording period (ρ = −0.412), beta power rose (ρ = +0.383), and slow-wave event density fell (ρ = −0.345); none of these drifts is attributable to chance.

This matters because **CV conflates two distinct sources of dispersion**: stationary night-to-night fluctuation and slow secular change. A marker with a strong monotonic drift will necessarily show an elevated CV, and adding more nights within the same period will not reduce it. Methods that estimate "how many nights are needed" from CV alone — including the cumulative-window convergence approach of Section 2.11 — implicitly assume stationarity and will therefore over-estimate the required number of nights for drifting markers, or misattribute drift to noise. For this dataset the direction of the drift (slower activity down, faster activity up) is consistent with a seasonal or habituation effect across September to December, but with a single participant and no external control we cannot distinguish these explanations, and we flag it as the largest interpretive limitation of the present results.

## 4.4 Methodological caveats (self-audit)

We report the following concerns explicitly, because several materially qualify the headline numbers.

**(1) The YASA spindle channel did not work as intended.** YASA detected a median of 0.004 spindles/min, produced zero detections in 36.6% of night × channel cells, and its per-channel density correlated *negatively* with SSSM (r = −0.244; night-level ρ = +0.066, n.s.). Preliminary testing on a single frontal-midline channel (E21, Fz) had found YASA to behave plausibly after a 0.5–35 Hz band-pass (≈171 detections/night), which is why it was included. Applied across the full 256-channel montage with per-channel adaptive thresholds, however, it does not index the same events as SSSM. **We therefore do not interpret `SpindleDensity_YASA` or its CV of 1.234 as a biological quantity**; it is reported for transparency, and to document that detector disagreement here is not merely a matter of threshold sensitivity. The literature on poor agreement between automated spindle detectors (Warby et al., 2014; Ray et al., 2015) usually frames this as disagreement in *event labelling*; our result is stronger — a near-complete failure of spatial agreement — and argues that detectors validated on conventional central derivations should not be assumed to transfer to dense-array montages without per-channel validation.

**(2) Count-based markers show a severe floor effect.** Across channels, CV was almost perfectly anti-correlated with detection rate for SSSM spindle density (ρ = −0.951) and slow-wave density (ρ = −0.864); channels with few events fluctuate wildly in relative terms by construction. The CVs of the event-density markers (0.45–0.46) therefore overstate heterogeneity and are not comparable to those of continuous power markers. A rate-based or count-corrected dispersion measure — a variance-stabilising transform, or restriction to channels above a density floor — is the appropriate statistic and should replace CV in future work of this kind.

**(3) The coupling index is compressed against its floor.** Median MI was 0.001336 with a whole-montage range of only 1.155× the median, against 0.0025 for a synthetic signal with deliberately strong coupling, and no negative control was implemented to establish the estimator's floor. Whole-night, stage-agnostic computation necessarily dilutes stage-specific coupling (Mölle et al., 2002; Klinzing et al., 2016). The low CV of MI (0.093) therefore reflects a **compressed dynamic range, not demonstrated reliability** — an interpretation supported by the positive correlation between MI and its own CV (ρ = +0.501). Until coupling is computed within NREM stages and its dynamic range established against both positive and negative controls, the claim that slow-wave/spindle coupling is the most stable individual marker is not warranted. This is a correction of our own preliminary reading of this result.

**(4) No sleep staging was used in Part II.** All whole-brain and source-space markers were computed over the full record, pooling Wake and all sleep stages (Section 2.12); Part I, by contrast, does rely on automated staging. This was deliberate and avoids dependence on staging for the heterogeneity analysis, but it means the measured CV mixes genuine microstructural variability with variability in sleep macrostructure — a night with more Wake will show altered average power. Stage-conditioned replication is required before these numbers can be attributed to microstructure alone.

**(5) One night dominates the bad-channel correction.** Only Nathalie-3 required interpolation, so the effect of the interpolation step on the aggregate results is negligible (largest change in any stability measure: 0.013). This is a positive finding about data quality; it also means the procedure is essentially untested at scale.

**(6) Whole-montage dropouts affect part of the recording.** In these segments all 256 channels fall to exactly zero simultaneously (Section 3.1), so every per-epoch feature over them is undefined or near-zero. Their prevalence across the dataset has not been systematically quantified, and no correction has been applied; the affected epochs are a mixture of missing signal and genuine low-amplitude sleep, and cannot be distinguished from the features alone.

**(7) Source-level parameters were not optimised.** The inverse solution used an ad-hoc diagonal noise covariance rather than a data-estimated one, every tenth epoch only (≈10% of the night, ≈53 min), and dSPM rather than an alternative estimator. Tikhonov-style estimators such as eLORETA (Pascual-Marqui et al., 2011) can differ from dSPM in the spatial spread of reconstructed sources, and the stride reduction discards temporal structure that could matter for event-locked measures. These choices affect the absolute values in Table 5 more than the cross-night *stability* ratios, which are computed within a fixed pipeline, but they have not been formally varied.

**(8) Signed and bounded quantities need different statistics.** The laterality index is signed, so a coefficient of variation is undefined for it and we report a standard deviation instead (Table 4). The antero-posterior ratio is a bounded ratio whose CV is likewise not directly comparable to those of positive power measures. Cross-marker CV comparisons in Table 2 should be read accordingly.

**(9) An apparent contradiction between sensor and source space.** Delta was the *most* variable relative marker in the scalp analysis (CV = 0.444) but the *most stable* in the source-relative analysis (0.108). This is not necessarily inconsistent: the scalp measure is band power in absolute units, whereas `Source_rel` divides by total power in the same region, cancelling much of the global night-to-night amplitude change. The reversal is informative — it suggests much of delta's scalp-level instability is a global amplitude effect rather than a change in regional spectral profile — but it also means the two tables answer different questions and should not be ranked against one another.

## 4.5 Relation to the literature

The anterior maximum of slow-wave activity and its travelling-wave character (Massimini et al., 2004; Riedner et al., 2007) are reproduced here as a monotonic anterior/posterior ratio of 1.45. The posterior-dominant alpha and centro-parietal sigma distributions match classical topography (Zeitlhofer et al., 1997; De Gennaro & Ferrara, 2003), the regional dissociation of slow and fast spindles (Cox et al., 2017) is consistent with our sigma source profile being comparatively stable (CV = 0.481) while beta was not (0.854), and the substantial individual variation in spindle density and morphology documented in large samples (Purcell et al., 2017) frames the within-person variation we report here. Intracranial evidence that spindles are locally generated rather than globally synchronous (Andrillon et al., 2011) provides a mechanism for why a *spatial* spindle measure should be informative at all.

The near-absence of hemispheric asymmetry in this participant is notable given that asymmetry is a documented response to sleep deprivation (Ferrara et al., 2002). Our data cannot adjudicate whether this reflects a genuine individual characteristic or the fact that this participant was not sleep-deprived; longitudinal asymmetry measurements under controlled sleep pressure would be required.

## 4.6 Limitations

The most important limitation is that this is a **single participant**. Every number reported is one individual's within-subject dispersion; we report no between-subject comparison and cannot say whether this participant is typical. Statements about phenotypic stability here are statements about one person, not about humans — which is precisely why the dataset is informative about longitudinal stability and uninformative about generalisation.

Second, the **lack of polysomnographic staging and artefact scoring** means the CVs merge microstructure, macrostructure and residual artefact; the whole-montage dropouts of §4.4(6) fall into this category. Third, the recording period was **one season**, and the observed drift may not generalise to other times of year. Fourth, **absolute source amplitudes** depend on head-model and regularisation choices that we did not systematically vary. Fifth, the **PAC index** is not yet usable as a spatial marker in this dataset (§4.4(3)).

## 4.7 Conclusions

Over three months of 256-channel hd-EEG in a single individual, the *spatial organisation* of sleep EEG was almost invariant: the regional spectral profile reproduced at r = 0.983 across 4,186 record pairs. The *amplitude* of that organisation was not: cross-night CVs ranged from 0.09 to 1.23, and fast activity fluctuated more than slow. Hemispheric asymmetry was negligible, the antero-posterior gradient was strongly band-specific and physiologically canonical, and delta, beta and slow-wave markers drifted systematically across the recording period.

Methodologically — and this is the part of our contribution that does not depend on the single-participant design — the results carry three cautions: (i) CV is not a valid dispersion statistic for event-count markers without correction for the count floor; (ii) spindle detectors validated on conventional central derivations cannot be assumed to transfer to dense-array montages, and spatial agreement should be verified rather than assumed; and (iii) dispersion measures should be reported alongside controls that establish the dynamic range of the underlying index, without which a low CV cannot be distinguished from a floor effect.

The broader implication for individual-level sleep phenotyping — offered as a hypothesis rather than a conclusion, given N = 1 — is that shape-normalised spatial markers are the more defensible target. A single night captures *where* an individual's sleep oscillations are expressed almost exactly; capturing *how much* requires either many nights, or the deliberate removal of the global amplitude component that drives most of the night-to-night variance.

---

## References (Results & Discussion)

All references are listed in the Introduction and Methods reference lists. Those cited here and not previously listed:

Pascual-Marqui, R. D., Lehmann, D., Koukkou, M., Kochi, K., Anderer, P., Saletu, B., Tanaka, H., Hirata, K., John, E. R., Prichep, L., Biscay-Lirio, R., & Kinoshita, T. (2011). Assessing interactions in the brain with exact low-resolution electromagnetic tomography. *Philosophical Transactions of the Royal Society A*, 369(1952), 3768–3784. https://doi.org/10.1098/rsta.2011.0081

Purcell, S. M., Manoach, D. S., Demanuele, C., Cade, B. E., Mariani, S., Cox, R., Panagiotaropoulou, G., Saxena, R., Pan, J. Q., Smoller, J. W., Redline, S., & Stickgold, R. (2017). Characterizing sleep spindles in 11,630 individuals from the National Sleep Research Resource. *Nature Communications*, 8, 15930. https://doi.org/10.1038/ncomms15930

Ray, L. B., Sockeel, S., Soon, M., Deliens, G., Bobo, E., Rossion, B., & Peigneux, P. (2015). Expert and crowd-sourced validation of an individualized sleep spindle detection method employing complex demodulation and individualized normalization. *Frontiers in Human Neuroscience*, 9, 507. https://doi.org/10.3389/fnhum.2015.00507

---

<!-- 以下为内部工作清单, 非稿件正文, 投稿前请删除 -->

## 内部: 自审问题清单 / Self-audit of remaining concerns

以下条目是撰写过程中发现的、**尚未解决**的方法学隐患，供你决定是否在投稿前修复。与 §4.4 不同，这些不是"已声明的局限"，而是**可以修但还没修**的：

| # | 隐患 | 证据 | 建议修法 | 代价 |
|---|---|---|---|---|
| 1 | **YASA 全脑检测失效** | 中位 0.004/min，36.6% 零值，与 SSSM 通道级 r=−0.244 | 逐通道标定检测参数；或仅保留 SSSM 并声明；或改用其他检测器 | 中 |
| 2 | **计数类标记的底效应** | SSSM ρ(Mean,CV)=−0.951；SW −0.864 | 改用方差稳定变换（√count / log1p）或限定密度>阈值的通道后重算 CV | 低（分钟级） |
| 3 | **PAC 动态范围被压缩** | 中位 MI 0.00134，全脑仅 1.16× 跨度；强耦合正对照 0.0025；**无阴性对照** | 补阴性对照（相位/幅度独立）以确定估计器下限；改为分期内（N2/N3）计算 | 低（阴性对照）/ 中（分期） |
| 4 | **CV 混淆非平稳漂移** | delta ρ=−0.412*、beta +0.383*、SW −0.345* | 先对夜晚序号去趋势再算 CV；或同时报告去趋势前后 | 低 |
| 5 | **M5 仅用每夜 10% 数据** | stride=10 ≈53 min/8.8 h | 改 stride=1 | **高（~15h）** |
| 6 | **噪声协方差为 ad-hoc 对角阵** | `make_ad_hoc_cov()` | 由静息段估计经验协方差 | 中 |
| 7 | **Part II 全流程无分期** | 设计选择 | 至少做敏感性分析：仅 N2+N3 重算关键 CV | 中 |
| 8 | **频段边界不一致** | M1 delta 上限 4.5 Hz vs M5 用 4 Hz；M2b 带通 0.5–35 Hz | 统一频段定义 | 低 |
| 9 | **参考方案混用** | M1/M4 平均参考；M2/M2b/M3 顶点参考；M5 投影器 | 已在 Methods 列表说明；Results 需提醒可比性 | 低 |
| 10 | **全头断档未系统筛查** | N38 实测 51.8% 恒零；23/90 单通道文件有缺档 | 全数据集筛查 + 决定排除或插值 | 中 |
| 11 | **记录数 ≠ 夜晚数** | 92 记录 / 88 夜晚；27/34/95 多段 | 已声明；建议按夜合并后重算做敏感性分析 | 中 |
| 12 | **单被试** | 无法给出组间对比 | 无法修复（数据固有）；已在 §4.6 声明 | — |

**建议优先修 #2、#4、#3的阴性对照**（均为分钟级，且直接影响 Table 2 与 §4.4 的可解释性）；#1 需你决定是否保留 YASA 这一路；#5 成本最高但方法学收益也最大。
