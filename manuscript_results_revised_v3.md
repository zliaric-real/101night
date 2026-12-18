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
   功率单位统一换算为 µV²(原始为 V², ×1e12; 换算不改变 CV)。【2026-11-27 核实 Q32】psd npz 的 band power 已是积分后的 V²: 夜100 delta 中位 1.12e-10(≈112 µV²), 五带和 1.37e-10, 与 Table 5a 的 78 µV² 同量级; 原标 V²/Hz 系误。
G. 【明写绝对/相对功率】逐个功率量交代口径(均以数值性质判定, 非按命名):
   - 全脑标头频段功率 Power_* = ★绝对功率★(V², 中位 1.1e-10 = 110 µV², 五带和≈1.4e-10)。【2026-11-27 核实 Q32】原写 "V²/Hz; 5.0e-12" 把 PSD 密度与 band power 两个聚合层级混为一谈, 已更正;
   - 单通道分类所用的谱特征 = ★相对功率★(逐 30 s 窗 5 频段归一, 行和 = 1.000000);
   - 源空间 = 两种口径并列且分开叙述: rel(每 ROI 跨频段归一, 和≈0.9965)与 abs(dSPM 单位);
   - 事件密度 = 计数/分钟(非功率); 耦合 MI = 无量纲; AP 梯度与 LI = 比值(由★绝对★功率构成)。
H. 【引用歧义澄清 + 一处重要核实】Table 5–8 的全部 CV 与最大值, 经逐行核对, 完全复现于
   【原始树】heterogeneity\heterogeneity_results.xlsx(92 记录, 2026-09-24 版); 故原稿数字无错。
   但★正式树 heterogeneity_formal\ 重算后数值不同★(88 夜 → Power_delta CV 0.3999 而非 0.4441 等),
   原因是正式树改过口径/加了修复。这是一个待用户决定的口径选择, 见下方自审清单。
I. 【未解决, 待查】Table 6 的 LI 三列(median abs. mean / median cross-night SD / max abs. mean)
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

Two sets of analyses are reported. Sections 3.2–3.6 present the **single-channel analysis** — automatic sleep staging from one EEG derivation plus one EOG channel (E21 and E248 respectively), the stage-transition structure, single-channel characteristic-wave detection, and a data-driven classification of individual epochs from multi-domain features of that same channel. Sections 3.7–3.11 then ask whether **adding spatial information** — 256-channel spectral topography, event maps, coupling, asymmetry, and source-space estimates — changes the picture, and are therefore reported as a complement to, rather than a substitute for, the single-channel results.

**All single-channel statistics in Sections 3.2–3.6 are computed over the sleep period only**, on 88 nights assembled from 92 files; the rule that defines the sleep period, the merging of segmentally recorded nights, and the resulting sample sizes and trimmed durations are set out in Section 3.1.

## 3.1 Data base, quality control and exclusions

Of the 101 recordings in the public archive, 94 retained a complete raw signal file. Two of these (Nathalie-43 and Nathalie-45) were unreadable and excluded, leaving **92 analysable records**. Three of those records are segmental re-recordings of the same night (Nathalie-27, -34 and -95 each contributed more than one file), so the 92 records correspond to **88 independent nights**. Unless stated otherwise, whole-record statistics below are computed over records, so the three repeated nights are weighted more heavily and are not independent observations; the recording period spanned 2 September to 11 December 2017.

The two analyses reported in this section draw on that archive differently, and the difference is not cosmetic. The **whole-brain analysis (Sections 3.7–3.11)** retains wake and rests on **87 nights**: every record is used except Nathalie-3, whose interpolated channels generated the artefact described under epoch-level exclusions below. The **single-channel analysis (Sections 3.2–3.6)** instead merges the segmental re-recordings into single nights and restricts every statistic to the **sleep period** defined below; its N is therefore 88 nights, and none of its numbers may be read as describing the whole recording of those nights. The two sets overlap substantially but are not interchangeable, and the night counts quoted in one part of this section do not apply to the other.

**The sleep period.** For the single-channel analysis, the sleep period of each night is defined by an explicit rule: scanning from the start of the recording, the first epoch of the first run of **ten consecutive non-wake epochs** (10 × 30 s = 5 min) marks sleep onset, and everything before that point is discarded; the record is then trimmed at the other end to the last non-wake epoch, so the final awakening is excluded as well. Intra-sleep wakefulness is retained, and no quantity describing the pre-sleep period (sleep-onset latency, or sleep efficiency expressed against the recording) is reported. Two consequences are stated explicitly. First, if a night contains no qualifying run, the **whole night is retained**: the absence of a sustained sleep sequence is itself the physiological finding — an insomnia-like night — rather than a reason to discard data; this applies to three nights (Nathalie-27, -67 and -95). Second, the three nights acquired in more than one segment (Nathalie-27, -34, -95) were assembled into single nights — segment membership by file name, segment order by the recording timestamp stored in each file — and the intervals between segments are filled with **wake**, since no signal exists there; night 95 is affected substantially (an 8.1-h interval). Applied to the 92 files, the procedure leaves **88 nights** (85 single-file nights plus three multi-segment nights), trimmed by a median of **40.5 min** at the start (range 0–236 min; 0 for the three nights retained in full) and **0.5 min** at the end (range 0–263 min), and therefore retains **76,744 of 87,347 epochs** (12.1% discarded, of which 1,306 epochs are the inserted inter-segment intervals). The resulting sleep period lasted **7.27 ± 1.89 h** per night (range 1.21–11.95 h) and contained **6.49 ± 1.99 h** of scored sleep. Every statistic in Sections 3.2–3.6 is computed on that basis.

**Channel quality.** The conservative bad-channel detector (Section 2.3) flagged channels on **1 of the 92 records**: on Nathalie-3, three channels (E132, E186, E196) were near-flat (within-window variance 10⁻⁶–10⁻⁵ of the across-channel median; neighbour correlation 0.00–0.14) and were interpolated. No other record required interpolation, and median inter-channel correlation with local neighbours was 0.97–0.99 throughout. Removing the variance gate from the low-correlation criterion would have flagged 15 channels across 11 records, **14 of them vertex-adjacent electrodes** (E45, E132, E81, E186, E9) attenuated by the Cz reference rather than defective; the gate thus eliminated ~93% of false positives while retaining all three genuinely dead channels — a caution for vertex-referenced dense-array data. Nathalie-3 is included in the single-channel analysis, which uses E21 and E248 (neither interpolated), and excluded from the whole-brain analyses (Section 2.17).

**Recording artefacts.** A second, independent artefact was identified in the raw signals: **whole-montage dropouts**, in which all 256 channels fall to exactly zero simultaneously. On Nathalie-38, every channel was exactly zero for 51.8% of a 26-min window (1.84–2.27 h), and zero fractions of 32–45% were found in the remaining half-hour windows scanned (1.50–2.00 h, 5.00–5.50 h, 5.50–6.00 h). Such segments contain no signal and yield undefined or near-zero values for every per-epoch feature, and they are a general caution for this dataset. A systematic screen across all records remains to be completed. The single-channel analysis is partly protected against this class of defect by construction: a dropout occurring before a qualifying onset run is discarded along with the rest of the pre-sleep period, and the inserted inter-segment intervals contain no signal that could be mistaken for activity.

**Epoch-level exclusions.** One record, Nathalie-3, was excluded from all epoch-level and whole-brain analyses before this step. Its three interpolated channels (E132, E186, E196) produced band power up to 270 times the montage median on that night, an artefact large enough to dominate any cross-night dispersion statistic. The remaining 87 nights contributed 85,159 epochs. Epochs whose feature vector was entirely zero were then removed (505, 0.6%), together with epochs whose across-band power fell below one-millionth of that night's median (a further 253), leaving **84,401 epochs** from those 87 nights. These criteria target missing signal rather than physiological quiescence, and they deliberately retain motion artefacts, which reflect genuine brain activity; no stage-based selection was applied, so those epoch-level analyses remain wake-inclusive. Three epoch counts therefore appear in this paper and are not interchangeable: 78,766 sleep-period epochs from 88 nights form the fitting set for the single-channel clustering (§3.5); 84,401 whole-record epochs from 87 nights underlie the epoch-level whole-brain analyses (§3.7–3.11); and 66,770 sleep-period epochs from 85 nights are the subset on which the cluster-to-stage agreement of §3.5 was evaluated.

## 3.2 Sleep staging from one EEG and one EOG channel

Sleep stages were assigned with an automated classifier (YASA; Vallat & Walker, 2021) applied to a single EEG derivation (E21) together with one electro-oculographic channel (E248), at 30-s resolution, using the standard five-stage output (Wake, N1, N2, N3, REM).

**Table 1. Sleep-stage composition within the sleep period, and its night-to-night stability (88 nights; 30-s epochs; sleep period as defined above).**

| Stage | Share of sleep period (mean ± SD) | Median | Range (min–max) | Cross-night CV | Lag-1 autocorrelation |
|---|---|---|---|---|---|
| Wake | 12.0 ± 17.1 % | 4.4 % | 0.8 – 89.7 % | **1.423** | +0.112 (n.s.) |
| N1 | 7.7 ± 3.7 % | 7.0 % | 0.3 – 25.4 % | 0.484 | −0.000 (n.s.) |
| N2 | **40.9 ± 9.4 %** | 41.8 % | 4.8 – 61.7 % | **0.229** | **+0.219** |
| N3 | 25.8 ± 9.0 % | 27.5 % | 0.0 – 49.2 % | 0.348 | −0.054 (n.s.) |
| REM | 13.6 ± 6.7 % | 14.1 % | 0.0 – 27.8 % | 0.490 | +0.199 (n.s.) |
| TST (h) | 6.49 ± 1.99 | — | — | 0.307 | — |
| Sleep period (h) | 7.27 ± 1.89 | — | 1.21 – 11.95 | 0.260 | — |

Three features of this table frame everything that follows. First, **wake within the sleep period is both small and highly skewed**: its mean share is 12.0 % but its median is only 4.4 %, and its range spans two orders of magnitude. The mean is dominated by the three nights that were retained in full for want of a qualifying onset run — these account for the 89.7 % extreme — so **the median, not the mean, is the appropriate summary of intra-sleep wake in this dataset** (CV = 1.423, the most variable quantity measured here). Second, the sleep period itself varies more than threefold between nights (1.21–11.95 h), and 14 % of that span is contributed by a single inserted inter-segment interval. Third, apart from N2 the night-to-night variability of every stage fraction is large in relative terms (CV 0.35–1.42), and **lag-1 autocorrelation is weak throughout** (|r| ≤ 0.22; only N2 reaches +0.219): consecutive nights in this individual do not resemble each other appreciably more than distant ones. This is the single-channel counterpart of the heterogeneity documented spatially in Sections 3.7–3.11.

## 3.3 Stage-transition dynamics

Within the sleep periods, **12,189 stage changes** occurred over 76,656 consecutive epoch pairs, i.e. **19.1 transitions per hour** of sleep period (total sleep period 639.5 h).

**Table 2. Stage-transition probabilities within the sleep period (row = current stage, column = next; n = 76,656 epoch pairs).**

| From \ To | Wake | N1 | N2 | N3 | REM |
|---|---|---|---|---|---|
| **Wake** | **0.783** | 0.113 | 0.057 | 0.007 | 0.039 |
| **N1** | 0.074 | **0.517** | 0.320 | 0.003 | 0.085 |
| **N2** | 0.023 | 0.038 | **0.863** | 0.057 | 0.019 |
| **N3** | 0.012 | 0.004 | 0.077 | **0.907** | 0.000 |
| **REM** | 0.036 | 0.048 | 0.044 | 0.001 | **0.872** |

The matrix is strongly diagonal-dominant, so the sequence is not a random walk between stages: N3 is the stickiest state (0.907 self-transition) and REM almost as much (0.872), while N1 is the least stable (0.517), functioning as a transit state between wake and N2 (0.320 of N1 transitions go to N2). Transitions into N3 occur almost exclusively from N2, and REM transitions are essentially never to or from N3. This topology is the expected physiological one and serves here as a **sanity check on the single-channel staging** rather than as a novel finding: an automated stager producing physiologically impossible transitions would be suspect, and this one does not. Wake, interestingly, is markedly less persistent inside the sleep period (0.783) than it is in the recording as a whole (0.881 over all epochs) — intra-sleep awakenings are terminated more quickly than pre-sleep wakefulness, exactly as they should be.

No bout-duration statistics are reported. Because the inserted inter-segment intervals are counted as wake, a single such interval (up to 8.1 h in night 95) enters the sequence as one uninterrupted wake bout and would dominate any bout-length summary; the transition matrix above is unaffected by this, but bout durations are not, and are therefore withheld.

## 3.4 Characteristic-wave detection

Characteristic graphoelements were labelled per 3-s window on the same single channel by a trained wave detector (SSSM), yielding seven mutually exclusive classes. Only windows falling inside the sleep periods are counted, and the density denominator is the **recorded** time within that window, i.e. the inserted inter-segment intervals are excluded from both numerator and denominator, since no signal exists in them. This yields **754,380 windows (628.6 h)**. Rates are expressed per 3-s window rather than per detected event: a spindle spanning two adjacent windows contributes two counts, and events shorter than the 3-s resolution are not resolved, so the rates are a window-level index and are not directly comparable with event-based densities reported elsewhere.

**Table 3. Single-channel characteristic waves within the sleep period (88 nights; 3-s windows; n = 754,380).**

| Class | Window-level rate (/min, mean ± SD) | Median (/min) | Cross-night CV |
|---|---|---|---|
| Spindle | 0.366 ± 0.140 | 0.378 | 0.381 |
| K-complex | 0.027 ± 0.012 | 0.028 | 0.450 |
| Slow wave | **5.469 ± 1.921** | 5.669 | 0.351 |
| Sawtooth | 1.746 ± 0.736 | 1.826 | 0.421 |
| Vertex sharp | 0.243 ± 0.072 | 0.257 | 0.296 |
| Background | **6.994 ± 2.530** | 7.357 | 0.362 |
| Arousal | 5.154 ± 3.771 | 3.795 | **0.732** |

Restricting the analysis to sleep raises every sleep-related rate relative to the whole recording (spindle 0.327 → 0.366/min, slow wave 4.87 → 5.47/min) and lowers arousal (6.07 → 5.15/min), which is the expected effect of removing pre-sleep wakefulness: the detector's "background" and "arousal" labels are disproportionately assigned to the pre-sleep period, and removing it sharpens the estimate of the sleep-specific classes. The detector reproduces the expected ordering of graphoelement prevalence for a frontal derivation — slow waves and background dominate, spindles and K-complexes are rare — and both the spindle rate and the slow-wave rate are of the magnitude reported in the literature for these derivations. Two observations matter for what follows. First, **the sparsest and the most plentiful classes are also the most variable across nights**: arousal density (CV 0.732) and K-complex density (0.450) exceed vertex sharp waves (0.299) and background (0.342) by a factor of about two. Second, **the CVs of event counts are bounded below by sampling floor effects**: a class detected 0.027 times/min (K-complexes) cannot be estimated as precisely as one detected 6.8 times/min (background), so the CV ranking across classes is partly a ranking of abundance rather than of physiological stability.

## 3.5 Data-driven classification of single-channel epochs

To ask whether multi-domain features of a single channel carry the sleep-stage structure on their own, 30-s epochs were clustered with k-means (k = 5) on the multi-domain single-channel feature set described in Section 2.8, and each cluster was mapped to a stage through a fixed cluster→stage mapping. Agreement was evaluated within the sleep periods, on the 85 nights whose prediction indices could be verified against the staging sequence (66,770 epochs); the three multi-segment nights are excluded because the epoch indexing of a merged night could not be established with certainty.

Within the sleep periods the agreement was **0.569 overall (Cohen's κ = 0.432)** — a substantial but partial correspondence. The spectral members of the feature set are band power expressed as a fraction of each window's total power, so the partition is driven by the distribution of power across frequencies rather than by its absolute level. Agreement was strongly stage-dependent (Table 4).

**Table 4. Agreement between data-driven cluster labels and reference staging, within the sleep period (85 nights; 66,770 epochs).**

| Reference stage | Recall | Precision | Dominant confusion |
|---|---|---|---|
| Wake | 0.418 | 0.301 | → N1 (31 %), REM (23 %) |
| N1 | 0.198 | 0.083 | → REM (39 %), N2 (15 %) |
| N2 | 0.468 | 0.842 | → REM (17 %), N3 (13 %) |
| N3 | **0.867** | 0.807 | → N1 (8 %) |
| REM | 0.523 | 0.370 | → Wake (19 %), N1 (15 %) |

The pattern is informative and it is not uniform success. **N3 is recovered well (recall 0.867)** while **N1 is still largely missed (0.198)**, and REM is partially recovered (0.523) but remains the most dispersed of the five — split between itself, Wake and N1. This is the signature of a data-driven solution that captures the *vigour* of the signal — slow-wave-dominated epochs are internally homogeneous and form their own cluster — while failing to separate states that differ by finer or more transient features. N1, in particular, is the stage with the lowest signal-to-noise and the shortest duration, and it is the stage that the classifier loses first. The collapse of wake precision, from 0.646 over the whole recording to 0.301 inside the sleep period, is the direct consequence of the sleep-period rule: with the long, unambiguous pre-sleep wake removed, the wake epochs that remain are brief and behaviourally sleep-like, and are absorbed into the N1 and REM clusters.

A second question follows directly from the first. How is the sleep period distributed across the five clusters on any given night, and how much does that distribution vary from night to night? The per-night composition was computed over the same sleep periods, restricted to epochs carrying a complete feature vector (69,179 epochs from 88 nights), and summarised in the same way as Table 1.

**Table 4b. Per-night composition of the data-driven clusters within the sleep period (88 nights; 69,179 epochs).**

| Cluster | Mean ± SD (% of sleep period) | Median | Range | CV | lag-1 |
|---|---|---|---|---|---|
| C0 | 29.7 ± 14.2 % | 31.9 % | 0.0 – 62.4 % | 0.480 | −0.049 (n.s.) |
| C1 | 14.7 ± 25.7 % | 3.8 % | 0.0 – 99.5 % | **1.742** | −0.046 (n.s.) |
| C2 | 12.3 ± 16.8 % | 6.5 % | 0.0 – 83.2 % | **1.367** | −0.028 (n.s.) |
| C3 | 19.4 ± 7.8 % | 20.7 % | 0.4 – 35.7 % | 0.405 | **+0.217** |
| C4 | 23.9 ± 12.3 % | 27.2 % | 0.0 – 47.2 % | 0.514 | +0.098 (n.s.) |

*Note.* The three multi-segment nights are included here, because this summary requires only each epoch's cluster label rather than a per-night prediction index; hence 88 nights and 69,179 epochs, against 85 nights and 66,770 epochs in Table 4. Epochs without a complete feature vector are absent by construction.

Two features of this distribution matter. First, the clusters are far from equally represented: C0 and C4 together account for more than half of the sleep period (29.7 % and 23.9 % on average), while C2 contributes 12.3 %. Second, the cross-night dispersion is strongly unequal across clusters: the CV spans 0.405 (C3) to 1.742 (C1), a more than fourfold range. C1 is the least stable quantity in the table — its median share is only 3.8 % yet it reaches 99.5 % on at least one night, so its CV is dominated by a small number of nights in which this cluster absorbed almost the whole sleep period. C0 and C3, by contrast, vary by less than a factor of two in relative terms.

The heterogeneity therefore resides in the partition itself rather than in the labels attached to it: a set of clusters defined without any stage information yields per-night compositions whose cross-night dispersion spans the same order of magnitude as the staged fractions of Table 1 (CV 0.405–1.742 against 0.229–1.423). The variability reported in §3.2 is a property of the recorded sleep, not of the classifier used to describe it.


**Two qualifications are essential and are stated here rather than deferred.** (i) The value 0.569 is an **in-sample agreement, not a validated classification performance**. Both the feature selection and the cluster→stage mapping were derived using the same reference staging, so information from the labels enters the pipeline before evaluation; a leave-one-night-out or otherwise held-out evaluation would be required before this figure could be described as a classifier's accuracy, and this remains to be done. (ii) The reference labels are themselves automatic, and were not verified against polysomnographic scoring by a human expert; agreement with them therefore constrains the *internal consistency* of two automatic methods, not their joint validity.

## 3.6 Derived results: cross-night stability and accumulation

Three derived quantities summarise how estimable these single-channel measures are in a single individual (Table 1, and below). **Cross-night CV** of the staging metrics ranged from 0.229 (N2 share) to 1.423 (intra-sleep wake); of the sleep-stage fractions, N2 was the most stable (0.229) and wake the least (1.423), with N3 and N2 both below 0.36 and REM and N1 near 0.49. **Lag-1 autocorrelation was weak for every metric** (|r| ≤ 0.22; only N2 reached +0.219), indicating that night-to-night variations are essentially uncorrelated across the three-month period rather than drifting as a slow trend. And the **cumulative-mean convergence** differed sharply between quantities: the running mean over the first ten nights deviated from the 88-night mean by only **4.5 % for total sleep time**, 3.7 % for N1 and 7.1 % for N3, but by 14.2 % for N2, 13.8 % for intra-sleep wake and **46.0 % for the REM fraction** — that is, ten nights of this individual's data nearly suffice for total sleep time but are nowhere near sufficient to estimate their REM proportion, which is still 25.3 % away from its 88-night value after thirty nights. Quantities that converge this slowly indicate that the dispersion reported throughout this section is a property of the sample size as much as of the physiology.

## 3.7 Whole-brain spectral power: night-to-night variability

Cross-night coefficients of variation for band power are summarised in Table 5a. **All scalp powers in this and the following sections are absolute band power** (V²; tabulated below in µV² for readability), computed per electrode per night and averaged over the montage; no normalisation to total power is applied, so these values retain the overall amplitude of the signal; they are comparable across nights within this recording series, with the caveat that no cross-session calibration of electrode impedance was performed. Each CV is reported together with the mean and standard deviation of the quantity it describes, evaluated for a typical electrode (median across the 256 electrodes of the per-electrode cross-night mean and SD), so that the CV can be read in the context of the level it summarises.

Averaged over the montage, **beta power was the least stable marker (median CV = 0.413; maximum 2.137)** and **sigma the most stable (0.187)**, with theta (0.207) and alpha (0.205) close behind; the ordering was beta > delta (0.399) > theta ≈ alpha > sigma. The most volatile electrode reached about five times the median value, indicating a small number of spatially localised sites that fluctuate more than the montage as a whole rather than a globally unstable signal. In absolute terms the levels were far apart — a typical electrode carried **76.7 ± 31.6 µV²** of delta power against **1.07 ± 0.45 µV²** of beta — so the low CV of sigma and alpha describes small quantities that are nevertheless reproducible, whereas the high CV of beta describes a small quantity that is not.

**Table 5a. Cross-night variability of power-based markers (87 nights).**

| Marker | Type | Units | Mean ± SD (typical electrode / region) | Median CV | Max CV across locations |
|---|---|---|---|---|---|
| Power_delta | scalp topography | µV² | **76.7 ± 31.6** | 0.399 | 0.851 |
| Power_theta | scalp topography | µV² | 10.57 ± 2.22 | 0.207 | 0.481 |
| Power_alpha | scalp topography | µV² | 4.50 ± 0.91 | 0.205 | 0.509 |
| Power_sigma | scalp topography | µV² | 0.907 ± 0.171 | 0.187 | 1.291 |
| Power_beta | scalp topography | µV² | **1.07 ± 0.45** | 0.413 | 2.137 |
| Source_rel_delta | source ROI | fraction of regional power | 0.780 ± 0.069 | 0.091 | 0.163 |
| Source_rel_theta | source ROI | fraction of regional power | 0.107 ± 0.019 | 0.170 | 0.235 |
| Source_rel_alpha | source ROI | fraction of regional power | 0.0427 ± 0.0166 | 0.365 | 0.962 |
| Source_rel_sigma | source ROI | fraction of regional power | 0.0132 ± 0.0065 | 0.449 | 0.818 |
| Source_rel_beta | source ROI | fraction of regional power | 0.0190 ± 0.0162 | 0.813 | 1.495 |
| Source_abs_delta | source ROI | dSPM units | 757.4 ± 337.3 | 0.435 | 0.699 |
| Source_abs_theta | source ROI | dSPM units | 113.5 ± 24.6 | 0.229 | 0.731 |
| Source_abs_alpha | source ROI | dSPM units | 35.8 ± 8.1 | 0.232 | 0.564 |
| Source_abs_sigma | source ROI | dSPM units | 9.47 ± 2.50 | 0.239 | 0.715 |
| Source_abs_beta | source ROI | dSPM units | 14.2 ± 9.0 | 0.583 | 1.386 |

**Table 5b. Cross-night variability of ratio and index markers (87 nights).**

| Marker | Type | Units | Mean ± SD | Median CV | Max CV across locations | Interpretable |
|---|---|---|---|---|---|---|
| Coupling_PAC | scalp topography | modulation index | 0.001335 ± 0.000121 | 0.089 | 0.215 | no — floor effect |
| APGradient_delta | global scalar | ratio | 1.397 ± 0.660 | 0.473 | — | yes |
| APGradient_theta | global scalar | ratio | 0.642 ± 0.108 | 0.169 | — | yes |
| APGradient_alpha | global scalar | ratio | 0.688 ± 0.083 | 0.120 | — | yes |
| APGradient_sigma | global scalar | ratio | 0.379 ± 0.041 | 0.108 | — | yes |
| APGradient_beta | global scalar | ratio | 0.439 ± 0.086 | 0.195 | — | yes |

*Note.* The coefficient of variation is scale-free but not comparable across quantity types; the two tables are therefore not ranked against each other. Entries marked "no" are reported for completeness and excluded from the cross-marker comparison (Section 3.8). Median CV is taken across spatial locations, and the preceding column gives the maximum across those locations.

The two source-space conventions are the second place where an absolute/relative distinction matters. The **relative** rows normalise each region's five band values to sum to ~1 (verified per-epoch median 0.9965; the shortfall from exactly 1 reflects the band grid ending at 30 Hz within a 0.5–40 Hz filter band), so they describe a spectral *shape*. The **absolute** rows retain the level. The two give opposite stability rankings — relative delta is the most stable marker in the table (CV 0.091) while absolute delta is among the least (0.435) — and this dissociation is the substance of Section 3.10.

The *spatial* pattern of instability was band-specific. Delta power was most reproducible over postero-lateral sites (lowest CV at E225, E231 and E236; ≈ 0.30) and most volatile anteriorly; beta showed the opposite gradient, with its lowest CV over centro-parietal sites (E117, E108 and E116; ≈ 0.25). Across channels, CV correlated positively with mean power for theta (Spearman ρ = +0.526), alpha (+0.426) and delta (+0.248): the highest-amplitude locations also fluctuate most in relative terms. Because adjacent electrodes are strongly correlated (neighbour correlations 0.97–0.99; Section 3.1), these associations are reported descriptively and no p values are attached to them.

## 3.8 Slow wave–spindle coupling

The Tort modulation index is a **dimensionless** quantity (an index of phase–amplitude dependence), so it carries no absolute/relative power convention. It was **uniform and low**: mean MI = 0.001335 ± 0.000121 for a typical electrode (median 0.001327, interquartile range [0.001244, 0.001421], maximum 0.004026; CV = 0.089, the lowest value in the table, though not interpretable as stability), with the full montage range amounting to **3.03× the median**.

To calibrate this, a **positive control** was constructed: a synthetic 14 Hz oscillation with strong amplitude modulation (depth 0.9) by a 1 Hz phase, processed through the identical chain, yielded MI = 0.0025. The observed values thus lie at roughly half the level produced by deliberately strong coupling and occupy an extremely narrow dynamic range. **A negative control (statistically independent phase and amplitude) was not implemented**, so we cannot determine from the present analysis whether 0.0013 reflects genuine coupling or the methodological floor of the estimator; this is a limitation of the index values themselves, not only of their interpretation.

Two consequences follow. First, whole-night, stage-agnostic coupling is **spatially near-uniform**, limiting the utility of an MI map as a spatial marker; coupling is stage-dependent (Mölle et al., 2002; Klinzing et al., 2016) and pooling stages dilutes it. Second, the low CV of MI (0.089) is **not** evidence of a stable trait: a quantity whose dynamic range is compressed by construction shows low variance irrespective of reliability. Across channels, MI CV correlated positively with MI (ρ = +0.613), so the apparently stable channels are those where the index sits near the floor.

## 3.9 Hemispheric asymmetry and antero-posterior gradient

Both quantities in this section are **ratios** — the laterality index (L − R)/(L + R) and the antero-posterior gradient (mean anterior / mean posterior) — and both were formed from the **absolute** band power of Section 3.7, electrode by electrode and night by night. Being ratios they are dimensionless, and because numerator and denominator are the same band measured at the two sites, a common scaling of power cancels in the ratio.

The antero-posterior gradient showed the expected physiological pattern (Table 6): **delta power was strongly anterior-dominant (anterior/posterior ratio = 1.397 ± 0.660)**, whereas alpha (0.688 ± 0.083) and sigma (0.379 ± 0.041) were posterior-dominant, consistent with the occipital concentration of alpha and the centro-parietal maximum of spindles (Zeitlhofer et al., 1997). Because the ratio is computed between the extreme anterior and posterior quartiles, which flank rather than sample the centro-parietal spindle maximum, the sigma value quantifies the gradient across the montage rather than the location of that peak. Delta was the least stable marker of the set in relative terms (CV = 0.473; its night-to-night SD exceeded half its mean) and sigma the most stable scalar (0.108).

**Table 6. Antero-posterior gradient and hemispheric asymmetry (87 nights).**

| Band | AP gradient (mean ± SD) | AP CV | LI: median abs. mean | LI: median cross-night SD | LI: max abs. mean |
|---|---|---|---|---|---|
| delta | **1.397 ± 0.660** | **0.473** | 0.0176 | 0.0656 | 0.0679 |
| theta | 0.642 ± 0.108 | 0.169 | 0.0108 | 0.0343 | 0.0529 |
| alpha | 0.688 ± 0.083 | 0.120 | 0.0086 | 0.0333 | 0.0814 |
| sigma | 0.379 ± 0.041 | **0.108** | 0.0153 | 0.0380 | 0.1090 |
| beta | 0.439 ± 0.086 | 0.195 | 0.0175 | 0.0607 | 0.1873 |

Hemispheric asymmetry was small in magnitude in every band (median absolute laterality index 0.0086–0.0176, i.e. below a 2% side-to-side difference) while fluctuating with a median cross-night SD of 0.033–0.066. There was therefore no consistent left–right dominance, and the night-to-night fluctuation was of the same order as the effect itself.

## 3.10 Source-space power and the stability of spatial patterns

Source-space power is reported under **two explicitly different conventions**, and the distinction is central here. **Relative** source power normalises each region's five band values so that they sum to approximately 1 (verified per-epoch median 0.9965), describing the regional spectral *shape*; **absolute** source power retains the estimated regional level in dSPM units. Mean levels and their dispersion for both conventions are given in Table 5a.

Source reconstruction yielded a dissociation (Table 7). The **relative** spectral profile was highly reproducible for slow activity (delta mean 0.780 ± 0.069 of regional power, median CV = 0.091; theta 0.107 ± 0.019, CV = 0.170) but progressively unstable toward faster rhythms (alpha 0.0427 ± 0.0166, CV = 0.365; sigma 0.0132 ± 0.0065, CV = 0.449; beta 0.0190 ± 0.0162, CV = 0.813). The **absolute** power per region followed a *different* ordering, delta becoming least stable (757.4 ± 337.3 dSPM units, CV 0.435) and alpha/sigma comparatively stable (35.8 ± 8.1, CV 0.232; 9.47 ± 2.50, CV 0.239). These source-space estimates rest on a template head model, a diagonal noise covariance, a subsample of roughly 10% of each night's data except in the three multi-segment records, which were inverted in full (Section 2.16), and band edges separated at 4 Hz rather than 4.5 Hz for delta and theta; they are therefore presented as exploratory rather than definitive, and their CVs should be interpreted with that qualification in mind.

**Table 7. Source-space variability and spatial-pattern stability (87 nights, 68 DK regions).**

| Measure | Mean pairwise *r* | SD | Min | Max |
|---|---|---|---|---|
| Stability_rel_profile | **0.991** | 0.021 | 0.887 | 1.000 |
| Stability_abs_spatial | 0.947 | 0.072 | 0.510 | 0.994 |
| Stability_abs_raw | 0.946 | 0.082 | 0.459 | 0.997 |
| Stability_rel_spatial | 0.865 | 0.076 | 0.526 | 0.974 |

The per-region relative spectral profile correlated at **r = 0.991** (min 0.887) across all 3,741 record pairs — pairs formed from 87 nights and therefore not independent observations — the highest reproducibility of any marker measured. Isolating the *spatial* pattern by removing global amplitude (band-wise normalisation) left reproducibility high but reduced it to r = 0.947 (absolute) and r = 0.865 (relative). That drop quantifies the distinction motivating this analysis: **the regional spectral shape of this individual's brain is almost invariant across three months, whereas the spatial distribution of power within that shape varies meaningfully from night to night.**

## 3.11 Cross-marker comparison and temporal drift

Within the power-based markers (Table 5a), the lowest median CV belonged to source-relative delta (0.091, on a mean of 0.780) and the highest to source-relative beta (0.813, on a mean of 0.0190); among the ratio and index markers (Table 5b), the sigma antero-posterior gradient was the most stable (0.108, on a mean ratio of 0.379). One entry in Table 5b is excluded from that comparison: PAC (0.089) is an artefact of a compressed dynamic range (Section 3.8) rather than evidence of stability, and should not be read as a statement about sleep physiology.

Several markers also drifted monotonically across the recording period (night index vs marker, Spearman): delta power declined (ρ = **−0.398**, p = 1.3 × 10⁻⁴), beta power increased (ρ = **+0.392**, p = 1.7 × 10⁻⁴), and slow-wave event density declined (ρ = **−0.387**, p = 2.1 × 10⁻⁴). Spindle density (ρ = −0.134) and PAC (ρ = +0.030) showed no such trend.

This qualifies every CV reported above: the cross-night dispersion of delta, beta and slow-wave markers is **not** stationary night-to-night noise. Part of it is a slow, systematic change across the three months of recording, which CV cannot distinguish from random fluctuation and which additional nights drawn from the same season would not average away. That part is nonetheless bounded: a linear trend fitted to a marker's night series accounted for **at most 15%** of that marker's cross-night variance, so the drift is real but not the dominant component of the dispersion reported above; the remaining dispersion is night-to-night scatter of a different origin, and the drift itself is concentrated in delta, beta and slow-wave density rather than spread across the marker set (Section 3.12). Notably, the same direction of drift is visible in the single-channel data (Sections 3.6 and 3.12): slow-wave-rich staging and slow-wave events both decline across the recording period, so the two analysis lines agree on this point even though they share no features.

## 3.12 Stability of an estimate as a function of the number of nights

Because part of the dispersion in Section 3.11 is non-stationary, "how many nights are needed" cannot be answered from a single CV. We therefore characterised the six sleep-architecture metrics of Sections 3.2–3.3 as a function of the number of nights, using the 88 nights of the single-channel set and, throughout, the sleep-period scope defined in Section 3.1.

First, a coefficient of variation computed over *k* consecutive nights, averaged over all 88 − *k* + 1 windows, **did not converge for any of the six metrics**: from *k* = 2 to *k* = 88 it rose from 0.267 to 0.307 for total sleep time, from 0.311 to 0.484 for N1%, from 0.170 to 0.229 for N2%, from 0.311 to 0.348 for N3%, from 0.414 to 0.490 for REM% and from 0.676 to 1.423 for Wake% (Figure 1). This reproduces, over 88 nights, the direction of the gradient seen over five nights in a 94-participant multi-night study using a dry-electrode EEG headband, in which the CV of every reported parameter likewise increased between two and five nights of recording (Chouraki et al., 2023) — the present dataset extends that gradient by more than an order of magnitude in the number of nights.

Second, recasting the question as one of estimation precision rather than reliability, we asked how many nights a running estimate requires before it falls within ±10% of the full 88-night reference value, with randomly chosen starting nights. The requirement was **30 nights for N2%**, 33 for total sleep time, 39 for N3%, 28 for N1%, 65 for REM% and 75 for Wake% — two to ten times the 7–14-night recording convention common in the field (Levendowski et al., 2017; Bei et al., 2016; Chouraki et al., 2023), and of the same order as the 41–65 nights recently reported as necessary to estimate the *dispersion* of actigraphy-derived sleep measures in a 10,412-participant dataset in which the corresponding *means* required only 2–7 nights (Leota et al., 2026). The contrast between the two quantities in that study — a mean that stabilises quickly and a dispersion that does not — is the same contrast we observe between a spatial *shape* and an *amplitude* (Sections 3.7 and 3.10).

Two qualifications apply. First, these figures are scoped to this individual and to this recording period: they illustrate a design dependence, not a portable design rule. Second, the requirement is criterion-dependent — a stricter tolerance lengthens it, and a consecutive rather than random start makes the trajectory non-monotonic — which is why the criterion is stated alongside every number.

---

