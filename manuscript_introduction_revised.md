<!--
修订说明 (v3 — 逐句必要性审计后的精简)
沿用 v2 的四条意见落实 (篇幅/单被试收缩/删独立EEG段/通道级-源级拆分)，另做逐句审计:
  删: 纯过渡填充句 3 处 ("challenged on multiple fronts" / "not merely descriptive" /
      "Existing evidence is partial"); 与本文无关的模态罗列 (actimetry/刺激日志/梦境日记);
      "与记忆巩固的耦合" (本文不研究记忆); 方法学已成熟+3条方法文献 (属 Methods)。
  压: P1 分期指标枚举; P2 机制展开 -> 短尾句; P3 空间证据串只留与8标记直接对应的项;
      P4 合并重复; P7 重复表述; P9 双向意义。
  移除引用 4 条: Staresina(2015, 记忆巩固, 本文不涉及); Hämäläinen(1989)/Dale(2000)/
      Gramfort(2013) (方法学, 应出现在 §2 Methods)。
  保留: 通道级/源级拆分, 源级不适定 + 本项目实现限制披露, 单被试不可推广的收缩, 临床段。
  ⚠ 仍需同步: Results/Discussion 的 "minimum number of nights required" 类可推广口径。
-->

# 1. Introduction

Sleep occupies roughly one-third of human life and is essential for cognitive function, emotional regulation, and metabolic health. The gold standard for objectively characterising sleep remains overnight polysomnography (PSG), a multimodal recording whose staging metrics are derived principally from the electroencephalogram (Iber et al., 2007). Yet the vast majority of this research, from basic sleep physiology to large epidemiological cohorts, draws its conclusions from only one or two nights per participant. That practice rests on a largely untested assumption: that one or two nights adequately represent an individual's typical sleep phenotype.

The first-night effect—lighter, more fragmented sleep in an unfamiliar laboratory—has been recognised for over half a century (Agnew et al., 1966) and persists across the age spectrum (Ding et al., 2022). Yet even when it is neutralised by an adaptation night or home-based recording, night-to-night variability remains substantial: across 2–14 nights of home EEG, within-subject coefficients of variation (CV) reach 20–50% for sleep efficiency, stage proportions, and slow-wave activity (Levendowski et al., 2017; Bei et al., 2016). That variability is physiological rather than mere measurement noise.

A second, largely orthogonal dimension of the sleep phenotype—its spatial organisation—has received far less attention. The cardinal sleep oscillations are spatially structured rather than globally uniform: spindles show a centro-parietal maximum with dissociable slow and fast topographies (Zeitlhofer et al., 1997; De Gennaro & Ferrara, 2003; Cox et al., 2017) and are generated locally rather than synchronously across the cortex (Andrillon et al., 2011); slow waves predominate anteriorly and propagate as travelling waves (Massimini et al., 2004); spindle activity is phase-locked to the slow oscillation (Mölle et al., 2002; Klinzing et al., 2016); and interhemispheric asymmetry varies with sleep pressure (Ferrara et al., 2002). Two analytically distinct routes exist for capturing this structure, and they do not carry the same epistemic weight. At the **sensor level**, a dense electrode array increases spatial sampling directly, and the resulting topographies are measured quantities; a montage of six or so electrodes cannot resolve them. At the **source level**, cortical generators must be inferred through an inverse problem that is fundamentally ill-posed: group-level source modelling is established (Murphy et al., 2009; Riedner et al., 2007), but individual source maps cannot be validated against ground truth and remain, at best, exploratory.

Whether these spatial features stay stable within an individual across nights is essentially unaddressed—yet it is precisely this that decides whether they can serve as individual-level markers. A marker may be reliable in amplitude while its topography is labile, or vice versa, and only whole-brain recordings repeated in the same person can separate the two. High-density EEG (hd-EEG) supplies the necessary sampling density.

Sleep features are increasingly used to assess or predict individual outcomes, and sleep datasets are increasingly reused for downstream modelling. Protocols and datasets, however, differ widely in how many nights they record, from one to several weeks, and that number is seldom treated as a design variable in its own right. Whether such differences systematically bias estimates of an individual's sleep-feature level—and thereby degrade the reliability of the predictions built upon them—remains open.

A fundamental methodological question therefore emerges: how many nights are needed for a stable estimate of a given sleep feature, and does the answer depend on the feature? Levendowski et al. (2017) found one night sufficient for slow-wave and spindle activity but a two-night average better for most other biomarkers; such studies, limited to 2–14 nights, cannot address week-to-month variability. **Crucially, this question cannot be answered in general from a single participant**: individual variability is idiosyncratic, so a convergence rate measured in one person does not transfer to others. What a densely sampled single-subject dataset can provide is a description of how estimates converge within that individual—a reference point and a template for posing the question, not a prescription of how many nights a future study should record.

The **101 Nights** dataset (Regard and Dumas, 2023) provides an opportunity to do this. It comprises 101 consecutive nights of 256-channel hd-EEG from a single participant sleeping at home. To our knowledge it is the longest single-subject dense-array EEG sleep recording conducted, combining a duration of over three months with a spatial sampling density—256 channels against roughly six in standard PSG—that conventional designs cannot match.

We pursue four interconnected objectives. **First**, we characterise macro-architecture and night-to-night variability across the recording period using automated staging (YASA; Vallat and Walker, 2021). **Second**, we extract a multi-domain feature set from EEG and EOG (~1,688 features per 30-s epoch) and apply unsupervised K-means clustering (k = 5) to ask whether data-driven sub-states align with AASM staging or reveal novel structure. **Third**, we describe how each metric's estimate evolves as nights accumulate: rather than resampling nights at random, we compute metrics over cumulative windows that begin with the first two nights and grow one night at a time, tracking the mean and the CV—illustrating, for this participant, how quickly estimates settle and what variability persists. **Fourth**, we quantify the cross-night heterogeneity of the whole-brain phenotype with eight spatially resolved markers—(i) slow-wave activity topography, (ii) spindle expression from three estimators, (iii) slow-wave/spindle phase–amplitude coupling, (iv) hemispheric asymmetry, (v) antero-posterior gradient, (vi) slow-wave source distribution, (vii) spindle source distribution, and (viii) cross-night stability of the source distribution. Markers (i)–(v) are sensor-level and directly measured; (vi)–(viii) are source-level and, compounded here by a template head model, a diagonal noise covariance, and the use of a subsample of each night's data, are exploratory rather than definitive.

Exploiting the temporal depth and spatial sampling of 101 Nights, this study moves beyond group-level description toward a quantitative description of one individual's sleep phenotype: its variability, its spatial organisation, and the observational effort required to measure it. Because a single participant cannot establish generalizable design rules, our aims are deliberately modest: to provide an empirical reference for how convergence behaves in a densely sampled individual, and to test whether spatially resolved markers are more or less stable than conventional aspatial ones. Either outcome is informative—greater stability would motivate their evaluation in larger samples, while labile topographies would caution against treating single-night maps as biomarkers.

***

## References (Introduction)

Agnew, H. W., Webb, W. B., & Williams, R. L. (1966). The first night effect: an EEG study of sleep. *Psychophysiology*, 2(3), 263–266. https://doi.org/10.1111/j.1469-8986.1966.tb02650.x

Andrillon, T., Nir, Y., Staba, R. J., Ferrarelli, F., Cirelli, C., Tononi, G., & Fried, I. (2011). Sleep spindles in humans: insights from intracranial EEG and unit recordings. *Journal of Neuroscience*, 31(49), 17821–17834. https://doi.org/10.1523/JNEUROSCI.2604-11.2011

Bei, B., Wiley, J. F., Trinder, J., & Manber, R. (2016). Beyond the mean: a systematic review on the correlates of daily intraindividual variability of sleep/wake patterns. *Sleep Medicine Reviews*, 28, 108–124. https://doi.org/10.1016/j.smrv.2015.06.003

Cox, R., Schapiro, A. C., Manoach, D. S., & Stickgold, R. (2017). Individual differences in frequency and topography of slow and fast sleep spindles. *Frontiers in Human Neuroscience*, 11, 433. https://doi.org/10.3389/fnhum.2017.00433

De Gennaro, L., & Ferrara, M. (2003). Sleep spindles: an overview. *Sleep Medicine Reviews*, 7(5), 423–440. https://doi.org/10.1053/smrv.2002.0252

Ding, L., Chen, B., Dai, Y., & Li, Y. (2022). A meta-analysis of the first-night effect in healthy individuals for the full age spectrum. *Sleep Medicine*, 89, 55–63. https://doi.org/10.1016/j.sleep.2021.12.007

Ferrara, M., De Gennaro, L., Curcio, G., Cristiani, R., Corvasce, C., & Bertini, M. (2002). Interhemispheric asymmetry of human sleep EEG in response to selective slow-wave sleep deprivation. *Behavioral Neuroscience*, 116(6), 976–981. https://doi.org/10.1037/0735-7044.116.6.976

Iber, C., Ancoli-Israel, S., Chesson, A., & Quan, S. F. (2007). *The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications*. American Academy of Sleep Medicine.

Klinzing, J. G., Mölle, M., Weber, F., Supp, G., Hipp, J. F., Engel, A. K., & Born, J. (2016). Spindle activity phase-locked to sleep slow oscillations. *NeuroImage*, 134, 607–616. https://doi.org/10.1016/j.neuroimage.2016.04.031

Levendowski, D. J., Ferini-Strambi, L., Gamaldo, C., Cetel, M., Rosenberg, R., & Westbrook, P. R. (2017). The accuracy, night-to-night variability, and stability of frontopolar sleep electroencephalography biomarkers. *Journal of Clinical Sleep Medicine*, 13(6), 791–803. https://doi.org/10.5664/jcsm.6618

Massimini, M., Huber, R., Ferrarelli, F., Hill, S., & Tononi, G. (2004). The sleep slow oscillation as a traveling wave. *Journal of Neuroscience*, 24(31), 6862–6870. https://doi.org/10.1523/JNEUROSCI.1318-04.2004

Mölle, M., Marshall, L., Gais, S., & Born, J. (2002). Grouping of spindle activity during slow oscillations in human non-rapid eye movement sleep. *Journal of Neuroscience*, 22(24), 10941–10947. https://doi.org/10.1523/JNEUROSCI.22-24-10941.2002

Murphy, M., Riedner, B. A., Huber, R., Massimini, M., Ferrarelli, F., & Tononi, G. (2009). Source modeling sleep slow waves. *Proceedings of the National Academy of Sciences*, 106(5), 1608–1613. https://doi.org/10.1073/pnas.0807933106

Regard, N., & Dumas, G. (2023). *101 Nights — sleep and dream study* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.7860588

Riedner, B. A., Vyazovskiy, V. V., Huber, R., Massimini, M., Esser, S., Murphy, M., & Tononi, G. (2007). Sleep homeostasis and cortical synchronization: III. A high-density EEG study of sleep slow waves in humans. *SLEEP*, 30(12), 1643–1657. https://doi.org/10.1093/sleep/30.12.1643

Vallat, R., & Walker, M. P. (2021). An open-source, high-performance tool for automated sleep staging. *eLife*, 10, e70092. https://doi.org/10.7554/eLife.70092

Zeitlhofer, J., Gruber, G., Anderer, P., Asenbaum, S., Schimicek, P., & Saletu, B. (1997). Topographic distribution of sleep spindles in young healthy subjects. *Journal of Sleep Research*, 6(3), 149–155. https://doi.org/10.1046/j.1365-2869.1997.00046.x
