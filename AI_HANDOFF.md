# 101 Nights 项目交接文档（AI → AI）

> 生成时间：2026-10-21
> 用途：让另一个 AI 在最短时间内接续本项目的分析、写作与绘图工作。
> 阅读顺序建议：§1 路径 → §2 数据口径 → §3 分析线 → §4 手稿版本 → §7 已知问题 → §10 协作规矩。

---

## 1. 路径与环境

| 项 | 位置 |
|---|---|
| 原始数据 | `D:\101Night\`（101 个 `.mff` 目录） |
| 代码根目录 | `E:\zhaochenhao\101night_analy\101night-master\` |
| 手稿 | `E:\zhaochenhao\101night_analy\manuscript_*.md` |
| 论文蓝图 | `E:\zhaochenhao\101night_analy\PAPER_FRAMEWORK.md` |
| Python 环境 | conda `eeg_101night`（Python 3.11、numpy 1.26.4、mne 1.12.1、yasa 0.7.0） |
| 版本控制 | **项目不是 git 仓库**；改任何源码前必须先复制备份 |

**当前生效的手稿版本（重要，别改错文件）**

- Methods：`manuscript_methods_revised_v7.md` ← 最新
- Results：`manuscript_results_revised_v2.md`
- Discussion：`manuscript_discussion_revised_v2.md`
- Introduction：`manuscript_introduction_revised.md`

**不要修改** `manuscript_methods_revised_v4/v5/v6.md`——它们是过程稿，仅用于追溯。

---

## 2. 数据口径（最容易出错的部分）

### 2.1 样本量链条

```
101 个 .mff
 → 94 个有完整 signal1.bin（7 个公开档案缺失）
 → 92 条可分析记录（Nathalie-43/45 损坏）
 → 88 个独立夜（27/34/95 各贡献多个文件）
```

三条分析线的 N 不同，**不可混用**：

| 用途 | 夜数 | 文件数 | 说明 |
|---|---|---|---|
| Part I 单通道 | **86 夜** | 90 文件 | 3 个多段夜已拼接 |
| Part II 全脑（正式集） | **87 夜** | — | 排除 Nathalie-3（插值 3 个坏道） |
| Part II 全脑（原始） | 88 夜 | — | 含 Nathalie-3 |
| 逐 epoch PSD | **88 夜 / 86,043 epochs** | 88 npz | 与标签交集 86 夜 |

### 2.2 电极与参考（已核实，勿沿用旧稿错误）

- **E21 = Fz**（额中线），**不是 Cz**
- **EOG = E248**（左眼下眶）
- 硬件参考 = 顶点，通道名 VREF = 传感器 E257
- EGI 256 导的坐标：x ∈ [−0.080, 0.080]，y ∈ [−0.100, 0.108]，**纵向比横向长**，2D 投影最大半径 0.1462

### 2.3 关键数据产物

| 产物 | 路径 | 形状/内容 |
|---|---|---|
| 逐 epoch PSD | `heterogeneity_formal/psd/*.npz` | `power` = (n_epoch, 5, 256) float32；`bands` = delta/theta/alpha/sigma/beta |
| 逐 epoch 源功率 | `heterogeneity_formal/source/*_src.npz` | 88 个；`roi_rel`/`roi_abs`/`roi_per_epoch_rel` |
| 逐 epoch 特征 | `features_pkl_3/*.pkl` | 90 个，86 夜，83,859 epochs，1,703 列 |
| 夜级汇总 | `heterogeneity_formal/heterogeneity_results_exclNathalie-3.xlsx` | 含 `Nightly_Scalp` 表 |
| 分期 | `features_pkl_*/**.pkl` 的 `sleep_stages.stages` | Timestamp 索引的 Series |

### 2.4 分段夜处理规则

27/34/95 三夜由多个 `.mff` 段组成：
- 段归属按**文件名**
- 段顺序按文件内 `recording_date`
- 段间空白**填清醒**
- 入睡搜索只在最早一段内进行

---

## 3. 分析线全清单（5 条聚类 + 其他）

### 3.1 五条聚类线（k 与特征空间均不同，勿混算）

| # | 线 | 特征 | 维度 | 样本 | k | 定 k 证据 | 产物 | 状态 |
|---|---|---|---|---|---|---|---|---|
| 1 | **全脑频域（主线）** | 5 频带 × 256 导，逐导跨频带相对功率 | 1,280 | 84,401 → 建模型 84,264 epochs / 87 夜 | **4** | Kneedle 与 CLR-DB 独立同选 4；bootstrap ARI 0.9956±0.0023（k=5 崩塌至 0.5506）；Ward 0.83；跨夜分半 0.997 | `heterogeneity_formal/clusters/`、`clusters/k4_model/` | **论文正式口径** |
| 2 | 源空间 | 68 DK 区 × 5 频带，逐 ROI 相对功率 | 340 | 8,483 epochs | 4 | ⚠️ 四判据不一致：Kneedle=4、bootstrap 最稳=3、Ward=2 | `source_clusters/` | 正式但证据弱 |
| 3 | 联合 | 1,280 + 340 | 1,620 | 8,483 epochs | 4 | Kneedle=4；bootstrap 0.9843；跨夜 0.9948 | `joint_clusters/` | 正式 |
| 4 | 夜 × 通道 | 5 Power + 4 事件/耦合标记 | 9 | **22,272 单元**（87 夜 × 256 导） | **6** | Kneedle=6（A/B 两口径一致），但 bootstrap 仅 0.83±0.25 | `wholebrain_markers/` | 正式但弱 |
| 5 | 单通道多域 | E21+E248 的 PSD/熵/catch22/RQA/tsfresh/SSSM | ~1,688 | 76,603 epochs | 5（另有 k=6 版） | 肘部+轮廓；**曾用 YASA 五类平衡采样（已废弃）** | `models/kmeans_5clusters.joblib` | **已从 Methods 删除** |

### 3.2 跨空间一致性（同一批 epoch 的 ARI）

- 联合 k=4 ↔ 频域 k=4：**0.7121**
- 联合 k=4 ↔ 源空间 k=4：0.4194
- 频域 k=4 ↔ 源空间 k=4：0.3131

### 3.3 其他分析

- 睡眠分期：YASA 0.7.0，E21+E248，五期
- SSSM 事件检测：7 类，3 秒窗，非重叠
- 非周期（IRASA）：仅补充分析，**只可写两条**（见 §6）
- 源定位：`m5_source_localization.py`（主）、`source_loc_standalone.py`、`step4_source_loc.py`（早期）

---

## 4. 手稿版本演进（避免重复已否决的方案）

### v4（原始）
- §2.8 六步预处理（含 Step 5 按 stage-pair 选特征）
- §2.9 肘部 + 轮廓，k=5
- §2.10 **按 YASA 五类平衡采样**
- 无全脑聚类小节

### v5（第一版修改，**已被否决**）
- 保留 k=5，新增 label-dependent 披露
- 新增 §2.20 全脑 k=4
- **否决原因**：正文里写了「an earlier version described balanced sampling … has been removed」，用户指出论文正文不应叙述自身草稿史

### v6（结构重写，用户认可）
- **删除整条单通道 k=5 线**，连同六步预处理
- §2.8 改为全脑特征构建（1,280 维、逐导相对功率、去全零、RobustScaler）
- §2.9 改为 elbow/Kneedle → k=4，附三条一致性证据
- §2.10 改为全脑 k=4 拟合 + 内部稳定性验证
- 正文无任何"上一版"叙述

### v7（当前，排版规范化）
- 移除全部 48 处等宽代码标记、78 处粗体、15 处强调斜体
- 参数写法改为方法学术语：
  - `depth = 0.8` → a depth weighting coefficient of 0.8
  - `loose = 0.2` → a loose orientation constraint of 0.2
  - `λ² = 0.25` → a regularisation parameter of 0.25
  - `n_init = 20` → 20 independent initialisations
- 删除无方法学意义的数值（随机种子 42、preload、与正文重复的 stride）
- 函数调用改自然语言（set_montage → "attached using the GSN-HydroCel-256 montage"）
- 保留期刊名斜体（23 处）与统计符号斜体（m/r/z）
- **数值零改动**（653 个数字 token 完全一致）

### ⚠️ 最大遗留问题
`manuscript_results_revised_v2.md` 仍在 §3.5 报告 **k=5 单通道**结果（agreement 0.521、κ=0.353、表 4），而 v7 的方法已无这条线 → **方法-结果不匹配**。这是当前最优先待办。

---

## 5. 关键科学决策（附理由，勿推翻）

1. **全流程禁用平衡采样**
   理由：重采样改变 P(x)，聚类解成为标签的函数；抹掉 N2 约占一半的真实结构；抬高 ARI。

2. **效度证据只用内部稳定性**（bootstrap / 跨夜分半 / Ward 一致性）
   不用与 YASA 的一致度作效度——YASA 本身未人工核验。

3. **与 YASA 的一致性仅作描述性对照**
   并且必须在方法里声明：只约束两个自动方法的内部一致性，不约束联合效度。

4. **单被试 → 所有结论收缩为参考性**
   禁止"需要几晚"这类可推广结论。

5. **非周期/周期线只作补充**
   仅可写：① 两法周期时长相关 r = +0.28*；② 周期时长有跨夜波动（CV 0.21/0.27）。
   **禁止**：跨法偏移、漂移反转、C3 实例、90 min 周期验证、空间引申。

---

## 6. 已完成的图（可直接复用）

### 6.1 地形图 5×5（两套标签）
```
analysis_kmeans_topography/fig1_topography_yasa.png
analysis_kmeans_topography/fig1_topography_kmeans.png
```
- 逐导相对功率，每频带独立色标（99 分位）
- `RdBu_r`，`sphere=0.15`（**关键**：MNE 默认 0.095 会让 59/256 个电极落在头圈外）
- 每列底部独立 colorbar

### 6.2 跨夜相似矩阵（10 张）
```
analysis_kmeans_topography/fig2_sim_{yasa,kmeans}.png          # 主版 0–1
analysis_kmeans_topography/fig2_sim_{yasa,kmeans}_zoom.png     # 增强 0.5–1
analysis_kmeans_topography/fig2_methods_{yasa,kmeans}.png      # 4 方法对比
analysis_kmeans_topography/sim_*.csv                            # 原始矩阵
```
- 主方法：分频带 Pearson，5 个 r 取均值
- 并行方法：Spearman / Cosine / flat-1280
- 每夜每类 <10 epochs 留白

**核心结果（中位 r）**

| 分类 | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| YASA | 0.796 | 0.822 | **0.892** | 0.817 | 0.863 |
| K-means | 0.867 | 0.835 | **0.890** | 0.823 | 0.812 |

- 全局最小 r = 0.178（无负值）
- split-half 信度 0.93–0.99（测量可靠，跨夜差异非噪声）
- 方法一致性：Pearson vs Spearman 0.92–0.98；vs Cosine 0.66–0.96

### 6.3 三夜 hypnogram
```
hypnogram/fig_hypnogram_3nights.png
hypnogram/night_metrics.csv
hypnogram/selected_nights.csv
```
- 自动选夜：83 单段夜 → 56 合格（≥6 h、断档 <1%、五期各 >1%）→ 5 维指标最大分散
- 选中 **32（深睡型 N3 34.9%）、33（N2+REM 型）、37（碎片型 W 50.2%、32 次觉醒）**
- 纵轴 W → REM → N1 → N2 → N3，x 轴为记录起点后的小时数

---

## 7. 已知问题（按优先级）

| # | 问题 | 影响 | 建议 |
|---|---|---|---|
| 1 | results §3.5 报 k=5 结果，methods v7 已删该方法 | 方法-结果不匹配，审稿必抓 | 删 §3.5，或改为全脑 k=4 结果节 |
| 2 | §2.7 的 1,688 特征失去下游用途 | 读者会问"提了为什么不用" | 随 §3.5 一起删，或降为补充材料 |
| 3 | 源空间 delta 代码 0.5–4 Hz，Methods 写 0.5–4.5 Hz | 频带不可比 | 核对实际 npz 的 `band_names` 后统一 |
| 4 | 源空间滤波代码 `FILTER_LOW = 0.5`，Methods 写 0.1–40 Hz | 同上 | 同上 |
| 5 | `cluster_to_stage.npy` = [2 0 3 1 4]，K_3 打印 = {0:0,1:1,3:2,4:3,2:4} | 映射与模型可能不同源 | 用重算标签校验后再引用 |
| 6 | `models/kmeans_5clusters.joblib` 被 K_3 与 elbow_Kmeans 重复写入 | 无法确定磁盘上是哪次训练 | 若要用，必须重算并加 recipe |
| 7 | 17 个夜全零 epoch >1%（38/39/47/48/57/59/68/70/72/76/85/91/92/93/94/97/99） | 图与统计可能受污染 | 已在 hypnogram 分析中排除 |
| 8 | label-free 敏感性分析**从未运行** | v6 曾声明但未做（v7 已删该句） | 若要保留声明，必须先跑 |

---

## 8. 技术坑（已踩，直接复用结论）

### MNE
- `read_raw_egi` 按 (260 × 时长) 分 float64 缓冲 → 整夜必爆内存；必须按时间分块读（30 min/块 ≈ 0.9 GB）
- `raw.filter()` 只接受 float64；先滤波再 `astype(float32)`
- EEG 逆解**强制要求** average 投影器（`set_eeg_reference(projection=True)`），且前向解必须携带同一投影
- `plot_topomap` 默认 `sphere=0.095`，EGI 256 电极投影最大 r = 0.1462 → **59 个点跑到头圈外**；改 `sphere=(0,0,0,0.15)`
- MNE 1.12 不支持 `outlines='skirt'`
- `read_labels_from_annot` 本版无 `spacing` 参数，且返回全分辨率 163842 顶点
- fif 分片 >2 GB → `name.fif` + `name-1.fif`，`glob('*_eeg.fif')` 匹配不到后者

### Python / pandas
- `pd.Series[category].values` 是 **Categorical 属性**，写成 `.values()` 会报 `'Categorical' object is not callable`
- `features_pkl` 的 `psd.psd_features` 形状是 **(n_windows, n_bands)**，不是 (bands, windows)；按行取频带会静默出错
- `.joblib` 在 MNE 里是 LZ4 压缩，首字节 `\x04`；用 `pickle` 读会报 invalid load key，必须 `joblib.load`

### PowerShell 5.1
- `Tee-Object` 默认写 **UTF-16LE**，`read_file` 会判为二进制 → 用 `Out-File -Encoding utf8`
- `Out-File` **不会自动建父目录**，重定向到不存在的目录会直接失败
- 前台 timeout 上限 600 s；长任务用 `background=true` + `notify_on_complete=true`

### 统计口径
- 逐导相对功率的分母必须有下界：`ε = 1e-6 × 该夜该导五频段正和中位数`；否则单导脱落会产出天文数字（实测触发 603 次）
- 各期占比的分母应是**有效分期 epoch 数**，不是全部 epoch（否则 ART/UNS 会让五期之和 <100%）

---

## 9. 待办清单

1. **统一 results 与 methods**（最高优先）：删 §3.5 或改写为全脑 k=4
2. 补全脑 k=4 的结果节（4 模式占比 52.38/6.60/6.64/34.22%，幅度比、silhouette、87 夜覆盖，数据在 `clusters/k4_model/README.md`）
3. 核对源空间频带与滤波参数（§7 问题 3/4）
4. 若保留 k=5 声明，跑 label-free 敏感性分析（方差/PCA 选特征 + LONO 评估）
5. 决定 Step 6（单通道组内标准化）是否留在补充材料
6. 补充：跨夜 r 与时间（第几晚）的相关性，检验空间模式是否随三个月漂移

---

## 10. 与用户协作的规矩（务必遵守）

1. **中文回复**；论文文本用英文。
2. **不凭记忆答**。问"做了什么分析/结果如何"时，先读代码与产物再答；用户会追问实现细节。
3. **数字必须注明单位性质**：
   - 资源数字说明是内存还是磁盘
   - 计数说明是 epoch 数、特征维度、单元数还是夜数
4. **改稿新建文件**，保留原稿；不在正文叙述"上一版如何"。
5. **字体规范**：正文不用等宽代码字体、不用粗体强调；参数先翻译成方法学术语再决定是否保留数值。
6. **图的标准**：300 dpi、无裁切无重叠、先程序化自检再交付；出图前说明"正文 vs 补充"的取舍理由。
7. **不要频繁 poll 后台进程**，等用户问或等 notify。
8. 用户说"继续/不用询问"= 要自己决断把流程跑完，不要逐项请示。
9. 发现自己的前置判断有误时，**明确声明更正**，不要悄悄改。

---

## 11. 用户身份

- 徐艳敏，重症医学科，河南医药大学第一附属医院（据其自制 PPT 推断，待确认）
- 常做科室学术/文献汇报，对统计严谨性、图件质量要求高
- 会主动审阅方法学逻辑，不接受"只讲计划不落地"
