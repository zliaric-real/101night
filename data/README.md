# 数据说明 · Data description

本目录收录稿件 Results 全部数字的源文件。生成日期 2026-11-27。所有文件均由原始 101 Night 数据集经固定代码管线产出，不含逐 epoch 特征缓存（见第 5 节）。

---

## 1. 数据基础与两条分析线

101 条记录 → 94 条含完整原始信号 → 92 条可分析 → **88 个独立夜**（3 个夜由多段重录构成：Nathalie-27、-34、-95）。

| 分析线 | 夜数 | 范围 | 用到的通道 |
|---|---|---|---|
| Part I 单通道 | **88** | 睡中（sleep period） | E21（EEG）+ E248（EOG） |
| Part II 全脑 | **87** | 全记录（含清醒） | 全部 256 导 |

87 = 88 − Nathalie-3。该夜三个通道（E132、E186、E196）被插值，其频带功率达全导中位数的 270 倍，若不剔除会主导任何跨夜离散统计。Part I 不受影响，因为 E21 与 E248 均非插值通道。

**睡眠期定义**：从记录起点扫描，第一个连续 10 个非清醒 epoch（5 min）标记睡眠起始，其前全部丢弃；末端裁到最后一个非清醒 epoch。夜内清醒保留。无合格起始段的夜（27、67、95）整夜纳入。

---

## 2. Part I：睡眠结构与单通道统计（88 夜）

| 文件 | 内容 | 规模 |
|---|---|---|
| `part1_sleep_period_summary.json` | 全部汇总统计：分期构成、转移矩阵、特征波密度、累积收敛 | 1 个 json |
| `part1_sleep_period_per_night.csv` | 逐夜睡眠期与分期 | 88 行 × 22 列 |
| `part1_sleep_period_transitions.csv` | 睡眠期内分期转移计数矩阵（行=当前，列=下一） | 5 × 5 |
| `part1_sleep_period_waves.csv` | 逐夜 7 类特征波计数与每分钟密度 | 88 行 × 17 列 |
| `part1_sleep_period_classif.csv` | 逐夜聚类-分期一致率 | 88 行 × 6 列 |

`part1_sleep_period_per_night.csv` 关键列：`n_epoch_full`（裁剪前 epoch 数）、`onset_epoch`（睡眠起始索引）、`head_trimmed`/`tail_trimmed`（裁剪量，min）、`n_epoch_win`（保留 epoch 数）、`sleep_period_h`、`tst_h`（非清醒总时长）、`fW`–`fREM`（各期占比，0–1 小数，非百分数）。

对应稿件：§3.2（Table 1）、§3.3（Table 2）、§3.4（Table 3）、§3.6、§3.12。

---

## 3. Part I：数据驱动分类（k = 5）

| 文件 | 内容 | 规模 |
|---|---|---|
| `epoch_labels_kmeans_k5.csv` | 逐 epoch 聚类标签 | 78,766 行 × 5 列 |
| `part1_cluster_composition.csv` | 逐夜五簇构成 | 88 行 × 7 列 |
| `kmeans_step1_report.txt` | 拟合过程记录（维数、inertia、映射、ARI） | 文本 |

`epoch_labels_kmeans_k5.csv` 列：`night`、`epoch`（该夜原始 30-s 索引）、`yasa_label`（0=Wake, 1=N1, 2=N2, 3=N3, 4=REM）、`cluster`（0–4）、`file`。

`part1_cluster_composition.csv` 列：`night`、`n_epoch`（该夜进入计算的 epoch 数）、`fC0`–`fC4`（各簇占比，0–1）。

**三个不同的 epoch 计数不可互换**：

| 数值 | 含义 |
|---|---|
| 78,766 | k=5 拟合集：88 夜睡中且特征向量的完整 epoch |
| 66,770 | 一致率评估集：85 夜（剔除 3 个多段夜，因逐夜预测索引不可证） |
| 69,179 | 簇构成统计集：88 夜（只需 epoch 的簇标签，无需逐夜预测索引） |

对应稿件：§3.5（Table 4、Table 4b）。

---

## 4. 收敛与所需夜数（88 夜）

| 文件 | 内容 |
|---|---|
| `fig1_cv_and_deviation.csv` | Figure 1 数据：k = 2…88 的滑窗 CV 均值与顺次累积偏离，6 个指标 |
| `nights_needed_pm10.csv` | 达到 ±10% 容差所需夜数（滑窗均值的 95 分位判据） |

`fig1_cv_and_deviation.csv` 列：`k_nights`、`cv_sliding_<指标>`（所有 88−k+1 个连续窗口 CV 的平均）、`dev_consecutive_<指标>`（从第 1 夜起的累积均值相对全样本的偏离）。

`nights_needed_pm10.csv` 结果：N2 % 30、TST 33、N3 % 39、N1 % 28、REM % 65、Wake % 75 夜。

对应稿件：§3.12、Figure 1。

---

## 5. Part II：全脑异质性（87 夜）

| 文件 | 内容 | 规模 |
|---|---|---|
| `part2_heterogeneity_87nights.xlsx` | 8 个空间标记的逐夜值、跨夜统计、拓扑相关矩阵、源空间两套口径 | 3.7 MB，多工作表 |

包含 Table 5a（功率类标记）、Table 5b（比值与指数类标记）、Table 6（前后梯度与半球不对称）、Table 7（源空间稳定性）的全部源数据，以及 256 导逐夜频带功率与 68 脑区 × 5 频带矩阵。

对应稿件：§3.7、§3.9、§3.10、§3.11。

**2026-12-22 更新**：`Power_*` 与 `Source_*` 相关表（`CV_Scalp` 的 Power 行、`Nightly_Scalp` 的 Power 列、`CV_Source`、`Nightly_Source`、`Source_Stability`、`Summary` 对应行）已改用侧颞–面颊（lateral temporal–facial）肌电清洗后数据（12–40 Hz 回归 + 逐 epoch 插值）。全脑电极级 CV 的统计/作图与源定位排除清洗前 87 夜中位 rel_beta > 0.016 的 30 个肌电重导（E62…E98、E162…E202；源定位 88 夜以剩余 226 导平均参考重算 dSPM）；`CV_Scalp` / `Nightly_Scalp` 仍保留 256 导原始值，H1b/H1c 只对 226 导插值。其余特征（SpindleDensity/PAC/Laterality/APGradient）未在本次更新范围；新旧对照见 `heterogeneity_cv_compare_emgclean.csv`。`Source_Stability` / `Summary_Stability` / `Summary` 中仍保留 `Stability_abs_spatial` 与 `Stability_rel_spatial` 两个逐带跨区归一化诊断值，但正文（2026-12-23 起）只报告 `Stability_rel_profile` 与 `Stability_abs_raw`。

**2026-12-25 更新（频带统一）**：Part II 全研究统一频带为 delta 0.5–4、theta 4–8、alpha 8–12、sigma 12–16、beta 16–30 Hz，相对功率分母统一为五带之和（0.5–30 Hz）。电极级 PSD 以新频带重新清洗/计算（`heterogeneity_reg_epi_4hz/psd`，88 夜，复用原逐 epoch 插值 flags）；源空间绝对功率不变（原源频带已是 delta 0.5–4 / theta 4–8），相对功率按逐 epoch 五带和归一化后取中位数重算。`Power_*` / `Source_*` 相关表、`heterogeneity_cv_compare_emgclean.csv`、H1b/H1c/H4/S1 与 fig1 5×5 图均已按新频带更新；PAC 仍为 delta 0.5–4 / sigma 12–16（与统一口径一致）。

**2026-12-27 更新（PAC 分阶段与清洗口径）**：PAC 改为与 Part II 其他标记相同的口径（`heterogeneity_reg_epi_4hz/pac_nrem`，87 夜、肌电清洗后 226 导）；新增按 YASA 分期（Wake/N1/N2/N3/REM/NREM，NREM = N1–N3，每 stage–night ≥10 个 30-s epoch）的 MI、随机时间滞后替代 MI 与配对超额；正对照更正为 0.078（旧 0.0025 与合成定义不符，见 `code/PAC/README.md`）。`data/pac/` 新增 `pac_nrem_stage_per_night_channel.csv`（87 夜 × 226 导 × 分期观测/替代 MI，19,662 行 × 16 列）与 `pac_nrem_stage_summary.csv`（Table 5c 源数据）；`part2_heterogeneity_87nights.xlsx` 的 `Summary` / `CV_Scalp` / `Nightly_Scalp` 中 `Coupling_PAC` 已更新为清洗后 226 导全夜口径（30 个肌电重导对应单元格置空），并新增 `PAC_Stage` 工作表。旧的 92 夜 × 256 导 PAC 文件（`data/pac/*_pac.npz`、`pac_mi_long.csv`、`pac_mi_per_night_channelstats.csv`）保留作历史对照，不再对应正文数字。

**2026-12-28 更新（残余肌电敏感性分析，直接 EMG 频带口径）**：新增 `data/emg_sensitivity/` 目录。直接 EMG 指标由脚本 `raw_emg_band_extract.py` 从原始 250 Hz `.mff`（`signal1.bin` 逐块解析，未经 40 Hz 低通和肌电回归）计算：32 个侧颞–面颊导（LEFT_REF + RIGHT_REF）每 30 s epoch 的 30–45 Hz Welch 功率（µV²）的中位数；同时保存 30–40 Hz、40–45 Hz 与原始 16–30 Hz beta 作为敏感性指标。逐 epoch 结果在计算端 `heterogeneity_reg_epi_4hz/raw_emg/{night}_raw_emg.npz`（不入 Git）。
- `emg_nightly_metrics.csv`：87 夜逐夜直接 30–45 Hz EMG 功率（及子带/原始 beta）、分期 EMG 水平与逐夜 beta 指标（相对/绝对水平、电极间空间 CV、相对 87 夜中位图的偏差）；
- `emg_stage_beta_summary.csv`：Wake/N1/N2/N3/REM 各状态内五频带相对功率跨夜 CV（Table 5a 口径与 epoch-mean 口径，中位/最大）、beta 绝对 CV、beta 空间相似性 r（共同 83 夜）与各状态直接 30–45 Hz EMG 功率（中位、IQR）；
- `emg_stage_electrode_maps.csv`：各状态逐电极（226 导）mean / CV 相对 beta（含 Table 5a 口径与 epoch-mean 口径），用于 H7 地形图；
- `emg_electrode_beta_emg.csv`：226 导逐电极相对 beta 与直接 30–45 Hz EMG 功率的跨夜 Spearman 相关；
- `emg_stage_correlations.csv`：各状态内逐夜 beta 与直接 EMG 功率的相关（夜水平与逐电极中位）；
- `emg_correlation_matrix.csv`：直接 EMG 指标（30–45 / 30–40 / 40–45 Hz、原始 beta）与各 beta 指标的逐夜 Spearman 相关矩阵。

对应脚本 `code/heterogeneity_formal/raw_emg_band_extract.py`（原始数据提取）、`emg_sensitivity_analysis.py`（分析）与 `h7_h8_emg_sensitivity_figures.py`（作图）；图件 `fig/heterogeneity_formal/H7_emg_beta_stage_sensitivity.{png,pdf}`、`H8_emg_beta_correlations.{png,pdf}`；正文 Results §3.5「Residual-EMG sensitivity of beta variability」与 Discussion §4.7 肌电段。2026-12-28 早前基于 flags/被排除导残余 beta 的代理版本已废弃并删除。

---

## 6. 未包含的中间数据

以下文件体积大或属中间缓存，未收录；如需复现可由原始数据重新生成：

| 类型 | 说明 |
|---|---|
| `features_pkl_3/features_night*.pkl` | 逐 epoch 约 1,688 维特征（92 个文件，约 1.1 GB） |
| `heterogeneity_formal/psd/*.npz` | 256 导 × 5 频带 × 逐 epoch 功率张量（88 个） |
| `heterogeneity_formal/source/*_src.npz` | 68 脑区 × 5 频带源空间矩阵（88 个） |
| `*.mff` / `*_eeg.fif` | 原始记录与预处理后的连续数据 |

---

## 7. 复现要点

- 聚类：k-means，k = 5，`n_init = 50`，`max_iter = 500`，`random_state = 42`，无平衡采样。42 维特征经分组标准化后做 L2 归一化。
- 稳定性已检验：8 个不同 `random_state` 下全记录一致率 0.5859–0.5861（SD = 0.0001），inertia 恒为 4.6511 × 10⁴，即解为全局最优而非随机波动。
- 单通道频谱特征的频带为 delta 0.5–4、theta 4–8、alpha 8–13、beta 13–30、gamma 30–45 Hz，各带功率以该窗口总功率为分母；全脑/源空间分析的频带为 delta 0.5–4、theta 4–8、alpha 8–12、sigma 12–16、beta 16–30 Hz（2026-12-25 起统一；相对功率分母为五带之和 0.5–30 Hz）。两者 alpha/beta 定义不同源，不可混用。
