# Discussion 说明性/待核对内容存档（2026-12-28）

> 本文件保存从 `my_manuscript_discussion.md` 移出或改写的句子，以及需要对照原文逐条核对后才能确认的文献信息；仅供写作与审稿回复使用。

## 一、文献待人工核对清单（核对前正文保留现状，核对后再改）

| 文献 | 正文当前表述 | 待确认点 |
| :--- | :--- | :--- |
| [32] Finelli et al. 2001, Neuropsychopharmacology | "prolonged waking changed band power substantially (increasing 0.75–10.5 Hz and reducing 13.25–25 Hz) while altering the individual topography only modestly" | 需查 Neuropsychopharmacology 原文确认 `0.75–10.5 / 13.25–25 Hz` 两个频段；同组 EJN 论文（Functional topography, 2001）摘要写的是 1–10.75 Hz 增加、13–15.75 Hz 减少。另：正文所用 "same shape–amplitude dissociation" 属类比，需确认表述是否过强 |
| [11] Mölle et al. 2002, J Neurosci | "spindle activity in SWS is grouped 400–500 ms after the negative slow-oscillation half-wave" | 需核对具体时延数值与负半波/正半波的描述 |
| [12] Klinzing et al. 2016, NeuroImage | "12–15 Hz fast spindles phase-lock to the slow-oscillation up-state while 9–12 Hz slow spindles lock to the up-to-down transition" | 需核对慢/快 spindle 的频率划分与相位方向 |
| [36] Leguia et al. 2025, Brain Commun | "recorded sub-scalp EEG for a median of 30 consecutive nights in eight healthy participants" | 已核对 8 人、D = 2.5 ± 0.7 vs 4.1 ± 0.5 一致；需确认 "median 30 consecutive nights" 的原文措辞 |
| [37] Mullins et al. 2025, J Sleep Res | "good-to-excellent ICCs for slow-wave activity, K-complex density and spindles ... while macrostructure measures were poorly reproducible" | 原文：TST/%REM/SE 为低 ICC，%SWS/%N2 为中等；"poorly reproducible" 过强，建议改为 "low-to-moderate" |
| [40] Avvenuti et al. 2020, J Neurosci | "large slow waves within individual NREM epochs were more frequent in the right than the left hemisphere in 24 healthy adults; greater asymmetry after callosotomy" | 需核对样本量（24 名健康成人）、波幅阈值与裂脑/胼胝体切断表述 |
| [41] Wick et al. 2024, Sleep | "asymmetric slow-wave sleep varied across nights and did not track the first-night effect" | 需核对原文结论方向与样本/设计 |
| [44] Brunner et al. 1996, J Sleep Res | "muscle artefacts occupy only 2.3% of sleep epochs" | 原文为 2.3% of 4-s epochs（25 名健康青年）；建议写成 "4-s sleep epochs" 避免与 30-s epoch 混淆 |
| [46] Seidler et al. 2023, Front Neurosci | "slow-wave sleep 30–50 min shorter in autumn than in winter–summer in 188 patients (significant as a percentage of total sleep time)" | 需核对 188 例、30–50 min 差值及显著性口径 |
| [47] Weihrich et al. 2025, J Pineal Res | "slow-wave-sleep nadir near the autumnal equinox in 377 patients recorded across two years" | 需核对 377 例、两年跨度与秋分最低点表述 |

已抽查与原文一致、暂无需改动的：Lewandowski [33]（6 导、174 人、2 晚、>89%）、Ong [34]（青少年、限制/恢复、ICC 中等至近完美、低频与 spindle bins 降低、聚类仍可识别个体）、Kyllönen [35]（198 人/396 晚、高频驱动）、Reynolds [38]（12 名青少年、9 晚、慢/快 spindle 各指标所需夜数）、Qin [39]（49 人、每人 8 晚、相对功率 CV 3–17%、N3% 47%）、Cox [8]（28 人、2 晚、N2/N3 稳定）、Levendowski [4]（63 例、2 晚、1 晚够 SWA/spindle、其余 2 晚平均更好）、Whitham [42]（10–200 倍）、Goncharova [43]（宽频、beta 峰）、Liu [45]（≤5%、126/171/938%）。

## 二、本轮从 Discussion 移出/改写的句子

### §4.2（原句，已改写）
> The clusters are therefore best read as a graded partition along the relative dominance of slow activity — the single-channel counterpart of the relative-versus-absolute dissociation discussed below — rather than as new physiological states or a replacement for AASM staging.

改写后只保留 Results 能支持的内容（partial agreement，N3 最好、N1/REM 最差）。如以后要从数据上支持“慢波相对主导梯度”，需由 compute-e 计算各簇的频带相对功率/特征谱并检验单调性。

### §4.6(6)（原条目，已压缩并入 §4.3）
> **(6) An apparent contradiction between absolute and relative forms.** Delta was the *second* most variable scalp power marker in absolute terms (CV = 0.403, after beta at 0.453) but the *most stable* in the source-relative analysis (0.066). The electrode-level relative analysis resolves the apparent sensor–source contradiction: expressed as a fraction of the five-band total, delta was similarly stable at the electrode level (0.083), so the contrast is one of *form* — absolute versus relative — rather than of space — sensor versus source. The reordering is informative — it suggests most of delta's absolute instability is a global amplitude effect rather than a change in spectral profile — but it also means the two forms answer different questions and should not be ranked against one another. One additional qualification applies to the relative measures specifically: the five band fractions sum to one at every location, so their CVs are coupled — a stable delta share necessarily compresses the room available for the other shares to be stable — and they are read as a description of spectral composition rather than as five independent markers.

压缩为两句并入 §4.3（sensor–source reversal 属 form 而非 space；五个相对分数和为 1，CV 相互耦合）。

### §4.7 EMG 段（2026-12-28 compute-e 更新）
原段落的 "Two observations nevertheless argue against a purely myogenic account..." 已替换为两项残余肌电敏感性分析的结果（H7/H8；详见 Results §3.5 "Residual-EMG sensitivity of beta variability"、Methods §2.17）。**2026-12-28 修订**：按用户要求改用原始 250 Hz 数据直接提取的 30–45 Hz EMG 频带功率（32 个侧颞–面颊导），不再使用 flags/被排除导残余 beta 代理。结果：直接 EMG 功率在 Wake 2.02 → N3 0.67 / REM 0.73 µV²（约 3 倍下降），但 beta 相对 CV 在 N1/N3 仍最高（0.539/0.462）、N3 空间相似性最低（0.521）；逐夜直接 EMG 与 beta 相对水平仅中等相关（ρ=+0.314）、与空间 CV 无关（ρ=+0.100），逐电极为中位 r=+0.290，分期内在 N1/N3 弱相关、REM 不相关。旧的代理版结果（ρ=+0.919 等）已删除。原句存档于此供对照。

### §4.6(1)/(2)/(3)/(4) 压缩时略去的细节
- PAC：删去各阶段均值 ± SD、NREM/N2 超额、positive control 倍数换算、REM/N1 surrogate 偏差的逐项展开（结果仍在 Results §3.6、Table 5c）。
- 坏导/整导脱落：删去“interpolation did not merely perturb aggregate results”与“prevalence has been quantified only locally”等解释性句子。
- 源定位：删去 Tikhonov/eLORETA 空间展宽与 stride 丢弃时间结构两句（eLORETA [30] 保留）。与 §4.8 第二条重复的整导脱落归并到 §4.6(2)，§4.8 只保留“无 sleep staging、无系统伪迹评分”的表述。
