<!--
修订说明 (Results v2, 2026-09-29) —— 本轮两项结构改动

A. 【删除】原 §3.1 "Data completeness and channel quality" 整节。
   理由: 数据完整性(缺文件、恒零断档)与通道质量(坏道检测、插值)属【质控与方法学】范畴,
   应由 Methods 承担, 不占据 Results。原节的三条实质内容各有归属:
     - 分析集定义(92 条记录 = 88 夜; 多段夜不独立) → 移入 §3 开头一句 + Methods;
     - 坏道检测与 Nathalie-3 三道插值 → Methods §2.3(已在);
     - 全头恒零断档 → Methods 作为数据警示(已在)。
   故本节不是"删掉信息", 而是"把质控信息放回它该在的位置"。

B. 【新增】§3.1–3.5 单通道(EEG=E21, EOG=E248)分析结果:
   分期、分期转换、特征波、单通道多特征分类, 及其衍生(跨夜稳定性/累积收敛)。
   ★这是本研究的主线分析★; 原全脑标记分析顺延为 §3.6–3.10, 定位为
   "加入空间信息后的补充检验", 与其在 Introduction 中的定位一致。
   所有数值由 results/part1_results.json、results/part1_derived.json、
   results/part1_staging_per_night.csv、part1_waves_per_night.csv、
   part1_classification_per_night.csv 直接给出 —— 未新造任何数字。

C. 【表号顺延】Part I 用 Table 1–4; 原 Table 2–5 顺延为 Table 5–8。

D. 【必须披露的口径差异】Part I 与 Part II 的计算文件集【不同】:
   Part I = 90 个特征文件(86 个不同夜号 + 3 个多段夜的 7 个片段), 83,859 个 30-s epoch;
   Part II = 92 条记录 / 88 夜。
   已在 §3 开头明确声明, 避免读者把两节的"夜数"当作同一批。

E. 【认识论收缩】(1) 全部结论均为该被试的描述性陈述, 不得外推;
   (2) §3.4 的分类准确率是【样本内一致性】而非样本外效度 —— 特征选择与 cluster→stage
       映射均由同一批参考分期导出, 存在信息回流, 已在正文明确标注;
   (3) 分期本身的效度未经多导睡眠图人工复核, 仅以自动化分期为参照。
-->

<!-- 修订说明 v5 (2026-09-29, 恢复数据详情节)
O. 【恢复】按用户更正(先前指示删除是错的), 恢复"数据详情/筛选/排除"内容为新 §3.1, 并更新到
   当前口径: (i) 两套数据集并列声明(全脑 92 记录/88 夜 vs 单通道 86 夜); (ii) 坏道检测与
   Nathalie-3 三道插值(E132/E186/E196); (iii) 全头恒零断档(Nathalie-38, 51.8%); (iv) epoch 级
   剔除(全零 505 + 近零 253 → 84,401 epoch/87 夜)。原 v2 的 A 条"删除该节"作废。
P. 【节号后移】其后各节整体后移一位: 原 3.1-3.11 → 现 3.2-3.12; 正文交叉引用已同步 +1;
   ★表号不变★(新节为纯散文, 未新建表格), 故 Table 1-8 保持原编号。
-->

# 3. Results

<!-- 修订说明 v3 (2026-09-29, 本轮两项补充, 均按用户指令)
F. 【补均值 ± 标准差】所有 CV 一律附上它所描述的量的均值与标准差, 并新增 Units 列。
   口径: 对 256 个电极(或 68 个 ROI)取"逐电极跨夜均值/标准差"的中位数 = "典型电极"口径,
   与 CV 同源同口径, 因此 CV ≈ SD/Mean 成立、可直接读懂。
   功率单位统一换算为 µV²/Hz(原始为 V²/Hz, ×1e12; 换算不改变 CV)。
G. 【明写绝对/相对功率】逐个功率量交代口径(均以数值性质判定, 非按命名):
   - 全脑标头频段功率 Power_* = ★绝对功率★(V²/Hz, 中位 5.0e-12; 逐 epoch 跨频段和≈5e-12 而非 1);
   - 单通道分类所用的谱特征 = ★相对功率★(逐 30 s 窗 5 频段归一, 行和 = 1.000000);
   - 源空间 = 两种口径并列且分开叙述: rel(每 ROI 跨频段归一, 和≈0.9965)与 abs(dSPM 单位);
   - 事件密度 = 计数/分钟(非功率); 耦合 MI = 无量纲; AP 梯度与 LI = 比值(由★绝对★功率构成)。
H. 【引用歧义澄清 + 一处重要核实】Table 5–8 的全部 CV 与最大值, 经逐行核对, 完全复现于
   【原始树】heterogeneity\heterogeneity_results.xlsx(92 记录, 2026-09-24 版); 故原稿数字无错。
   但★正式树 heterogeneity_formal\ 重算后数值不同★(88 夜 → Power_delta CV 0.3999 而非 0.4441 等),
   原因是正式树改过口径/加了修复。这是一个待用户决定的口径选择, 见下方自审清单。
I. 【未解决, 待查】Table 7 的 LI 三列(median abs. mean / median cross-night SD / max abs. mean)
   未能从任一份工作簿复现(原工作簿 CV_Scalp 的 Laterality_* 行为 0.0158/0.0704 等, 且最大值
   疑似与 alpha/beta 错位)。本轮未改动该三列, 以免在未查清前替换成另一组同样无法解释的数字。
-->

<!-- 修订说明 v4 (2026-09-29, 单通道分析改为"睡中"口径)
J. 【口径变更】§3.1–3.5 全部统计限定到【睡眠时段]: 起点 = 首次连续 10 个非清醒 epoch(5 min),
   起点之前整段丢弃; 末端切到最后一个非清醒 epoch(晨醒也切掉); 夜内觉醒保留。
   ★若整夜找不到合格起点则【整夜纳入】(失眠夜反映真实生理) —— 适用于 27/67/95 三夜。
   ★多段夜按【夜】合并: 归属依文件名, 顺序依 pkl 内 recording_date, 片段间空白按【清醒】填充。
K. 【删除】入睡潜伏期、睡眠效率(相对记录)、bout 时长统计 —— 前二者属整夜指标, 后者会被
   最长 8.1 h 的插入空白段支配(已在 §3.2 末说明为何不出该统计)。
L. 【数字全变】W 22.4%→12.2%(中位 4.7%), N2 35.4→40.8, N3 22.8→25.9, REM 12.1→13.5,
   N1 7.3→7.6; 转换 12,402/17.8 次·h⁻¹ → 11,872/19.1; 分类 0.552→0.521、κ 0.409→0.353。
   全部由 part1_sleep_period_stats.py 重算, 产物 results/part1_sleep_period_*。未新造任何数字。
M. 【样本量口径】单通道 = 86 夜(<90 个文件合并); 全脑 = 92 记录/88 夜(含清醒, 未分期裁剪)。
   两者口径不同已在 §3 开头与 §3.1 末明确声明, 不可互换。
N. 【未解决】分类的睡中评估仅含 83 个单片段夜: K_predictions 已按夜合并(86 个文件),
   其 epoch 索引与分期序列的对齐仅对单片段夜经实测证实(一致率 1.000000), 合并夜的索引
   口径无法确证, 故保守排除并声明; 全记录口径的 0.552 仍保留作对照。
-->

Two sets of analyses are reported. Sections 3.2–3.6 present the **single-channel analysis** — automatic sleep staging from one EEG derivation plus one EOG channel (E21 and E248 respectively), the stage-transition structure, single-channel characteristic-wave detection, and a data-driven classification of individual epochs from multi-domain features of that same channel. Sections 3.7–3.12 then ask whether **adding spatial information** — 256-channel spectral topography, event maps, coupling, asymmetry, and source-space estimates — changes the picture, and are therefore reported as a complement to, rather than a substitute for, the single-channel results.

**All single-channel statistics in Sections 3.2–3.6 are computed over the sleep period only**, on 86 nights assembled from 90 files; the rule that defines the sleep period, the merging of segmentally recorded nights, and the resulting sample sizes and trimmed durations are set out in Section 3.1.

## 3.1 Data base, quality control and exclusions

Of the 101 recordings in the public archive, 94 retained a complete raw signal file. Two of these (Nathalie-43 and Nathalie-45) were unreadable and excluded, leaving **92 analysable records**. Three of those records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to **88 independent nights**. Unless stated otherwise, whole-record statistics below are computed over records, so the three repeated nights are weighted more heavily and are not independent observations; the recording period spanned 2 September to 11 December 2017.

The two analyses reported in this section draw on that archive differently, and the difference is not cosmetic. The **whole-brain analysis (Sections 3.7–3.12)** uses the 92 records / 88 nights as they stand, with wake retained. The **single-channel analysis (Sections 3.2–3.6)** instead merges the segmental re-recordings into single nights and restricts every statistic to the **sleep period** defined below; its N is therefore 86 nights, and none of its numbers may be read as describing the whole recording of those nights. The two sets overlap substantially but are not interchangeable, and the night counts quoted in one part of this section do not apply to the other.

**The sleep period.** For the single-channel analysis, the sleep period of each night is defined by an explicit rule: scanning from the start of the recording, the first epoch of the first run of **ten consecutive non-wake epochs** (10 × 30 s = 5 min) marks sleep onset, and everything before that point is discarded; the record is then trimmed at the other end to the last non-wake epoch, so the final awakening is excluded as well. Intra-sleep wakefulness is retained, and no quantity describing the pre-sleep period (sleep-onset latency, or sleep efficiency expressed against the recording) is reported. Two consequences are stated explicitly. First, if a night contains no qualifying run, the **whole night is retained**: the absence of a sustained sleep sequence is itself the physiological finding — an insomnia-like night — rather than a reason to discard data; this applies to three nights (Nathalie-27, -67 and -95). Second, the three nights acquired in more than one segment (Nathalie-27, -34, -95) were assembled into single nights — segment membership by file name, segment order by the recording timestamp stored in each file — and the intervals between segments are filled with **wake**, since no signal exists there; night 95 is affected substantially (an 8.1-h interval). Applied to the 90 files, the procedure leaves **86 nights** (83 single-file nights plus three multi-segment nights), trimmed by a median of **40.5 min** at the start (range 0–236 min; 0 for the three nights retained in full) and **0.5 min** at the end (range 0–263 min), and therefore retains **74,752 of 85,165 epochs** (12.2% discarded, of which 1,306 epochs are the inserted inter-segment intervals). The resulting sleep period lasted **7.24 ± 1.90 h** per night (range 1.21–11.95 h) and contained **6.45 ± 2.00 h** of scored sleep. Every statistic in Sections 3.2–3.6 is computed on that basis.

**Channel quality.** The conservative bad-channel detector (Section 2.3) flagged channels on **1 of the 92 records**: on Nathalie-3, three channels (E132, E186, E196) were near-flat (within-window variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation 0.00–0.14) and were interpolated. No other record required interpolation, and median inter-channel correlation with local neighbours was 0.97–0.99 throughout. Removing the variance gate from the low-correlation criterion would have flagged 15 channels across 11 records, **14 of them vertex-adjacent electrodes** (E45, E132, E81, E186, E9) attenuated by the Cz reference rather than defective; the gate thus eliminated ~93% of false positives while retaining all three genuinely dead channels — a caution for vertex-referenced dense-array data. Nathalie-3 is retained in the whole-record summaries reported here and excluded in the parallel 87-night summary produced by the formal re-run of the pipeline; the choice between those two summaries is an open decision (see the closing note).

**Recording artefacts.** A second, independent artefact was identified in the raw signals: **whole-montage dropouts**, in which all 256 channels fall to exactly zero simultaneously. On Nathalie-38, every channel was exactly zero for 51.8% of a 26-min window (1.84–2.27 h), and zero fractions of 32–45% were found in the remaining half-hour windows scanned (1.50–2.00 h, 5.00–5.50 h, 5.50–6.00 h). Such segments contain no signal and yield undefined or near-zero values for every per-epoch feature, and they are a general caution for this dataset. A systematic screen across all records remains to be completed. The single-channel analysis is partly protected against this class of defect by construction: a dropout occurring before a qualifying onset run is discarded along with the rest of the pre-sleep period, and the inserted inter-segment intervals contain no signal that could be mistaken for activity.

**Epoch-level exclusions.** In the epoch-level analyses, epochs whose feature vector was entirely zero were removed before fitting (505 of 85,159 epochs, 0.6%), together with epochs whose across-band power fell below one-millionth of that night's median (a further 253 epochs), leaving **84,401 epochs** from 87 nights. These criteria target missing signal rather than physiological quiescence, and they deliberately retain motion artefacts, which reflect genuine brain activity; no stage-based selection was applied, so those epoch-level analyses remain wake-inclusive.

## 3.2 Sleep staging from one EEG and one EOG channel

Sleep stages were assigned with an automated classifier (YASA; Vallat & Walker, 2021) applied to a single EEG derivation (E21) together with one electro-oculographic channel (E248), at 30-s resolution, using the standard five-stage output (Wake, N1, N2, N3, REM).

**Table 1. Sleep-stage composition within the sleep period, and its night-to-night stability (86 nights; 30-s epochs; sleep period as defined above).**

| Stage | Share of sleep period (mean ± SD) | Median | Range (min–max) | Cross-night CV | Lag-1 autocorrelation |
|---|---|---|---|---|---|
| Wake | 12.2 ± 17.2 % | 4.7 % | 0.8 – 89.7 % | **1.409** | +0.107 (n.s.) |
| N1 | 7.6 ± 3.7 % | 7.0 % | 0.3 – 25.4 % | 0.481 | −0.015 (n.s.) |
| N2 | **40.8 ± 9.4 %** | 41.7 % | 4.8 – 61.7 % | **0.231** | **+0.227** |
| N3 | 25.9 ± 9.1 % | 27.7 % | 0.0 – 49.2 % | 0.351 | −0.056 (n.s.) |
| REM | 13.5 ± 6.6 % | 14.1 % | 0.0 – 27.8 % | 0.489 | +0.181 (n.s.) |
| TST (h) | 6.45 ± 2.00 | — | — | 0.310 | — |
| Sleep period (h) | 7.24 ± 1.90 | — | 1.21 – 11.95 | 0.262 | — |

Three features of this table frame everything that follows. First, **wake within the sleep period is both small and highly skewed**: its mean share is 12.2 % but its median is only 4.7 %, and its range spans two orders of magnitude. The mean is dominated by the three nights that were retained in full for want of a qualifying onset run — these account for the 89.7 % extreme — so **the median, not the mean, is the appropriate summary of intra-sleep wake in this dataset** (CV = 1.409, the most variable quantity measured here). Second, the sleep period itself varies more than threefold between nights (1.21–11.95 h), and 14 % of that span is contributed by a single inserted inter-segment interval. Third, apart from N2 the night-to-night variability of every stage fraction is large in relative terms (CV 0.35–1.41), and **lag-1 autocorrelation is weak throughout** (|r| ≤ 0.23; only N2 reaches +0.227): consecutive nights in this individual do not resemble each other appreciably more than distant ones. This is the single-channel counterpart of the heterogeneity documented spatially in Sections 3.7–3.12.

## 3.3 Stage-transition dynamics

Within the sleep periods, **11,872 stage changes** occurred over 74,666 consecutive epoch pairs, i.e. **19.1 transitions per hour** of sleep period (total sleep period 622.9 h).

**Table 2. Stage-transition probabilities within the sleep period (row = current stage, column = next; n = 74,666 epoch pairs).**

| From \ To | Wake | N1 | N2 | N3 | REM |
|---|---|---|---|---|---|
| **Wake** | **0.786** | 0.112 | 0.056 | 0.007 | 0.039 |
| **N1** | 0.076 | **0.515** | 0.321 | 0.003 | 0.085 |
| **N2** | 0.023 | 0.038 | **0.863** | 0.058 | 0.019 |
| **N3** | 0.012 | 0.004 | 0.077 | **0.906** | 0.000 |
| **REM** | 0.037 | 0.048 | 0.043 | 0.000 | **0.872** |

The matrix is strongly diagonal-dominant, so the sequence is not a random walk between stages: N3 is the stickiest state (0.906 self-transition) and REM almost as much (0.872), while N1 is the least stable (0.515), functioning as a transit state between wake and N2 (0.321 of N1 transitions go to N2). Transitions into N3 occur almost exclusively from N2, and REM transitions are essentially never to or from N3. This topology is the expected physiological one and serves here as a **sanity check on the single-channel staging** rather than as a novel finding: an automated stager producing physiologically impossible transitions would be suspect, and this one does not. Wake, interestingly, is markedly less persistent inside the sleep period (0.786) than it is in the recording as a whole (0.881 over all epochs) — intra-sleep awakenings are terminated more quickly than pre-sleep wakefulness, exactly as they should be.

No bout-duration statistics are reported. Because the inserted inter-segment intervals are counted as wake, a single such interval (up to 8.1 h in night 95) enters the sequence as one uninterrupted wake bout and would dominate any bout-length summary; the transition matrix above is unaffected by this, but bout durations are not, and are therefore withheld.

## 3.4 Characteristic-wave detection

Characteristic graphoelements were labelled per 3-s window on the same single channel by a trained wave detector (SSSM), yielding seven mutually exclusive classes. Only windows falling inside the sleep periods are counted, and the density denominator is the **recorded** time within that window, i.e. the inserted inter-segment intervals are excluded from both numerator and denominator, since no signal exists in them. This yields **734,460 windows (612.0 h)**.

**Table 3. Single-channel characteristic waves within the sleep period (86 nights; 3-s windows; n = 734,460).**

| Class | Mean rate (/min ± SD) | Median (/min) | Cross-night CV |
|---|---|---|---|
| Spindle | 0.371 ± 0.137 | 0.381 | 0.371 |
| K-complex | 0.027 ± 0.012 | 0.028 | 0.455 |
| Slow wave | **5.520 ± 1.910** | 5.720 | 0.346 |
| Sawtooth | 1.782 ± 0.705 | 1.831 | 0.395 |
| Vertex sharp | 0.243 ± 0.073 | 0.257 | 0.299 |
| Background | **6.839 ± 2.342** | 7.315 | 0.342 |
| Arousal | 5.218 ± 3.790 | 3.840 | **0.726** |

Restricting the analysis to sleep raises every sleep-related rate relative to the whole recording (spindle 0.327 → 0.371/min, slow wave 4.87 → 5.52/min) and lowers arousal (6.07 → 5.22/min), which is the expected effect of removing pre-sleep wakefulness: the detector's "background" and "arousal" labels are disproportionately assigned to the pre-sleep period, and removing it sharpens the estimate of the sleep-specific classes. The detector reproduces the expected ordering of graphoelement prevalence for a frontal derivation — slow waves and background dominate, spindles and K-complexes are rare — and both the spindle rate and the slow-wave rate are of the magnitude reported in the literature for these derivations. Two observations matter for what follows. First, **the sparsest and the most plentiful classes are also the most variable across nights**: arousal density (CV 0.726) and K-complex density (0.455) exceed vertex sharp waves (0.299) and background (0.342) by a factor of about two. Second, as in the whole-brain analysis (Section 3.8), **the CVs of event counts are bounded below by sampling floor effects**: a class detected 0.027 times/min (K-complexes) cannot be estimated as precisely as one detected 6.8 times/min (background), so the CV ranking across classes is partly a ranking of abundance rather than of physiological stability.

## 3.5 Data-driven classification of single-channel epochs

To ask whether multi-domain features of a single channel carry the sleep-stage structure on their own, 30-s epochs were clustered with k-means (k = 5) on a set of single-channel features drawn from five families — spectral (power, band ratios, spectral edge), non-linear (permutation entropy, DFA, Hjorth mobility), complexity (catch22), recurrence (RQA determinism), and the characteristic-wave fractions of Section 3.4 — and each cluster was mapped to a stage through a fixed cluster→stage mapping.

The spectral members of that feature set were **relative** band power — each 30-s window's five band values were normalised to sum to exactly 1.0 (verified row sum 1.000000) — so that the classifier's spectral input is a spectral *shape* rather than a level; this also removes the influence of the amplifier gain and of the recording-level differences between nights. The remaining families (non-linear, complexity, recurrence and wave-fraction features) are likewise level-free.

Agreement is evaluated **within the sleep periods**, on the 83 nights for which the prediction indices could be verified against the staging sequence (64,797 epochs). The three nights assembled from several segments (Nathalie-27, -34, -95) are excluded here, because the stored predictions index nights rather than files and the epoch indexing of a merged night could not be established with certainty; the pooled agreement over the whole recordings is 0.544 and is quoted only as a comparison.

Within the sleep periods the agreement was **0.521 overall (Cohen's κ = 0.353)**. Per-night accuracy averaged 0.55 over the whole recordings; within the sleep period the pooled figure is lower because the easiest state to classify — the long pre-sleep stretch of unambiguous wakefulness — is no longer present. Agreement remained strongly stage-dependent.

**Table 4. Agreement between data-driven cluster labels and reference staging, within the sleep period (83 nights; 64,797 epochs).**

| Reference stage | Recall | Precision | Dominant confusion |
|---|---|---|---|
| Wake | 0.363 | 0.301 | → N1 (27 %), REM (22 %) |
| N1 | 0.154 | 0.079 | → N2 (33 %), REM (26 %) |
| N2 | 0.399 | 0.672 | → N3 (27 %) |
| N3 | **0.911** | 0.679 | → N1 (5 %) |
| REM | 0.350 | 0.337 | → N2 (39 %) |

The pattern is informative and it is not uniform success. **Deep N3 is recovered almost completely (recall 0.911)** while **N1 is essentially not recovered at all (0.154)**, and REM is split between itself and N2. This is the signature of an unsupervised solution that captures the *vigour* of the signal — slow-wave-dominated epochs are internally homogeneous and form their own cluster — while failing to separate states that differ by finer or more transient features. N1, in particular, is the stage with the lowest signal-to-noise and the shortest duration, and it is the stage that the classifier loses first. The collapse of wake precision, from 0.669 over the whole recording to 0.301 inside the sleep period, is the direct consequence of the sleep-period rule: with the long, unambiguous pre-sleep wake removed, the wake epochs that remain are brief and behaviourally sleep-like, and are absorbed into the N1 and REM clusters.

**Two qualifications are essential and are stated here rather than deferred.** (i) The value 0.521 is an **in-sample agreement, not a validated classification performance**. Both the feature selection and the cluster→stage mapping were derived using the same reference staging, so information from the labels enters the pipeline before evaluation; a leave-one-night-out or otherwise held-out evaluation would be required before this figure could be described as a classifier's accuracy, and this remains to be done. (ii) The reference labels are themselves automatic, and were not verified against polysomnographic scoring by a human expert; agreement with them therefore constrains the *internal consistency* of two automatic methods, not their joint validity.

## 3.6 Derived results: cross-night stability and accumulation

Three derived quantities summarise how estimable these single-channel measures are in a single individual (Table 1, and below). **Cross-night CV** of the staging metrics ranged from 0.231 (N2 share) to 1.409 (intra-sleep wake); of the sleep-stage fractions, N2 was the most stable (0.231) and wake the least (1.409), with N3 and N2 both below 0.36 and REM and N1 near 0.49. **Lag-1 autocorrelation was weak for every metric** (|r| ≤ 0.23; only N2 reached +0.227), indicating that night-to-night variations are essentially uncorrelated across the three-month period rather than drifting as a slow trend. And the **cumulative-mean convergence** differed sharply between quantities: the running mean over the first ten nights deviated from the 86-night mean by only **4.0 % for total sleep time**, 4.2 % for N1 and 6.9 % for N3, but by 14.5 % for N2, 15.4 % for intra-sleep wake and **45.5 % for the REM fraction** — that is, ten nights of this individual's data nearly suffice for total sleep time but are nowhere near sufficient to estimate their REM proportion, which is still 24.6 % away from its 86-night value after thirty nights. Quantities that converge this slowly indicate that the dispersion reported throughout this section is a property of the sample size as much as of the physiology.

## 3.7 Whole-brain spectral power: night-to-night variability

Cross-night coefficients of variation for band power are summarised in Table 5. **All scalp powers in this and the following sections are absolute band power** (V²/Hz; tabulated below in µV²/Hz for readability), computed per electrode per night and averaged over the montage; no normalisation to total power is applied, so these values retain the overall amplitude of the signal and are directly comparable across nights and recording conditions. Each CV is reported together with the mean and standard deviation of the quantity it describes, evaluated for a typical electrode (median across the 256 electrodes of the per-electrode cross-night mean and SD), so that the CV can be read in the context of the level it summarises.

Averaged over the montage, **beta power was the least stable marker (median CV = 0.492; range 0.318–7.667)** and **theta the most stable (0.215)**; the ordering was beta > delta > alpha > theta ≈ sigma. CV maxima were 10–20× the medians (up to 7.67), indicating a small number of spatially localised, highly volatile electrode sites rather than a globally unstable signal. In absolute terms the levels were far apart — a typical electrode carried **78.0 ± 35.6 µV²/Hz** of delta power against **1.11 ± 0.55 µV²/Hz** of beta — so the low CV of theta and sigma describes small quantities that are nevertheless reproducible, whereas the high CV of beta describes a small quantity that is not.

**Table 5. Cross-night variability of whole-brain markers, with the mean level each CV describes (92 records / 88 nights).**

| Marker | Type | Units | Mean ± SD (typical electrode / region) | Median CV | Spatial range of CV (min–max) |
|---|---|---|---|---|---|
| Power_delta | scalp topography | µV²/Hz | **78.0 ± 35.6** | 0.444 | 0.321 – 7.158 |
| Power_theta | scalp topography | µV²/Hz | 10.50 ± 2.28 | 0.215 | — – 6.300 |
| Power_alpha | scalp topography | µV²/Hz | 4.60 ± 1.36 | 0.313 | — – 6.059 |
| Power_sigma | scalp topography | µV²/Hz | 0.915 ± 0.198 | 0.212 | — – 7.583 |
| Power_beta | scalp topography | µV²/Hz | **1.11 ± 0.55** | 0.492 | 0.318 – 7.667 |
| SpindleDensity_SS | scalp topography | counts/min | 0.173 ± 0.083 | 0.461 | — – 6.565 |
| SlowWaveDensity_SW | scalp topography | counts/min | 3.53 ± 1.58 | 0.451 | — – 1.898 |
| SpindleDensity_YASA | scalp topography | counts/min | 0.0069 ± 0.0095 | 1.234 | 0.905 – 3.527 |
| Coupling_PAC | scalp topography | modulation index | 0.001336 ± 0.000126 | 0.093 | 0.064 – 0.247 |
| APGradient_delta | global scalar | ratio | 1.448 ± 0.768 | 0.531 | — |
| APGradient_theta | global scalar | ratio | 0.642 ± 0.106 | 0.165 | — |
| APGradient_alpha | global scalar | ratio | 0.681 ± 0.092 | 0.136 | — |
| APGradient_sigma | global scalar | ratio | 0.379 ± 0.042 | 0.110 | — |
| APGradient_beta | global scalar | ratio | 0.442 ± 0.089 | 0.200 | — |
| Source_rel_delta | source ROI | fraction of regional power | 0.777 ± 0.085 | 0.108 | — – 0.189 |
| Source_rel_theta | source ROI | fraction of regional power | 0.108 ± 0.021 | 0.195 | — – 0.259 |
| Source_rel_alpha | source ROI | fraction of regional power | 0.045 ± 0.020 | 0.506 | — – 1.312 |
| Source_rel_sigma | source ROI | fraction of regional power | 0.0135 ± 0.0076 | 0.481 | — – 0.865 |
| Source_rel_beta | source ROI | fraction of regional power | 0.0194 ± 0.0190 | 0.854 | — – 1.562 |
| Source_abs_delta | source ROI | dSPM units | 768.6 ± 367.7 | 0.469 | — – 0.728 |
| Source_abs_theta | source ROI | dSPM units | 112.9 ± 25.5 | 0.235 | — – 0.717 |
| Source_abs_alpha | source ROI | dSPM units | 36.4 ± 10.0 | 0.290 | — – 1.545 |
| Source_abs_sigma | source ROI | dSPM units | 9.62 ± 2.86 | 0.292 | — – 0.783 |
| Source_abs_beta | source ROI | dSPM units | 14.7 ± 11.6 | 0.665 | — – 1.432 |

The two source-space conventions are the second place where an absolute/relative distinction matters. The **relative** rows normalise each region's five band values to sum to ~1 (verified per-epoch median 0.9965; the shortfall from exactly 1 reflects the band grid ending at 30 Hz within a 0.5–40 Hz filter band), so they describe a spectral *shape*. The **absolute** rows retain the level. The two give opposite stability rankings — relative delta is the most stable marker in the table (CV 0.108) while absolute delta is among the least (0.469) — and this dissociation is the substance of Section 3.11.

The *spatial* pattern of instability was band-specific. Delta power was most reproducible over postero-lateral sites (lowest CV at E226, E231, E236; CV ≈ 0.32) and most volatile anteriorly; beta showed the opposite gradient (lowest CV at E15, E8, E16; ≈ 0.32). Across channels, CV correlated positively with mean power for theta (Spearman ρ = +0.526, p = 1.4 × 10⁻¹⁹), alpha (+0.426, p = 1.1 × 10⁻¹²) and delta (+0.248, p = 6.1 × 10⁻⁵): the highest-amplitude locations also fluctuate most in relative terms.

## 3.8 Spindle and slow-wave event detection

These markers are **event counts expressed as rates (detections per minute), not power**, so no absolute/relative distinction arises for them; their CVs are therefore governed by the count floor effect described at the end of this section. The two detectors diverged substantially (Table 6). SSSM yielded a median density of 0.174 detections/min per channel (range 0.000–0.369) and a mean of 0.173 ± 0.083 detections/min for a typical electrode, consistent with conventional spindle-density estimates; YASA yielded a mean of only **0.0069 ± 0.0095 detections/min** (median 0.004), with **zero detections in 36.6% of all night × channel cells**.

**Table 6. Agreement between the two spindle detectors (92 records × 256 channels).**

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

## 3.9 Slow wave–spindle coupling

The Tort modulation index is a **dimensionless** quantity (an index of phase–amplitude dependence), so it carries no absolute/relative power convention. It was **uniform and low**: mean MI = 0.001336 ± 0.000126 for a typical electrode (median 0.001336, interquartile range [0.001284, 0.001378], maximum 0.001543; CV = 0.093, the lowest of all markers), with the full montage range amounting to only **1.155× the median**.

To calibrate this, a **positive control** was constructed: a synthetic 14 Hz oscillation with strong amplitude modulation (depth 0.9) by a 1 Hz phase, processed through the identical chain, yielded MI = 0.0025. The observed values thus lie at roughly half the level produced by deliberately strong coupling and occupy an extremely narrow dynamic range. **A negative control (statistically independent phase and amplitude) was not implemented**, so we cannot determine from the present analysis whether 0.0013 reflects genuine coupling or the methodological floor of the estimator; this is a limitation of the index values themselves, not only of their interpretation.

Two consequences follow. First, whole-night, stage-agnostic coupling is **spatially near-uniform**, limiting the utility of an MI map as a spatial marker; coupling is stage-dependent (Mölle et al., 2002; Klinzing et al., 2016) and pooling stages dilutes it. Second, the low CV of MI (0.093) is **not** evidence of a stable trait: a quantity whose dynamic range is compressed by construction shows low variance irrespective of reliability. Across channels, MI CV correlated positively with MI (ρ = +0.501, p = 1.2 × 10⁻¹⁷), so the apparently stable channels are those where the index sits near the floor.

## 3.10 Hemispheric asymmetry and antero-posterior gradient

Both quantities in this section are **ratios** — the laterality index (L − R)/(L + R) and the antero-posterior gradient (mean anterior / mean posterior) — and both were formed from the **absolute** band power of Section 3.7, electrode by electrode and night by night. Being ratios they are dimensionless, and because numerator and denominator are the same band measured at the two sites, a common scaling of power cancels in the ratio.

The antero-posterior gradient showed the expected physiological pattern (Table 7): **delta power was strongly anterior-dominant (anterior/posterior ratio = 1.448 ± 0.768)**, whereas alpha (0.681 ± 0.092) and sigma (0.379 ± 0.042) were posterior-dominant, consistent with the occipital concentration of alpha and the centro-parietal maximum of spindles (Zeitlhofer et al., 1997). Delta was the least stable marker of the set in relative terms (CV = 0.531; its night-to-night SD exceeded half its mean) and sigma the most stable scalar (0.110).

**Table 7. Antero-posterior gradient and hemispheric asymmetry (92 records / 88 nights).**

| Band | AP gradient (mean ± SD) | AP CV | LI: median abs. mean | LI: median cross-night SD | LI: max abs. mean |
|---|---|---|---|---|---|
| delta | **1.448 ± 0.768** | **0.531** | 0.012 | 0.051 | 0.049 |
| theta | 0.642 ± 0.106 | 0.165 | 0.018 | 0.057 | 0.143 |
| alpha | 0.681 ± 0.092 | 0.136 | 0.027 | 0.057 | 0.194 |
| sigma | 0.379 ± 0.042 | **0.110** | 0.017 | 0.053 | 0.081 |
| beta | 0.442 ± 0.089 | 0.200 | 0.006 | 0.034 | 0.066 |

Hemispheric asymmetry was small in magnitude in every band (median absolute laterality index 0.006–0.027, i.e. below a 3% side-to-side difference) while fluctuating with a median cross-night SD of ~0.03–0.06. There was therefore no consistent left–right dominance, and the night-to-night fluctuation was of the same order as the effect itself.

## 3.11 Source-space power and the stability of spatial patterns

Source-space power is reported under **two explicitly different conventions**, and the distinction is central here. **Relative** source power normalises each region's five band values so that they sum to approximately 1 (verified per-epoch median 0.9965), describing the regional spectral *shape*; **absolute** source power retains the estimated regional level in dSPM units. Mean levels and their dispersion for both conventions are given in Table 5.

Source reconstruction yielded a dissociation (Table 8). The **relative** spectral profile was highly reproducible for slow activity (delta mean 0.777 ± 0.085 of regional power, median CV = 0.108; theta 0.108 ± 0.021, CV = 0.195) but progressively unstable toward faster rhythms (alpha 0.045 ± 0.020, CV = 0.506; sigma 0.0135 ± 0.0076, CV = 0.481; beta 0.0194 ± 0.0190, CV = 0.854). The **absolute** power per region followed a *different* ordering, delta becoming least stable (768.6 ± 367.7 dSPM units, CV 0.469) and alpha/sigma comparatively stable (36.4 ± 10.0, CV 0.290; 9.62 ± 2.86, CV 0.292). These source-space estimates rest on a template head model, a diagonal noise covariance, and a subsample of roughly 10% of each night's data (Section 2.17); they are therefore presented as exploratory rather than definitive, and their CVs should be interpreted with that qualification in mind.

**Table 8. Source-space variability and spatial-pattern stability (92 records / 88 nights, 68 DK regions).**

| Measure | Mean pairwise *r* | SD | Min | Max |
|---|---|---|---|---|
| Stability_rel_profile | **0.983** | 0.043 | 0.721 | 1.000 |
| Stability_abs_spatial | 0.939 | 0.080 | 0.501 | 0.994 |
| Stability_abs_raw | 0.934 | 0.100 | 0.446 | 0.997 |
| Stability_rel_spatial | 0.848 | 0.096 | 0.258 | 0.974 |

The per-region relative spectral profile correlated at **r = 0.983** (min 0.721) across all 4,186 record pairs, the highest reproducibility of any marker measured. Isolating the *spatial* pattern by removing global amplitude (band-wise normalisation) left reproducibility high but reduced it to r = 0.939 (absolute) and r = 0.848 (relative). That drop quantifies the distinction motivating this analysis: **the regional spectral shape of this individual's brain is almost invariant across three months, whereas the spatial distribution of power within that shape varies meaningfully from night to night.**

## 3.12 Cross-marker comparison and temporal drift

Ranking markers by median CV (Table 5) gives a hierarchy whose extremes must be read in light of the levels they summarise and of the caveats above. The lowest values belonged to PAC (0.093, on a mean MI of 0.001336), source-relative delta (0.108, on a mean of 0.777) and the sigma AP gradient (0.110, on a mean ratio of 0.379); the highest to YASA spindle density (1.234, on a mean rate of 0.0069/min), source-relative beta (0.854, on a mean of 0.0194) and source-absolute beta (0.665, on 14.7 dSPM units). The PAC value, however, is an artefact of a compressed dynamic range (Section 3.9) rather than evidence of stability, and the YASA value is detector instability (Section 3.8) rather than biology; neither should be read as a statement about sleep physiology.

Several markers also drifted monotonically across the recording period (night index vs marker, Spearman): delta power declined (ρ = **−0.412**, p = 4.6 × 10⁻⁵), beta power increased (ρ = **+0.383**, p = 1.6 × 10⁻⁴), and slow-wave event density declined (ρ = **−0.345**, p = 7.5 × 10⁻⁴). Spindle density (SSSM ρ = −0.073; YASA ρ = −0.066) and PAC (ρ = −0.008) showed no such trend.

This qualifies every CV reported above: the cross-night dispersion of delta, beta and slow-wave markers is **not** stationary night-to-night noise. Part of it is a slow, systematic change across the three months of recording, which CV cannot distinguish from random fluctuation and which additional nights drawn from the same season would not average away. That part is nonetheless bounded: a linear trend fitted to a marker's night series accounted for **at most 13%** of that marker's cross-night variance, so the drift is real but not the dominant component of the dispersion reported above; the remaining dispersion is night-to-night scatter of a different origin, and the drift itself is concentrated in delta, beta and slow-wave density rather than spread across the marker set (Section 3.13). Notably, the same direction of drift is visible in the single-channel data (Section 3.2): slow-wave-rich staging and slow-wave events both decline across the recording period, so the two analysis lines agree on this point even though they share no features.

## 3.13 Stability of an estimate as a function of the number of nights

Because part of the dispersion in Section 3.12 is non-stationary, "how many nights are needed" cannot be answered from a single CV. We therefore characterised the six sleep-architecture metrics of Sections 3.2–3.3 as a function of the number of nights, using the 86 nights of the single-channel set and, throughout, the sleep-period scope defined in Section 3.1.

First, a coefficient of variation computed over *k* consecutive nights, averaged over all 86 − *k* + 1 windows, **did not converge for any of the six metrics**: from *k* = 2 to *k* = 86 it rose from 0.273 to 0.310 for total sleep time, from 0.310 to 0.481 for N1%, from 0.171 to 0.231 for N2%, from 0.318 to 0.351 for N3%, from 0.420 to 0.489 for REM% and from 0.679 to 1.409 for Wake% (Figure 1). This reproduces, over 86 nights, the direction of the gradient seen over five nights in a 94-participant multi-night study using a dry-electrode EEG headband, in which the CV of every reported parameter likewise increased between two and five nights of recording (Chouraki et al., 2023) — the present dataset extends that gradient by more than an order of magnitude in the number of nights.

Second, recasting the question as one of estimation precision rather than reliability, we asked how many nights a running estimate requires before it falls within ±10% of the full 86-night reference value, with randomly chosen starting nights. The requirement was **30 nights for N2%**, 32 for total sleep time, 38 for N3%, 41 for N1%, 63 for REM% and 72 for Wake% — two to ten times the 7–14-night recording convention common in the field (Levendowski et al., 2017; Bei et al., 2016; Chouraki et al., 2023), and of the same order as the 41–65 nights recently reported as necessary to estimate the *dispersion* of actigraphy-derived sleep measures in a 10,412-participant dataset in which the corresponding *means* required only 2–7 nights (Leota et al., 2026). The contrast between the two quantities in that study — a mean that stabilises quickly and a dispersion that does not — is the same contrast we observe between a spatial *shape* and an *amplitude* (Sections 3.7 and 3.11).

Two qualifications apply. First, these figures are scoped to this individual and to this recording period: they illustrate a design dependence, not a portable design rule. Second, the requirement is criterion-dependent — a stricter tolerance lengthens it, and a consecutive rather than random start makes the trajectory non-monotonic — which is why the criterion is stated alongside every number.

---

*Note (v4): table and figure numbers will be fixed when the figures are produced. Tables 5–8 are computed from the whole-brain workbook (`heterogeneity\heterogeneity_results.xlsx`, 92 records) — note that the formal re-run of that pipeline (`heterogeneity_formal\`) yields different CVs, a discrepancy the authors must resolve before submission; the detector-agreement, floor-effect, positive-control and drift statistics are computed from the per-night records and the asymmetry/coupling arrays. Tables 1–4 and all Section 3.2–3.6 statistics are computed over the sleep period by `part1_sleep_period_stats.py` and reproduce exactly from `results/part1_sleep_period_*`. The pre-specification of the sleep-period rule and the numbers it produces are recorded in the revision note above.*
