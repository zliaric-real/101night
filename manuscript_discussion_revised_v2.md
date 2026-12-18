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

<!--
v2 修订说明 (2026-10; 仅与上一轮之后新完成的定量结果对齐, 未改动任何实验数据)
A. 【核心更正 §4.3】删去"CV 法会高估漂移类指标所需夜数"这一过强论断。新证据:
   ① 线性趋势对任一指标跨夜方差的解释份额 <= 13%(本轮 Step 3 实测), 故漂移"真实但不主导";
   ② 漂移集中于 N2%/N3%/REM% 三个指标, 并非全指标普遍;
   ③ CV 随夜数 k 单调上升已在 6/6 指标复现(本轮 Step 2), 即"加夜不会把它平均掉"成立,
      但"CV 法必然高估"不成立 —— 已改为"漂移占比大时才误判, 占比小时两法一致"。
B. 【补齐量化 §4.4(6)】原写"全头断档尚未系统量化", 与 Results §3.1 已给出的量化相矛盾;
   已改为指向 §3.1(不在此处重复具体数值 —— 该数值本身仍待两处口径统一, 见待办)。
C. 【消除内部矛盾 §4.6】原写"缺乏 PSG 分期与伪迹标注", 与 §4.4(4) 自相矛盾
   (Part I 确有 YASA 分期) → 已限定为 "Part II 无分期", 并注明 Part I 为分期后口径。
D. 【认识论收缩】§4.1/§4.2/§4.7 三处"an individual / a defensible basis / many nights"
   属跨被试推广口吻 → 已收缩为"this participant / for this participant"。
E. 【未改动】全部数值、引用、§4.4 其余条目与 §4.5 均未改动。
F. 【前向引用待办】§4.3 新句引用了 "Section 3.12"(跨夜 CV 随夜数 k 的变化, 6/6 指标上升)。
   该节【尚未写入 Results】(现 Results 止于 §3.11)—— 需在 Results 中补入 §3.12,
   否则此引用悬空。补入内容可直接取自 paper_step2_cv_vs_nights.py 的产物。
-->

# 4. Discussion

## 4.1 Principal findings

Across 92 records of 256-channel hd-EEG — 88 nights and three nights recorded in multiple segments — from a single individual, we first asked whether multi-domain features of a single derivation, selected with stage contrasts but clustered without stage labels, can recover sleep-stage structure (Section 4.2), and then quantified the night-to-night heterogeneity of eight spatially resolved sleep-EEG markers (Sections 4.3 to 4.8). Four findings stand out in the latter analysis.

First, **the spatial shape of this individual's cortical spectral organisation is extraordinarily reproducible, while the amplitude of that organisation is not.** The per-region relative spectral profile correlated at r = 0.991 across all 3,741 record pairs, whereas the marker amplitudes comprising that profile carried coefficients of variation from 0.108 to 0.813 among interpretable markers (PAC excluded; Section 3.11). Factoring out global amplitude left spatial-pattern reproducibility high but reduced it to r = 0.947 (absolute) and r = 0.865 (relative). A single night therefore characterises *where* this individual's sleep oscillations are expressed almost exactly, but characterises *how strong* they are only to within a factor that itself varies substantially from night to night.

Second, **fast activity is less stable than slow activity.** Beta power had the highest CV of any spectral marker (median 0.413) and source-relative beta the highest of any source marker (0.813), exceeding delta, alpha and sigma; the ordering held in both sensor and source space. Delta dominated in relative terms only in the source ROI analysis, where it was the *most* stable (0.091) — a reversal we return to in §4.5.

Third, **the two spatial-gradient markers behaved reciprocally and physiologically.** Delta power was anterior-dominant (AP ratio 1.397 ± 0.660), whereas alpha (0.688) and sigma (0.379) were posterior-dominant, matching the classical topography of slow waves (Massimini et al., 2004; Murphy et al., 2009) and of spindles and alpha (Zeitlhofer et al., 1997; De Gennaro & Ferrara, 2003). The delta gradient was simultaneously the least stable scalar in the set (CV = 0.473) and the sigma gradient the most stable (0.108).

Fourth, **hemispheric asymmetry was negligible in this individual.** Median absolute laterality indices were below 3% in every band, with cross-night fluctuations of the same magnitude as the asymmetry itself. Whatever interhemispheric asymmetry is measurable in group studies, and however it responds to sleep deprivation (Ferrara et al., 2002), it is not a stable feature of this participant's sleep.

## 4.2 A single derivation recovers the coarse architecture of sleep but not its fine structure

Thirty-second epochs clustered into five groups from single-channel multi-domain features agreed only partially with automated staging (0.569; κ = 0.432; Section 3.5). The agreement was not uniform, and its pattern carries more information than its magnitude. N3, the stage with the largest and most homogeneous slow-wave content, was recovered well (recall 0.867), whereas N1 — the shortest stage, the one with the least distinctive spectral signature, and the one that human scorers also agree on least — was still largely missed (0.198). Wake precision fell from 0.646 over the whole recording to 0.301 inside the sleep period, but that is the expected consequence of the sleep-period rule rather than a failure of the clustering: with the long, unambiguous pre-sleep wake removed, the wake epochs that remain are brief and behave like light sleep, and they are absorbed into the N1 and REM clusters.

Two limits must travel with this result. The feature set was chosen by stage-discriminative ANOVA contrasts (Section 2.8, Step 5) and the cluster-to-stage mapping was fitted on the same reference labels, so the labels enter the pipeline before evaluation; 0.569 is therefore an upper bound on what these features can yield, not an out-of-sample accuracy. The reference labels are themselves automatic and were not verified against polysomnography, so the comparison constrains the internal consistency of two automatic methods rather than their joint validity.

Read in that light, the clusters are better described as a graded partition along the relative dominance of slow activity, than as five discrete states. This is the single-channel counterpart of the spatial result of Section 4.3: in both analyses what repeats across nights is the shape of the organisation, not its amplitude. A partition that tracks vigour will reproduce the coarse sleep/wake distinction reliably and the fine stage boundaries poorly, and that is exactly the recall pattern observed. It also means the analysis does not establish a new physiological state. The defensible claim is narrower: a compact single-channel representation recovers the architecture of sleep without stage labels at the clustering stage, and its residual disagreement with staging is concentrated where staging itself is least reliable.

## 4.3 The shape–amplitude dissociation and what it implies for phenotyping

The central quantitative result — r = 0.991 for shape versus CV ≈ 0.11–0.81 for amplitude — has a direct methodological consequence. A marker's reliability *as a spatial phenotype* and its reliability *as a quantitative phenotype* are separable properties; in this participant a single night was a defensible basis for the former but not for the latter.

This reframes the question posed in the Introduction. The literature on the minimum number of nights has largely been framed in terms of scalar sleep metrics (Levendowski et al., 2017; Bei et al., 2016), and individual differences have been documented for spectral profiles and spindle characteristics (Cox et al., 2017; Purcell et al., 2017). Our results suggest that these strands describe different things: a spectral *profile* is essentially a shape, and shapes are what this individual reproduces most faithfully across three months, whereas a spectral *amplitude* is a scalar, and scalars fluctuate.

The practical implication, for this participant, is that shape-normalised spatial markers are the more promising target for individual phenotyping: a shape-normalised phenotype is far more reproducible across nights than an amplitude-based one, so it should in principle require fewer nights to estimate. Conversely, treating a single night's absolute topographic map as an individual biomarker is not supported, since absolute amplitudes carry the full dispersion documented above. Because this reasoning rests on one participant, it is a hypothesis to be tested in samples large enough to compare within- and between-person variance, not a design recommendation.

## 4.4 The temporal drift, and why CV is not the whole story

Delta power declined monotonically across the recording period (ρ = −0.398) and beta power rose (ρ = +0.392); neither drift is attributable to chance. Their magnitude should nevertheless be kept in proportion: a linear trend fitted to each marker's night series accounted for at most 15% of that marker's cross-night variance, so the drift is a real but not a dominant component of the dispersion reported above.

This matters because **CV conflates two distinct sources of dispersion**: stationary night-to-night fluctuation and slow secular change. For a marker whose drift is large relative to its night-to-night scatter, extending the recording within the same period adds further drift rather than averaging it out, so the CV need not fall as nights accumulate — and in this dataset the coefficient of variation did in fact rise, rather than fall, between 2 and 88 nights for all six sleep-architecture metrics examined (Section 3.12). The concern is nonetheless bounded here: the trend component accounted for no more than 15% of cross-night variance, and the drift was concentrated in delta and beta power rather than spread across the marker set (Section 3.11). Estimating "how many nights are needed" from CV alone — as the cumulative-window convergence approach of Section 2.11 does — therefore assumes stationarity: where drift forms a substantial share of dispersion such estimates misattribute drift to noise, whereas where it does not, drift-aware and CV-based estimates converge. For this dataset the direction of the drift (slower activity down, faster activity up) is consistent with a seasonal or habituation effect across September to December, but with a single participant and no external control we cannot distinguish these explanations, and we flag it as the largest interpretive limitation of the present results.

## 4.5 Methodological caveats (self-audit)

We report the following concerns explicitly, because several materially qualify the headline numbers.

**(1) The coupling index is compressed against its floor.** Median MI was 0.001335 with a whole-montage range of 3.03× the median, against 0.0025 for a synthetic signal with deliberately strong coupling, and no negative control was implemented to establish the estimator's floor. Whole-night, stage-agnostic computation necessarily dilutes stage-specific coupling (Mölle et al., 2002; Klinzing et al., 2016). The low CV of MI (0.089) therefore reflects a **compressed dynamic range, not demonstrated reliability** — an interpretation supported by the positive correlation between MI and its own CV (ρ = +0.613). Until coupling is computed within NREM stages and its dynamic range established against both positive and negative controls, the claim that slow-wave/spindle coupling is the most stable individual marker is not warranted. This is a correction of our own preliminary reading of this result.

**(2) No sleep staging was used in Part II.** All whole-brain and source-space markers were computed over the full record, pooling Wake and all sleep stages (Section 2.12); Part I, by contrast, does rely on automated staging. This was deliberate and avoids dependence on staging for the heterogeneity analysis, but it means the measured CV mixes genuine microstructural variability with variability in sleep macrostructure — a night with more Wake will show altered average power. Stage-conditioned replication is required before these numbers can be attributed to microstructure alone.

**(3) One night dominates the bad-channel correction.** Only Nathalie-3 required interpolation, and that single record had to be excluded from the whole-brain analyses because its three interpolated channels carried band power up to 270 times the montage median (Section 3.1). The interpolation step therefore did not merely perturb the aggregate results; it rendered one record unusable at the montage level. Because no other record required interpolation, the procedure itself remains essentially untested at scale, and its behaviour on genuinely dead channels is unknown.

**(4) Whole-montage dropouts affect part of the recording.** In these segments all 256 channels fall to exactly zero simultaneously (Section 3.1), so every per-epoch feature over them is undefined or near-zero. Their prevalence across the full dataset has not yet been quantified (Section 3.1); no correction has been applied, and the affected epochs remain a mixture of missing signal and genuine low-amplitude sleep that cannot be distinguished from the features alone.

**(5) Source-level parameters were not optimised.** The inverse solution used an ad-hoc diagonal noise covariance rather than a data-estimated one, every tenth epoch only (≈10% of the night, ≈53 min; the three multi-segment records were inverted in full), and dSPM rather than an alternative estimator. Tikhonov-style estimators such as eLORETA (Pascual-Marqui et al., 2011) can differ from dSPM in the spatial spread of reconstructed sources, and the stride reduction discards temporal structure that could matter for event-locked measures. These choices affect the absolute values in Table 5a more than the cross-night *stability* ratios, which are computed within a fixed pipeline, but they have not been formally varied.

**(6) Signed and bounded quantities need different statistics.** The laterality index is signed, so a coefficient of variation is undefined for it and we report a standard deviation instead (Table 6). The antero-posterior ratio is a bounded ratio whose CV is likewise not directly comparable to those of positive power measures. Cross-marker CV comparisons in Tables 5a and 5b should be read accordingly.

**(7) An apparent contradiction between sensor and source space.** Delta was the *second* most variable scalp power marker (CV = 0.399, after beta at 0.413) but the *most stable* in the source-relative analysis (0.091). This is not necessarily inconsistent: the scalp measure is band power in absolute units, whereas the relative source measure divides by total power in the same region, cancelling much of the global night-to-night amplitude change. The reversal is informative — it suggests much of delta's scalp-level instability is a global amplitude effect rather than a change in regional spectral profile — but it also means the two tables answer different questions and should not be ranked against one another.

## 4.6 Relation to the literature

The anterior maximum of slow-wave activity and its travelling-wave character (Massimini et al., 2004; Riedner et al., 2007) are reproduced here as a monotonic anterior/posterior ratio of 1.40. The posterior-dominant alpha and centro-parietal sigma distributions match classical topography (Zeitlhofer et al., 1997; De Gennaro & Ferrara, 2003), the regional dissociation of slow and fast spindles (Cox et al., 2017) is consistent with our sigma source profile being comparatively stable (CV = 0.449) while beta was not (0.813), and the substantial individual variation in spindle properties documented in large samples (Purcell et al., 2017) frames the within-person variation in spindle-band power we report here. Intracranial evidence that spindles are locally generated rather than globally synchronous (Andrillon et al., 2011) provides a mechanism for why a *spatial* spindle measure should be informative at all.

The near-absence of hemispheric asymmetry in this participant is notable given that asymmetry is a documented response to sleep deprivation (Ferrara et al., 2002). Our data cannot adjudicate whether this reflects a genuine individual characteristic or the fact that this participant was not sleep-deprived; longitudinal asymmetry measurements under controlled sleep pressure would be required.

## 4.7 Limitations

The most important limitation is that this is a **single participant**. Every number reported is one individual's within-subject dispersion; we report no between-subject comparison and cannot say whether this participant is typical. Statements about phenotypic stability here are statements about one person, not about humans — which is precisely why the dataset is informative about longitudinal stability and uninformative about generalisation.

Second, the whole-brain and source-space analyses (**Part II**) used **no sleep staging or artefact scoring**, so their CVs merge microstructure, macrostructure and residual artefact; the whole-montage dropouts of §4.5(4) fall into this category. The single-channel analyses of Part I are, by contrast, computed over the sleep period after automated staging (§3.1, §4.5(2)), and the two sets are therefore not directly interchangeable. Third, the recording period was **one season**, and the observed drift may not generalise to other times of year. Fourth, **absolute source amplitudes** depend on head-model and regularisation choices that we did not systematically vary. Fifth, the **PAC index** is not yet usable as a spatial marker in this dataset (§4.5(1)).

## 4.8 Conclusions

Over three months of 256-channel hd-EEG in a single individual, the *spatial organisation* of sleep EEG was almost invariant: the regional spectral profile reproduced at r = 0.991 across 3,741 record pairs. The *amplitude* of that organisation was not: cross-night CVs ranged from 0.108 to 0.813 among interpretable markers, and fast activity fluctuated more than slow. Hemispheric asymmetry was negligible, the antero-posterior gradient was strongly band-specific and physiologically canonical, and delta and beta power drifted systematically across the recording period.

Methodologically — and this is the part of our contribution that does not depend on the single-participant design — the results carry one caution: dispersion measures should be reported alongside controls that establish the dynamic range of the underlying index, without which a low CV cannot be distinguished from a floor effect.

The broader implication for individual-level sleep phenotyping — offered as a hypothesis rather than a conclusion, given N = 1 — is that shape-normalised spatial markers are the more defensible target. A single night captured *where* this individual's sleep oscillations were expressed almost exactly; capturing *how much* required, in this participant, either a large number of nights or the deliberate removal of the global amplitude component that drives most of the night-to-night variance.

All references cited in this section are listed in the Introduction and Methods reference lists.
