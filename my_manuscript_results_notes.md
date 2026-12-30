# Results 说明性/防御性内容存档（2026-12-25）

> 本文件保存从 `my_manuscript_results.md` 移出的解释、辩护与局限性说明，仅供写作/审稿回复使用；Results 正文只保留结果数字与事实。

## §3.1 Database, quality control and exclusions

- 原句：The two sets overlap substantially but are not interchangeable, and the night counts quoted in one part of this section do not apply to the other.
- 睡眠期定义原句：Two consequences are stated explicitly. First, if a night contains no qualifying run, the whole night is retained: the absence of a sustained sleep sequence is itself the physiological finding — an insomnia-like night — rather than a reason to discard data; this applies to three nights (Nathalie-27, -67 and -95). Second, ... the intervals between segments are filled with wake, since no signal exists there.
- 坏导检测原句：Removing the variance gate from the low-correlation criterion would have flagged 15 channels across 11 records, 14 of them vertex-adjacent electrodes (E45, E132, E81, E186, E9) attenuated by the Cz reference rather than defective; the gate thus eliminated ~93% of false positives while retaining all three genuinely dead channels.
- 全导联掉线原句：Such segments contain no signal and yield undefined or near-zero values for every per-epoch feature, and they are a general caution for this dataset. A systematic screen across all records remains to be completed. The single-channel analysis is partly protected against this class of defect by construction: a dropout occurring before a qualifying onset run is discarded along with the rest of the pre-sleep period, and the inserted inter-segment intervals contain no signal that could be mistaken for activity.
- 逐 epoch 排除原句：These criteria target missing signal rather than physiological quiescence, and they deliberately retain motion artefacts, which reflect genuine brain activity; no stage-based selection was applied, so those epoch-level analyses remain wake-inclusive.

## §3.2 Sleep staging and stage-transition dynamics

- 原句：The median is therefore the appropriate summary of intra-sleep wake (coefficient of variation, CV = 1.423).
- 原文：Bout-duration statistics are not reported: because the inserted inter-segment intervals are counted as wake, a single such interval (up to 8.1 h in night 95) would enter as one uninterrupted wake bout and dominate any bout-length summary.
- 原句：This analysis is therefore reported in the Supplementary Material and is not used as evidence in the main text.

## §3.3 Characteristic-wave detection

- 原句：The CVs of event counts are also bounded below by sampling floor effects: a class detected 0.027 times/min (K-complexes) cannot be estimated as precisely as one detected 7.0 times/min (background), so the CV ranking is partly a ranking of abundance rather than of physiological stability.

## §3.4 Data-driven classification of single-channel epochs

- 原句：the three multi-segment nights were excluded because the epoch indexing of a merged night could not be established with certainty.
- 原句：The spectral members of the feature set are band power expressed as a fraction of each window's total power, so the partition is driven by the distribution of power across frequencies rather than by its absolute level.
- 原句：Within the sleep periods the agreement was 0.569 overall (Cohen's κ = 0.432) — a substantial but partial correspondence.
- 原句：The overall agreement is pooled over the 66,770 epochs of this 85-night subset and is therefore not reconstructable from the 88-night stage shares of Table 1.
- 原句：C1 was the least stable quantity in the table — its median share was only 3.8 % yet it reached 99.5 % on at least one night, so its CV was dominated by a few nights on which this cluster absorbed almost the whole sleep period.
- 原句：Although the feature set was selected using stage contrasts, the clusters were fitted without stage labels; their per-night composition therefore provides a complementary description of cross-night variability, of the same order as that of the staged fractions in Table 1 (CV 0.405–1.742 against 0.229–1.423).
- 原段（两项限定）：Two qualifications apply. (i) 0.569 is an in-sample agreement, not a validated classification accuracy: both feature selection and the cluster→stage mapping used the same reference labels, and a held-out evaluation remains to be done. (ii) The reference labels are automatic and were not verified against human scoring, so the comparison constrains the internal consistency of two automatic methods, not their joint validity.

## §3.5 Whole-brain spectral power: night-to-night variability

- 原句：Because the five fractions of a channel sum to one, the five relative CVs are not independent; they describe the lability of the spectral composition, which is dominated by a stable slow-activity share and labile fast-activity shares.
- Table 5a note 原句：The five relative fractions sum to one at every location-night, so the relative measures are coupled and describe spectral composition rather than five independent markers.
- Table 5b note 原句：The coefficient of variation is scale-free but not comparable across quantity types; the two tables are therefore not ranked against each other.
- 原 framing 句：To ask whether the cross-night heterogeneity of the whole-brain spectrum depends on how sleep states are defined, the same analysis was repeated within each YASA stage and within each k-means cluster.
- 原段：Within-state similarity was therefore moderate to high in both partitions (0.60–0.90), and the band-wise ordering was preserved. Conditioning on a single state did not remove the cross-night correlation, and the close correspondence of the YASA and k-means results indicates that the heterogeneity of the whole-brain spectrum is not solely a consequence of changing state composition or of one particular state definition.
- β 空间格局原句（已按 226 导数据更正）：The spatial pattern also changed character: absolute beta was unstable chiefly at a focal left-temporal hotspot, whereas relative beta was diffusely unstable across the entire montage.
- 更正依据（`Nightly_Scalp`，87 夜、226 保留导）：绝对 beta CV 中位 0.453，最大 2.212 在 E110（后部中线附近单导；其余导 0.221–1.105，次高 1.105），并非左颞热点；相对 beta CV 范围 0.489–1.698，中位 0.979，全montage普遍偏高。

## §3.6 Phase–amplitude coupling between slow and spindle bands

- 原句：A negative control (statistically independent phase and amplitude) was not implemented.
- 2026-12-27 更新：§3.6 整节改写为清洗后 226 导、87 夜口径，并新增 YASA 分期分层 MI（Table 5c）、正对照 0.078、随机时间滞后替代与配对超额。旧 §3.6 数字（whole-night MI 0.001335 ± 0.000121、median 0.001327、IQR [0.001244,0.001421]、max 0.004026、范围 3.03×、CV 0.089、MI–CV ρ = +0.613、正对照 0.0025）已被替换；旧全夜值为未清洗 256 导口径。新全夜值：0.001376 ± 0.000128（median 0.001358, IQR [0.001242,0.001472], max 0.005989, 范围 4.41×, CV 0.093, MI–CV ρ = 0.439）。

## §3.7 Hemispheric asymmetry and antero-posterior gradient

- 原句：Because the ratio uses the extreme anterior and posterior quartiles, the sigma value quantifies the gradient across the montage rather than the location of the centro-parietal spindle maximum.

## §3.5 频带统一记录（2026-12-25 已解决）

- 原不一致：电极级 delta 0.5–4.5 / theta 4.5–8、分母 0.5–30；源空间 delta 0.5–4 / theta 4–8、分母 0.5–40；PAC delta 0.5–4。
- 2026-12-25 按用户决定统一：全研究（电极级 PSD 与源空间）统一为 delta 0.5–4、theta 4–8、alpha 8–12、sigma 12–16、beta 16–30 Hz；相对功率分母均为五带之和（0.5–30 Hz）。
- 重算口径：电极级重新清洗+PSD（新目录 `heterogeneity_reg_epi_4hz/psd`，复用原插值 flags）；源空间绝对功率不变（原源频带已是统一频带），相对功率由逐 epoch 五带和归一化后取中位数重算。
- Part I 单通道频谱特征仍为其历史口径（delta 0.5–4、theta 4–8、alpha 8–13、beta 13–30、gamma 30–45 Hz，见 data/README 与 feature_101night_analy.py），未重算；Supplementary Table S1 已改为如实描述该口径。

## §3.8 Source-space power and the stability of spatial patterns

- 原句（局限性）：These estimates rest on a template head model, a diagonal noise covariance, and a roughly 10% subsample of each night except in the three multi-segment nights, which were inverted in full; the source-space re-filtering uses slightly different band edges. They are therefore exploratory.
- 原句：... across all 3,741 night pairs, which were formed from 87 nights and are therefore not independent.

## §3.9 Cross-marker comparison and temporal drift

- 原句：One entry in Table 5b is excluded from that comparison: PAC (0.089) is an artefact of a compressed dynamic range rather than evidence of stability.
- 原段：This qualifies the CVs of delta and beta power: part of their cross-night dispersion is a slow systematic change rather than stationary noise. ... so the drift is real but not the dominant component.（Discussion §4.5 已保留相应讨论）

## §3.10 Stability of an estimate as a function of the number of nights

- 原句：Because part of the dispersion in the cross-marker comparison is non-stationary, "how many nights are needed" cannot be answered from a single CV.
- 原句：These figures are scoped to this individual and this recording period: they illustrate a design dependence, not a portable design rule.

## 待 compute-e 确认/统一的数字口径（2026-12-30，供补充材料定稿）

1. **分型周期（fractal cycle）**：Results §3.3 正文仍为 2.31 cycles/夜、median 91.2 min、surrogate 4.53、无夜显著、duration ρ = 0.17 (p = 0.17)；但当前 `data/aperiodic/summary.json`、`per_night.csv`、`cycles.csv` 与 F7/F8 图给出：85 夜、214 个 fractal cycles（均值 2.52/夜）、fractal 周期时长中位 86.5 min（classical 85.0）、null 均值 3.20、Wilcoxon p = 0.82、1/85 夜 p < 0.05、`n_both` = 68、duration Spearman ρ = +0.139 (p = 0.26)。需确认哪一版为最终口径并同步 Main Results、Supplementary Table S3、F7/F8 与 captions。
2. **过渡矩阵 04 图 vs Table 2**：`fig/04_transition_matrix.png` 显示 Wake→Wake 74.3%，而 `data/part1_sleep_period_transitions.csv` 计算为 78.3%，与主文 Table 2 的 0.783 一致；需按主口径重绘 04（并检查 05 的 25 panels 是否基于同一数据），或确认 Table 2 用哪版。
3. **聚类混淆矩阵 9.1 标题 vs Results**：9.1 图标题 `Acc = 0.590, ARI = 0.326`，Results §3.4 为 `agreement = 0.569, Cohen's κ = 0.432`；需说明二者定义（per-night 平均 vs pooled；ARI vs κ）或统一，补充图注目前避免复述冲突数字。
4. **Figure 1 指标数**：`11_cv_cumulative_convergence.png` 含 19 个指标（`_fig_shared` / AI_HANDOFF 记录），Results §3.10 写 “twelve metrics”；需确认图和正文哪边为准，并统一 11c 的对应表述。
5. **睡眠期 epoch 总数**：Results §3.1 写“retains 76,744 of 87,347 epochs”，但聚类拟合集写 78,766 sleep-period epochs（88 nights，`data/epoch_labels_kmeans_k5.csv` 实测 78,766 行）；需核对两处口径（是否含/不含插入段、不同过滤步骤）并统一。
6. **补充材料编号/主文引用**：H7/H8 已按 `Supplementary Fig. S7/S8` 处理；主文 caption 的 `S1 (lateral/medial view)` 已改为 `H4 (lateral/medial view)` 以避免与补充 Figure S1 冲突，如另有图号方案请告知。
