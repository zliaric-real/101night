# Methods 解释性说明（从 my_manuscript_method.md 移出）

本文件集中记录 Methods 中移出的设计理由、防错考虑、结果解读与局限说明，供写作与审稿回复参考。正文 `my_manuscript_method.md` 仅保留客观流程、参数与判定规则。条目按原 Methods 小节编号对应。

## 2.1 Dataset

- ... so every night-level statistic is computed per night rather than per file.

## 2.1.1 Electrode nomenclature and reference

- The EGI HydroCel GSN 256 system does not map one-to-one onto the 10–20 system, so channel labels in this dataset require explicit verification rather than assumption.
- The channel labelled VREF ... was identically zero across the entire recording ..., which can only occur if it is the reference.
- E81 ... also exhibits the lowest variance of all 256 scalp channels, consistent with its proximity to the reference point.
- E21 ... corresponds to Fz, not Cz (see Fig. S1).
- All channel-to-position assignments in this manuscript use the verified manufacturer coordinates rather than the MNE-Python standard GSN-HydroCel-256 template, whose positions are a rescaled version of the same net.
- The ocular channel used throughout is E248 ..., validated by its characteristic electro-oculographic waveform.

## 2.2 EEG Acquisition and Preprocessing

- ... applied in 5-minute blocks and concatenated, so that the full night is never held in memory at the native rate.
- ... performed on a 1–40 Hz copy of the resampled data so that slow drifts do not bias the statistics while the band remains aligned with the global analysis band-pass below.
- A 0.1 Hz high-pass was retained because it matches the spectral range used by the deep-learning event detector.
- ... no independent-component or regression-based artefact removal was applied, so residual ocular and muscular artefact is retained in that signal [20].
- ... processed nights were cached as float32 .fif files to avoid repeated computation.

## 2.3 Bad-Channel Detection

- Because artefact-contaminated channels inflate apparent cross-night variability, a conservative bad-channel detector was developed with the explicit design goal of minimising false positives (i.e. of never discarding a valid electrode). The procedure is related in spirit to the PREP pipeline [21] but adapted to the present dataset, whose reference scheme produces a characteristic and easily mislabelled pattern.
- Two design choices were necessary:
  - The variance criterion is deliberately one-sided. The channels with the lowest variance were consistently vertex-adjacent. Because the vertex is the hardware reference, channels near it are legitimately attenuated, and a two-sided criterion would systematically mislabel them as defective.
  - The low-correlation criterion is gated on variance. Low-amplitude channels necessarily have a lower signal-to-noise ratio and therefore a lower correlation with their neighbours. Without the variance gate, vertex-adjacent channels were repeatedly flagged; with the gate, only genuinely flat channels remained.
- The number of interpolated channels was capped at 13 per night (5% of 256) to bound the influence of any single detection step.

## 2.4 Cross-Night Coefficient of Variation

- Because this ratio is undefined or unstable when the mean approaches zero, it was applied only to strictly positive markers, and for the signed laterality index, whose mean may cross zero, the standard deviation is reported instead.

## 2.5 Automated Sleep Staging

- Because the overnight recordings invariably began before sleep onset, a sleep-period detection procedure was applied.
- ... this 5-minute (10 × 30 s) criterion was chosen empirically to exclude the pre-sleep preparation period while retaining all sleep architecture.
- ... so that terminal wake was excluded as well.
- ... rather than trimmed, so that a genuinely fragmented, insomnia-like night is retained rather than discarded.

## 2.6 Characteristic-Wave Detection with SSSM

- This yields a window count rather than a merged event count, so a spindle spanning two adjacent windows contributes two counts.
- [Note: SSSM is currently at the preprint stage; a formal citation will be added upon publication.]

## 2.7 Sleep Cycle Analysis

- Nights recorded in more than one segment (nights 27, 34 and 95) were excluded, because joining segments across acquisition gaps introduces artificial boundaries into any within-night temporal measure.
- Because the number of peaks returned by such a procedure is not by itself evidence for a periodic process, observed peak counts were compared, night by night, with 200 phase-randomised surrogates of the same series processed identically.
- These results are reported in the Supplementary Material and are not used as evidence in the main text.

## 2.9 Preprocessing Pipeline for Clustering

- ... to reduce the skewness inherent in power distributions.
- Pairwise Pearson correlations were computed on a random subsample of 5,000 epochs (for computational efficiency).
- To ensure that selected features capture differences across sleep stages rather than noise, ANOVA F-tests (p < 0.001) were performed on eight stage-pair contrasts.
- Feature families differ widely both in scale and in the number of variables they contribute: spectral power yields five band values per channel, whereas the tsfresh library contributes several hundred descriptors per channel. Standardising the pooled vector would therefore allow the largest families to dominate the representation.
- ... so that every family contributes on an equal footing irrespective of how many variables it contains.
- ... so that epochs are compared on the shape of their feature profile rather than on its overall magnitude.

## 2.10 Optimal Cluster Number Determination (Elbow Method)

- Because AASM defines five stages, k = 5 was also evaluated as a theory-driven candidate. The inertia curve flattens between k = 5 and k = 6, so the elbow does not identify a single value unambiguously; the theory-driven candidate k = 5 was therefore adopted and carried forward to the final fit.

## 2.11 K-Means Clustering

- Agreement measures how closely two automatic partitions coincide; it does not establish that either is correct.

## Part II — Whole-Brain and Source-Space Analyses

- ... so the quantities mix wake and all sleep stages.
- ... so residual ocular and movement artefacts remain.
- ... and therefore uses slightly different band edges. [2026-12-25 更新：全研究已统一为 delta 0.5–4、theta 4–8、alpha 8–12、sigma 12–16、beta 16–30 Hz；源空间相对功率分母改为五带之和（0.5–30 Hz），与电极级一致；旧源空间分母 0.5–40 Hz 已弃用]

## 2.12 Whole-Brain Spectral Power Topography

- [2026-12-25 通道数核对] PSD 段原写 256 导，与“排除 30 重导后 226 导用于全部已报告分析”不一致；正文改为 226 导（tensor 形状 ×226）。注：底层计算与存储的 PSD tensor 仍为 256 导，保留的 226 导数值与按 226 导逐导估计等价（PSD 逐导计算；平均参考在全部缓存 256 导上完成）。
- [2026-12-25 删段] 原句：Four of the ten target markers derive directly from this tensor: slow-wave activity (SWA), taken as delta-band power; spindle expression measured spectrally, taken as sigma-band power; and the state-conditioned topographies, which apply the same tensor to the epochs of a given stage or cluster. —— 属于对 Part I 指标体系的回顾性说明，不构成 Part II 方法步骤，已删除。

- The spectral tensor and stored per-electrode values were still computed for all 256 electrodes. [2026-12-25: 该句仅说明底层存储（CV_Scalp/Nightly_Scalp）保留 256 导；所有正文头皮地形图（含 5×5 分期/簇图）均按 226 导作图、30 重导以灰点标出，故方法正文删去此句]
- For the topographic analysis an average reference was applied to the cached data, because a vertex-referenced montage renders the power at the vertex itself identically zero and thereby distorts scalp maps.
- Temporal beta and sigma hotspots in this dataset reflect temporalis and masseter EMG rather than cortical activity. The whole-brain and source-space analyses therefore used data in which this myogenic contribution had been removed in two steps.
- ... by the median across all 30-second epochs of that night — the same robust summary as in the source-space analysis — because brief movement artefacts can inflate a mean.
- The two forms are reported side by side because they separate a change in spectral profile from a change in total power.
- ... and depend only on the spectral shape.
- ... to ask whether the cross-night heterogeneity of the whole-brain spectrum depends on how states are defined.
- ... As the number of contributing nights differed among states ...
- The k-means partition was built from a feature set restricted to stage-discriminative features, so the two partitions are not independent; their comparison tests whether the heterogeneity is tied to one particular state definition rather than whether two independent methods agree.

## 2.13 Phase–Amplitude Coupling between Slow and Spindle Bands

- ... delta band (0.5–4 Hz) ... [2026-12-25：全研究 delta 已统一为 0.5–4 Hz，不再是例外]

## 2.14 Hemispheric Asymmetry and Antero-Posterior Gradient

- Because LI is signed, its cross-night dispersion is reported as a standard deviation rather than a coefficient of variation, which would be undefined for a quantity whose mean may approach zero.

## 2.15 Source-Space Analysis

- Because the forward solution is identical across nights, it was computed once and stored for reuse.
- MNE-Python represents this reference as a projection applied to the signals at analysis time rather than as a permanent change to the recording, and an EEG inverse operator cannot be computed unless the data carry such a projection; the forward solution was therefore built from information carrying the same projection for the same 226 electrodes, so that the two remain consistent.
- ... this decimation bounds memory and computation, while the spectral estimate for each selected epoch still uses the full 30-second segment.
- Because the sign of that normal depends on the vertex ordering of the surface mesh and is not consistent within a region, source time courses were sign-aligned within each region before averaging (a mean-flip aggregation), which reduces cancellation between sources with opposing orientations.
- ... the atlas covers the cortical mantle only, and subcortical structures are not represented.
- ... which is less sensitive than the mean to brief movement artefacts.
- Both are reported because they separate a shift in spectral profile from a change in total power.

## 2.16 Cross-Night Heterogeneity of Sleep Metrics

- [2026-12-23 简化] 空间模式复现由 4 个变体减为 2 个：保留 rel_profile（源空间 68×5 相对功率）与 abs_raw（源空间 68×5 未归一化绝对功率）；abs_spatial 与 rel_spatial（逐带跨区归一化）不再在正文报告，数值仍保留在 `part2_heterogeneity_87nights.xlsx` 作内部诊断。
- 原 4 变体说明中的后两项 rationale：abs_spatial = 绝对功率逐带除以该带跨区均值；rel_spatial = 相对功率逐带除以该带跨区均值；用于剥离整体幅度、仅保留带内空间形状。
- ... a few artefact-prone locations can still generate extreme values, so each scalp marker is summarised by the median coefficient of variation over spatial locations, with the maximum reported separately.
- ... for the relative measures the five fractions of a location sum to one, so their dispersions are coupled and are read as a description of spectral-shape variability rather than as five independent markers.
- ... and the analysis reports how dispersion changes with k rather than a single minimum number of nights.
- Because the windows are specified by the data rather than drawn at random, the procedure requires no resampling.
- These values are scoped to this individual and are not a prescription for how many nights a future study should record.

## 2.17 Residual-EMG Sensitivity Analyses

- 2026-12-28：新增两项残余肌电敏感性分析（状态内 beta CV/空间格局 + 逐夜直接 EMG 频带相关），用于 §4.7 肌电段。**直接指标**：原始 `.mff` 记录为 250 Hz（Nyquist 125 Hz）全带宽；直接解析 `signal1.bin` 块，取 32 个侧颞–面颊导（LEFT_REF+RIGHT_REF）每 30 s epoch 的 30–45 Hz Welch 功率中位数（µV²），同时保存 30–40、40–45 与原始 16–30 Hz 作为敏感性指标；未使用 flags/被排除导残余 beta 作为代理（该早期版本已废弃）。状态内相对 beta CV 采用与 Table 5a 相同的“先跨 epoch 中位数绝对功率再五带归一”口径；§2.12 的 epoch-mean 相对功率地形图口径用于状态空间相似性 r。

## 2.18 Software and Reproducibility

- ... was added because whole-night 256-channel processing approaches the available 32 GB of system memory.

## 2.13 Phase–Amplitude Coupling between Slow and Spindle Bands

- 2026-12-27：按用户要求补充 NREM 分期分层 MI。PAC 改在肌电清洗后 226 导、87 夜上计算（与 Part II 其他标记一致；旧版未清洗 256 导数字废弃）。正对照明确为 1 Hz 慢波 + 0.3×14 Hz 受 1 Hz 相位调制（深度 0.9）的复合信号，经同一滤波/Hilbert/18-bin 链得 MI = 0.078（旧版记 0.0025 与所写定义不符，已更正）。负对照为 epoch 内 sigma 幅度 8 次随机循环移位（3–27 s）；统计为跨夜配对 Wilcoxon 符号秩检验。
- 设计理由：慢–纺锤耦合具有分期与相位特异性 [11,12]，仅做全夜平均会掩盖阶段差异；但 30 s epoch 中位数 MI 仍受估计器底线与替代零分布阶段偏差影响，只能作为可行性探针，不能当作稳定个体标记。

## Editorial notes

- [cz2] 须详细了解
