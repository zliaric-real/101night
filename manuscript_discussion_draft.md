# 4. Discussion

## 4.1 Principal findings

Across 92 consecutive nights of 256-channel hd-EEG from a single individual, we quantified the night-to-night heterogeneity of eight spatially resolved sleep-EEG markers. Four findings stand out.

First, **the spatial shape of an individual's cortical spectral organisation is extraordinarily reproducible, while the amplitude of that organisation is not.** The per-region relative spectral profile correlated at r = 0.983 across all 4,186 night pairs, whereas the marker amplitudes that comprise that profile carried coefficients of variation from 0.09 to 1.23. When the global amplitude was factored out, spatial-pattern reproducibility remained high but fell to r = 0.939 (absolute) and r = 0.848 (relative). A single night therefore characterises *where* an individual's sleep oscillations live almost perfectly, but characterises *how strong* they are only to within a factor that varies substantially from night to night.

Second, **fast activity is less stable than slow activity.** Beta power had the highest CV of any spectral marker (median 0.492) and source-relative beta the highest of any source marker (0.854), exceeding delta, alpha and sigma. This ordering held in both sensor and source space. By contrast, delta dominated in relative terms only in the source ROI analysis, where it was the *most* stable (0.108) — a reversal we return to in §4.4.

Third, **the two spatial-gradient markers behaved reciprocally and physiologically.** Delta power was anterior-dominant (AP ratio 1.448 ± 0.768), whereas alpha (0.681) and sigma (0.379) were posterior-dominant, matching the classical topography of slow waves (Massimini et al., 2004; Murphy et al., 2009) and of spindles and alpha (Zeitlhofer et al., 1997; De Gennaro & Ferrara, 2003). The delta gradient was simultaneously the least stable scalar in the whole set (CV = 0.531); the sigma gradient was the most stable (0.110).

Fourth, **hemispheric asymmetry was negligible in this individual.** Median absolute laterality indices were below 3% in every band, with cross-night fluctuations of the same magnitude as the asymmetry itself. Whatever interhemispheric asymmetry is measurable in group studies, and however it responds to sleep deprivation (Ferrara et al., 2002), it does not constitute a stable feature of this participant's sleep.

## 4.2 The shape–amplitude dissociation and what it implies for phenotyping

The central quantitative result — r = 0.983 for shape versus CV ≈ 0.1–1.2 for amplitude — has a direct methodological consequence. A marker's *reliability as a spatial phenotype* and its *reliability as a quantitative phenotype* are separable properties, and single-night topographic maps are a defensible basis for the former but not the latter.

This reframes the question posed in the Introduction. The literature on the minimum number of nights has largely been framed in terms of scalar sleep metrics (Levendowski et al., 2017; Bei et al., 2016), and trait-like stability has been demonstrated for spectral profiles and spindle density across two or a few nights (Buckelmüller et al., 2006; Tucker et al., 2007; Cox et al., 2017; Purcell et al., 2017). Our results suggest that these two strands describe different things. A spectral *profile* is essentially a shape, and shapes are what this individual reproduces most faithfully across three months. A spectral *amplitude* is a scalar, and scalars fluctuate.

The practical implication is that spatially resolved markers may indeed support individual phenotyping with fewer nights than amplitude-based markers — but only if the phenotype is defined in shape-normalised terms. Conversely, treating a single night's absolute topographic map as an individual biomarker is not supported: two nights in the same person can differ by more than the between-person differences reported in group studies.

## 4.3 The temporal drift, and why CV is not the whole story

Delta power declined monotonically across the recording period (ρ = −0.412), beta power rose (ρ = +0.383), and slow-wave event density fell (ρ = −0.345). None of these drifts is attributable to chance.

This matters because **CV conflates two distinct sources of dispersion**: stationary night-to-night fluctuation and slow secular change. A marker with a strong monotonic drift will necessarily show an elevated CV, and adding more nights within the same period will not reduce it. Methods designed to estimate "how many nights are needed" from CV alone (including the bootstrap convergence approach of Section 2.11) implicitly assume stationarity and will therefore over-estimate the required number of nights for drifting markers, or misattribute drift to noise. For this dataset the direction of the drift — slower activity down, faster activity up — is consistent with a seasonal or habituation effect across September to December, but with a single participant and no external control we cannot distinguish these explanations, and we flag it as the single largest interpretive limitation of the present results.

## 4.4 Methodological caveats (self-audit)

We report the following concerns explicitly, because three of them materially qualify the headline numbers.

**(1) The YASA spindle channel did not work as intended.** YASA detected a median of 0.004 spindles/min, produced zero detections in 36.6% of night × channel cells, and its per-channel density was *negatively* correlated with SSSM (r = −0.244; night-level ρ = +0.066, n.s.). Preliminary testing on channel E21 alone had found YASA to behave plausibly after a 0.5–35 Hz band-pass was applied (≈171 detections/night), which is why it was included. Applied across the full 256-channel montage with per-channel adaptive thresholds, however, it does not index the same events as SSSM. **We therefore do not interpret `SpindleDensity_YASA` or its CV of 1.234 as a biological quantity**; it is reported for transparency and to document that detector disagreement in this dataset is not merely a matter of threshold sensitivity. The substantial literature documenting poor agreement between automated spindle detectors (Warby et al., 2014; Ray et al., 2015) is usually framed as disagreement in *event labelling*; our result is stronger — a near-complete failure of spatial agreement — and argues that spindle detectors validated on central derivations should not be assumed to transfer to dense-array montages without per-channel validation.

**(2) Count-based markers show a severe floor effect.** Across channels, CV was almost perfectly anti-correlated with detection rate for SSSM spindle density (ρ = −0.951) and slow-wave density (ρ = −0.864). Channels with few events fluctuate wildly in relative terms by construction. Consequently the CVs of the event-density markers (0.45–0.46) overstate heterogeneity, and they are not comparable to the CVs of continuous power markers. A rate-based or count-corrected dispersion measure (e.g. a variance-stabilising transform, or restriction to channels above a density floor) is the appropriate statistic and should replace CV in future analyses of this kind.

**(3) The coupling index is compressed against its floor.** Median MI was 0.001336 with a whole-montage range of only 1.155× the median, against 0.0025 for a synthetic signal with deliberately strong coupling. Whole-night, stage-agnostic computation necessarily dilutes stage-specific coupling (Mölle et al., 2002; Klinzing et al., 2016). The low CV of MI (0.093) therefore reflects a **compressed dynamic range, not demonstrated reliability** — an interpretation supported by the positive correlation between MI and its own CV (ρ = +0.501). Until coupling is computed within NREM stages and its dynamic range demonstrated against positive controls, the claim "slow-wave/spindle coupling is the most stable individual marker" is not warranted. This is a correction of our own preliminary reading of this result.

**(4) No sleep staging was used.** All markers were computed over the full record, pooling Wake and all sleep stages. This was deliberate (Section 2.12) and avoids dependence on automated staging, but it means the measured CV mixes genuine microstructural variability with variability in sleep macrostructure — a night with more Wake will show altered average power. Stage-conditioned replication is required before these numbers can be attributed to microstructure alone.

**(5) One night dominates the bad-channel correction.** Only Nathalie-3 required interpolation, so the effect of the interpolation step on the aggregate results is negligible (the largest change in any stability measure was 0.013). This is a positive finding about data quality; it also means the procedure is essentially untested by this dataset at scale.

**(6) Source-level parameters were not optimised.** The inverse solution used an ad-hoc diagonal noise covariance rather than a data-estimated one, every tenth epoch only (≈10% of the night, ≈53 min), and dSPM rather than a different estimator. Tikhonov-style localisation estimators such as eLORETA (Pascual-Marqui et al., 2011) can differ from dSPM in the spatial spread of the reconstructed sources, and the stride reduction discards temporal structure that could matter for event-locked measures. These choices affect the absolute values in Table 5 more than the cross-night *stability* ratios, which are computed within a fixed pipeline, but they have not been formally varied.

**(7) Signed and unbounded quantities need different statistics.** The laterality index is signed, so a coefficient of variation is undefined for it; we report a standard deviation instead (Table 4). Similarly the antero-posterior ratio is a bounded ratio, and its CV is not directly comparable to those of positive power measures. Cross-marker CV comparisons in Table 2 should be read with this in mind.

**(8) An apparent contradiction between sensor and source space.** Delta was the *most* variable relative marker in the scalp analysis (CV = 0.444) but the *most stable* in the source-relative analysis (0.108). This is not necessarily inconsistent: the scalp measure is band power in absolute units, whereas `Source_rel` is band power divided by total power in the same region, which cancels a large part of the global night-to-night amplitude change. The reversal is thus informative — it suggests that much of delta's scalp-level instability is a global amplitude effect rather than a change in the regional spectral profile — but it also means that the two tables answer different questions and should not be ranked against one another.

## 4.5 Relation to the literature

Our results align with, and extend, several established findings. The anterior maximum of slow-wave activity and its travelling-wave character (Massimini et al., 2004; Riedner et al., 2007) are reproduced here as a monotonic anterior/posterior ratio of 1.45. The posterior-dominant alpha and centro-parietal sigma distributions match classical topography (Zeitlhofer et al., 1997; De Gennaro & Ferrara, 2003), and the regional dissociation of slow and fast spindles (Cox et al., 2017) is consistent with the fact that our sigma source profile was comparatively stable (CV = 0.481) while beta was not (0.854). Intracranial evidence that spindles are locally generated rather than globally synchronous (Andrillon et al., 2011) provides a mechanism for why a *spatial* spindle measure should be informative at all.

The near-absence of hemispheric asymmetry in this participant is notable given that asymmetry is a documented response to sleep deprivation (Ferrara et al., 2002). Our data cannot adjudicate whether this reflects a genuine individual characteristic (an asymmetry-free phenotype) or the fact that our participant was not sleep-deprived; longitudinal asymmetry measurements under controlled sleep pressure would be required.

Finally, the reproducibility of the relative source profile (r = 0.983 over three months) is a considerably longer-baseline demonstration than the two-night stabilities that ground the "trait" literature (Buckelmüller et al., 2006; Tucker et al., 2007), and it is measured in source space rather than from a single derivation.

## 4.6 Limitations

The most important limitation is that this is a **single participant**. Every number reported is an individual's within-subject dispersion; we report no between-subject comparison, and we cannot say whether this participant is typical. Statements about phenotypic stability are statements about Nathalie, not about humans. This is inherent to the dataset, which is precisely why it is informative about longitudinal stability and uninformative about generalisation.

Second, the **lack of polysomnographic staging and of artefact scoring** means the CVs merge microstructure, macrostructure and residual artefact. Third, the recording period was **one season**, and the observed drift may not generalise to other times of year. Fourth, **absolute source amplitudes** depend on head-model and regularisation choices that we did not systematically vary. Fifth, the **PAC index**, as argued in §4.4(3), is not yet usable as a spatial marker in this dataset.

## 4.7 Conclusions

Over three consecutive months of 256-channel hd-EEG in a single individual, the *spatial organisation* of sleep EEG was almost invariant: the regional spectral profile reproduced at r = 0.983 across 4,186 night pairs. The *amplitude* of that organisation was not: cross-night CVs ranged from 0.09 to 1.23 and fast activity fluctuated more than slow. Hemispheric asymmetry was negligible, the antero-posterior gradient was strongly band-specific and physiologically canonical, and delta, beta and slow-wave markers drifted systematically across the recording period.

Methodologically, the results carry three cautions that we regard as the most transferable contribution of this work: (i) CV is not a valid dispersion statistic for event-count markers without correction for the count floor; (ii) spindle detectors validated on central derivations cannot be assumed to transfer to dense-array montages, and spatial agreement should be verified rather than assumed; and (iii) dispersion measures should be reported alongside a positive control that establishes the dynamic range of the underlying index, without which a low CV cannot be distinguished from a floor effect.

The broader conclusion for individual-level sleep phenotyping is that shape-normalised spatial markers are the more defensible target. A single night captures *where* an individual's sleep oscillations are expressed almost exactly; capturing *how much* requires either many nights or the deliberate removal of the global amplitude component that drives most of the night-to-night variance.

---

## References (Results & Discussion)

All references are listed in the Introduction and Methods reference lists. Those cited here and not previously listed:

Pascual-Marqui, R. D., Lehmann, D., Koukkou, M., Kochi, K., Anderer, P., Saletu, B., Tanaka, H., Hirata, K., John, E. R., Prichep, L., Biscay-Lirio, R., & Kinoshita, T. (2011). Assessing interactions in the brain with exact low-resolution electromagnetic tomography. *Philosophical Transactions of the Royal Society A*, 369(1952), 3768–3784. https://doi.org/10.1098/rsta.2011.0081

Purcell, S. M., Manoach, D. S., Demanuele, C., Cade, B. E., Mariani, S., Cox, R., Panagiotaropoulou, G., Saxena, R., Pan, J. Q., Smoller, J. W., Redline, S., & Stickgold, R. (2017). Characterizing sleep spindles in 11,630 individuals from the National Sleep Research Resource. *Nature Communications*, 8, 15930. https://doi.org/10.1038/ncomms15930

Ray, L. B., Sockeel, S., Soon, M., Deliens, G., Bobo, E., Rossion, B., & Peigneux, P. (2015). Expert and crowd-sourced validation of an individualized sleep spindle detection method employing complex demodulation and individualized normalization. *Frontiers in Human Neuroscience*, 9, 507. https://doi.org/10.3389/fnhum.2015.00507

---

## 自审问题清单 / Self-audit of remaining concerns

以下条目是本轮撰写过程中发现的、**尚未解决**的方法学隐患，供你决定是否在投稿前修复。与 §4.4 不同，这些不是"已声明的局限"，而是**可以修但还没修**的：

| # | 隐患 | 证据 | 建议修法 | 代价 |
|---|---|---|---|---|
| 1 | **YASA 全脑检测失效** | 中位 0.004/min，36.6% 零值，与 SSSM 通道级 r=−0.244 | 逐通道校验检测参数；或仅保留 SSSM 并说明；或改用其他检测器（如 A7、YASA 的 `spindles_detect` 配合逐通道阈值标定） | 中 |
| 2 | **计数类标记的底效应** | SSSM ρ(Mean,CV)=−0.951；SW −0.864 | 改用方差稳定变换（√count 或 log1p）或限定密度>阈值的通道后重算 CV | 低（分钟级） |
| 3 | **PAC 动态范围被压缩** | 中位 MI 0.00134，全脑仅 1.16× 跨度；强耦合对照 0.0025 | 改为分期内（N2/N3）计算，并报告阳性对照下的动态范围 | 中（需分期，但你要求绕开分期） |
| 4 | **CV 混淆非平稳漂移** | delta ρ=−0.412*、beta +0.383*、SW −0.345* | 先对夜晚序号去趋势（线性/季节）再算 CV；或同时报告去趋势前后的 CV | 低 |
| 5 | **M5 仅用每夜 10% 数据** | stride=10 ≈53 min/8.8 h | 改 stride=1 | **高（~15h）** |
| 6 | **噪声协方差为 ad-hoc 对角阵** | `make_ad_hoc_cov()` | 由静息段估计经验协方差 | 中 |
| 7 | **全流程无分期** | 用户明确要求 | 至少做敏感性分析：仅 N2+N3 重算关键 CV | 中 |
| 8 | **频段边界不一致** | M1 delta 上限 4.5 Hz vs M5 用 4 Hz；M2b 带通 0.5–35 Hz | 统一为同一频段定义 | 低 |
| 9 | **参考方案混用** | M1/M4 用平均参考，M2/M2b/M3 用顶点参考，M5 用投影器 | 在稿件中显式列表说明每模块所用参考（已在 Methods 说明，但需在 Results 中提醒可比性） | 低 |
| 10 | **单被试** | 无法给出组间对比 | 无法修复（数据固有）；已在 §4.6 声明 | — |

**我建议优先修 #2 与 #4**（分钟级成本，且直接影响 Table 2 的可解释性）；#1 需你决定是否保留 YASA 这一路；#5 成本最高但方法学收益也最大。
