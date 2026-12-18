# AI 交接文档 v2（2026-12-07）

> 新任务开始时，只需说明："读取 `D:\BaiduSyncdisk\当前任务\文章\paper\AI_HANDOFF_v2.md`，继续论文工作。"
> 问题追踪表在 `D:\BaiduSyncdisk\当前任务\文章\paper\论文问题清单.md`。

---

## 1. 项目与当前稿件

- 单被试（N=1）、101 晚连续家庭密集阵列 EEG（256 导，EGI）睡眠研究，重分析。
- **当前权威文件**（只改这四个）：
  - `my_manuscript_introduction.md`
  - `my_manuscript_method.md`
  - `my_manuscript_results.md`
  - `my_manuscript_discussion.md`
- **已作废，不要修改**：`整理.docx`、`manuscript_results_revised_v2/v3.md`、`manuscript_methods_revised_v8.md`、`manuscript_discussion_revised_v2.md`。
- Introduction 与 Methods 基本定稿；Results/Discussion 需与前面保持一致。

## 2. 已定决策（不要重新讨论）

1. **k=5 保留**，不改为 k=4；k=4 线不进正文。
2. **主分析口径**：睡眠期 = 首个连续 10 个非清醒 epoch（5 min）起，至最后一个非清醒 epoch 止；多段夜 27/34/95 在周期/分型分析中排除。
3. **§2.6 已由"非周期分析"改为"睡眠周期分析"**：经典周期为主，分型周期降为**补充材料**。
4. Table 1 中 Aperiodic 行已删除；§2.8 Step 6 中 "aperiodic parameters" 已删除。
5. 分型周期：**逐夜 z 化**（跨夜拼接 z 已证明退化，0.20/夜，弃用）；**用 beta = −slope**（峰对应 REM）；参数照 Rosenblum：SG 阶 5 / 帧长 101、min peak distance 40 epoch、prominence 0.9、不限峰高、睡眠期内清醒保留。
6. 全部单图脚本输出 **PNG + PDF**。

## 3. 关键数字（最新一轮）

### 睡眠分期（88 夜，5 min 起始点）
- 75,349 epoch，睡眠期 7.14±1.88 h，TST 6.49±2.00 h
- W 11.0 / N1 7.7 / N2 41.4 / N3 26.1 / REM 13.8 %

### 经典周期（84 夜，Feinberg 口径）
- 334 个周期，**3.98/夜**；完整 269，不完整 65
- 时长 **95.4 ± 47.7 min（中位 85.0）**
- 跨夜 CV：周期数 0.319、平均时长 0.364、首周期 0.587
- 夜内 CV 中位 0.384（75 夜 ≥3 周期）
- 漂移：周期数 ρ=+0.109 (p=.33)、时长 ρ=−0.129 (p=.24)，均不显著
- 按序号均值：103.1 / 114.2 / 100.7 / 75.9 / 59.2 / 55.9（峰值在第 2 周期）

### 分型周期（85 夜；仅补充材料）
- **2.31/夜**，196 个；时长中位 91.2 min
- 面子效度：**70% 的峰落在 REM ±5 min**（REM 基础占比 14%）
- 与经典周期：时长 r=+0.171 (p=.17)、周期数 r=+0.323 (p=.003)
- 零模型（相位随机化 200 次）：观测 2.31 vs 替代 **4.53**，p<1e-4，0% 夜显著
- 结论：不构成独立周期证据；跨夜拼接 z 敏感性 = 0.22/夜（退化）

### 收敛图（fig 11）
- 19 个指标（5 期绝对时长 + 5 期占比 + TST + 周期数 + 周期时长 + 6 类特征波）
- **19/19 随窗长 k 上升**；CV(k=N) 如 Wake% 1.373、N2% 0.208、Spike 类 0.39–0.61

## 4. 代码与产物

- 环境：`D:\python39\python.exe`；matplotlib 3.9.4，mne 1.8.0；**不是 git 仓库**，改前先备份。
- 单图脚本目录：`code\single\`；分析脚本：`code\`；图输出：`fig\`。
- **脚本 → 图**：
  | 脚本 | 输出 |
  |---|---|
  | `single/fig01_sleep_staging_heatmap.py` | 01_sleep_staging_heatmap |
  | `single/fig03_stage_duration_absolute.py` | 03_stage_duration_absolute |
  | `single/fig04_transition_matrix.py` | 04_transition_matrix |
  | `single/fig05_transitions_all_pairs.py` | 05_transitions_all_pairs |
  | `single/fig06_feature_wave_counts.py` | 06_feature_wave_counts |
  | `single/fig09_confusion_matrix.py` | 9.1_confusion_matrix_{counts,normalized} |
  | `single/fig92_tsne.py` | 9.2_tsne |
  | `single/fig10_elbow_kmeans.py` | elbow_kmeans |
  | `single/fig11_cv_cumulative_convergence.py` | 11_cv_cumulative_convergence |
  | `single/fig_hypnogram_3nights.py` | fig_hypnogram_3nights |
  | `single/fig1_topography_{kmeans,yasa}.py` | fig1_topography_* |
  | `single/fig2_sim_{kmeans,yasa}.py` | fig2_sim_*（各含全量 + 平均版） |
  | `single/cycle_features.py` | `data/cycles/*` |
  | `single/fig12_cycle_structure.py` | fig12a_cycle_ladder、fig12b_cycle_duration |
  | `single/fig13_fractal_structure.py` | fig13a_fractal_ladder、fig13b_fractal_duration |
  | `code/fractal_cycles_rosenblum.py` | `data/aperiodic_rosenblum/*` |
  | `code/aperiodic_cycles_analysis.py` | `data/aperiodic/*`（旧版，已不作为主结果） |
  | `code/fig06_aperiodic_stability.py`、`fig07_cycle_mismatch.py` | F7/F8/F9、F10（补充材料层面） |

- 数据：`data/pkl/features_pkl_3/`（逐 epoch 特征）、`data/psd/*.npz`（5 频带 × 256 导）、`data/cycles/`、`data/aperiodic_rosenblum/`。
- 斜率频带实际为 **0.3–35 Hz**（原文 0.3–30），无法在本地重算。

## 5. 待办（按优先级）

1. **Methods 引用补全**：分型周期的零模型应写成 "phase-randomised surrogates (Theiler et al., 1992)"，并注明零假设是线性高斯过程；不要称 "permutation test"。
2. **可选**：补 IAAFT 零模型（Schreiber & Schmitz, 1996），排除"高斯化导致零分布偏高"的替代解释。
3. **特征总数**：删除 aperiodic 两维后 1,688 → 1,686，三处（§2.7、§2.8、Introduction）尚未统一。
4. **夜数口径**：Results 表 1 用 88 夜，周期分析 84 夜、分型 85 夜；需在正文说明差异来源（排除 27/34/95 与 1 夜 <30 min）。
5. **图号**：fig12/fig13 与新 Results 段落中的 "Fig. 12" 需与最终图序对齐。
6. **Discussion**：尚未讨论睡眠周期（缩短趋势、CV 与宏观指标同量级）；新增 Results 段落后需补 3–5 句。
7. `论文问题清单.md` 中 Q 系列仍有未关闭项（单位、频带口径等），以该文件为准。

## 6. 协作规则

- 全程中文；报告问题要简洁，先给结论再给依据。
- **所有代码/文字修改，先给方案、经确认再执行**。
- 不改作废文件；改稿新建文件时保留旧版。
- 数字必须注明口径（epoch / 夜 / 记录 / 单元）。
