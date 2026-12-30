# 协作状态 STATUS（唯一事实源）

> **使用规则**：每台设备的智能体开工前 `git pull` 并读本文件对齐进度；收工后更新「最近改动」并 `git push`。这里的结论口径是全局一致的，不要凭本地 memory 另起一套。

## 新会话 / 新设备快速上手（按顺序读）

1. 本文件：当前阶段 → 进行中的任务 → 下一步 → 待用户拍板的问题
2. [论文问题清单.md](论文问题清单.md)：全部未决问题与已修条目
3. `git log -5 --stat`：最近谁改了什么（laptop / desktop / compute-e）
4. 按「进行中的任务」的**下一步**直接做；不确定的看「待用户拍板」

## 当前阶段

文字：相对功率已并入 Methods/Results/Discussion，Discussion 待全篇复核；正文数字已按 2026-12-22 更新后的表同步（desktop）；
重算：侧颞–面颊肌电（EMG）路线定为「12–40 Hz 侧颞–面颊参考导 PC 回归 + 逐 epoch 分期阈值插值（Wake 0.2 / 其它 0.1，单 epoch >10% 通道超阈记坏段不插值）」；计算端已全量 88 夜重算 PSD/源定位（输出 `E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi`，旧 `heterogeneity_formal` 未动）；fig1 两张 5×5 地形图已用清洗后数据 + 混合模板（自适应头半径 + RdYlBu_r + contours=4）重绘。2026-12-22 起全脑 CV 与源定位按「排除 30 个肌电重导」更新：源定位新目录 `heterogeneity_reg_epi_excl_emg/source`（88 夜，226 导平均参考），`data/part2_heterogeneity_87nights.xlsx` 的 Power_*/Source_* 表与 H1b/H1c/H4/S1 已更新。

## 设备分工

| 设备 | 角色 | git 身份 (`user.name`) | 说明 |
|---|---|---|---|
| 本机 laptop | 文字修改 + 画图 | `laptop` | 读中间数据，不做重算；工作区 `D:\zhaochenhao\101night` |
| 设备 B | 文字修改 + 修图/改图（基于中间产物） | `desktop` | 偶尔使用；不依赖原始数据、不做重算（ICA/PSD/源定位留给计算端）；需读 `data/pkl`、`data/psd` 等中间产物时按需同步或由 laptop 代跑出图；工作区 `F:\paper\101night` |
| 计算端 E: | 重算（PSD/源定位/ICA） | `compute-e`（待该机设置） | 原始数据 `D:\101Night`（约 800 GB）；原机分析目录 `E:\zhaochenhao\101night_analy\101night-master`；Git 工作区 `E:\zhaochenhao\101night_git` |

## Git 协作规范

- 远程：`https://github.com/zliaric-real/101night`（私有仓库，分支 `master`）
- 工作区：`D:\zhaochenhao\101night`（**不要**把工作区放网盘同步目录）
- 新设备首次接入：`git clone https://github.com/zliaric-real/101night.git`，并设置本机身份：
  `git config --global user.name "该设备名"` 与 `git config --global user.email "该设备名@users.noreply.github.com"`
  （本机已设为 `laptop`；SSH key 或 GitHub 登录凭据按提示配置）
- 日常：开工 `git pull` → 读本文件 → 干活 → 更新本文件「最近改动」→ `git add -A && git commit && git push`
- 并行改动：优先「不同设备改不同文件/章节」；改同一文件前在下方「正在编辑」认领一行，用完删掉
- Word 手稿：`101night_manuscript.docx` 以 2026-12-30 用户在 Word 中修改后的版本为当前基准，三台设备不得用 md 重新生成覆盖；正文内容修改仍先在对应 `my_manuscript_*.md` 修改，再同步进 docx（保留其中的 Word 公式与排版）；补充材料见 `101night_supplementary.docx`（细则见 `.trae/rules/project_rules.md` 第 8 条）
- 被 `.gitignore` 排除的大数据目录（`data/pkl`、`data/psd`、`data/source_work`、`data/fsaverage`）不进 Git；
  在工作区可用目录联接指向同步目录（PowerShell）：
  `New-Item -ItemType Junction -Path D:\zhaochenhao\101night\data\psd -Target "D:\BaiduSyncdisk\当前任务\文章\paper\data\psd"`

## 正在编辑（认领表，开工填写 / 收工删除）

| 设备 | 文件 / 章节 | 开始时间 |
|---|---|---|
| — | — | — |

## 进行中的任务与下一步

1. [x] **侧颞–面颊肌电 ICA（已弃用）**：修复版 `code/m4_ica_artifact_removal.py` 三夜试跑后确认 ICLabel 在 0.1–40 Hz 数据上失效（重污染夜 N70 判不出 muscle，干净夜 N100 反而检出），改用回归 + 插值路线。
2. [x] **回归 + 逐 epoch 插值全量重算（计算端已完成）**：88 夜清洗后的 PSD 与 dSPM 源定位（stride=10）在 `heterogeneity_reg_epi/{psd,source}`；前后 CV 对比见 `heterogeneity_reg_epi/logs/cv_compare.csv`：电极级相对 CV 中位 beta 1.064→0.947、delta 0.094→0.080；源空间 beta 0.813→0.759；alpha/sigma 中位 CV 略升（经确认可接受）。
3. [x] **全脑CV与源定位按「排除30个肌电重导」更新（计算端已完成，2026-12-22）**：电极集合 = 清洗前 87 夜中位 rel_beta > 0.016 的 30 导（E62…E98、E162…E202）。电极级：清洗后 PSD 重算，CV 统计/作图按 226 导（H1b/H1c，全 256 导对照见 `data/heterogeneity_cv_compare_emgclean.csv`）；源定位：88 夜重跑清洗后用 226 导平均参考 + fwd 取子集重做 dSPM（`heterogeneity_reg_epi_excl_emg/source`）。已更新 `data/part2_heterogeneity_87nights.xlsx` 中 Power_*/Source_* 相关表与 H1b/H1c/H4/S1 图。
   - 结果：电极级相对 CV 中位（226 导）delta 0.078 / theta 0.196 / alpha 0.598 / sigma 0.690 / beta 0.979；源空间相对 CV 中位 delta 0.071 / theta 0.174 / alpha 0.401 / sigma 0.469 / beta 0.767；源稳定性 rel_profile r=0.993、abs_raw 0.948、abs_spatial 0.943、rel_spatial 0.856。
4. [x] **正文数字同步（desktop 已完成，2026-12-22）**：已按更新后的 `data/part2_heterogeneity_87nights.xlsx` 同步 Results §3.5/§3.8/§3.9 与 Table 5a、Table 7 数字及图引用（H1b/H1c 注明 226 导+30 重导灰点），Discussion 相关数字全部与 Results 一致；Methods §2.2 / Part II 引言 / §2.12 / §2.15 / §2.16 补侧颞–面颊肌电回归+逐 epoch 插值清洗与「全脑 CV 统计/作图、源定位平均参考排除 30 肌电重导（226 导）」口径
   - 注：§3.9 drift（delta ρ = −0.398 / beta ρ = +0.392）不在本次更新表内，未改动；§3.5 状态条件地形图 r 已于 2026-12-25 按清洗后 PSD + 226 导重算并同步 Results/Discussion
5. [ ] **Discussion 全篇复核（laptop）**
   - 下一步：对照「关键结论口径」通读 `my_manuscript_discussion.md`，确认无旧"绝对/相对相反"表述残留、引用数字与 Results 一致

## 待用户拍板（未决，来自 2026-12-15 Results 修订）

1. ~~§4.1 发现一 "CVs from 0.108 to 0.813" 已过时~~ → 已按新口径更新为 0.071–0.979（2026-12-22 desktop）；若希望另写请告知
2. Methods §2.11 定义的 "±5% 收敛点" 在 Results §3.11 删掉"±10% 需夜数"段后无对应结果 → 是否同步删掉该定义？
3. Results §3.11/§4.4 的 "twelve metrics" 与 fig11 现在的 19 个指标不一致 → 需确认 fig11 实际指标数后统一

## 关键结论口径（已定，勿重复改动）

- 相对功率 = 每导五频带归一（和 = 1）；术语统一用 `form`，不用 `convention`；"reorders" 不用 "reverses"
- CV 度量的是**稳定性（波动程度）**，不是估算精度；CV 相等 ≠ 估算水平相等
- 源定位与 PSD 的重算只在一台设备（计算端）做，其他设备只读产物
- 清洗后口径（2026-12-22 定）：电极集合 = 清洗前 87 夜中位 rel_beta > 0.016 的 30 个肌电重导（E62…E98、E162…E202）；全脑电极级 CV 统计/作图按剩余 226 导，源定位用 226 导平均参考（排除重导），CSV 对照见 `data/heterogeneity_cv_compare_emgclean.csv`
  - 电极水平相对 CV 中位（226 导）：delta 0.078 < theta 0.196 < alpha 0.598 < sigma 0.690 < beta 0.979
  - 源空间相对 CV 中位（排除重导）：delta 0.071 < theta 0.174 < alpha 0.401 < sigma 0.469 < beta 0.767
- 侧颞–面颊部 beta/sigma 热点 = 颞肌/咬肌 EMG 伪迹；清洗不采用 ICA、也不靠删电极；「排除重导」只用于源定位与全脑 CV 的统计/作图口径
- 肌电清洗口径（2026-12-21 定）：12–40 Hz 侧颞–面颊参考导（32 导）前 12 PC 逐 epoch 自适应回归 + 逐 epoch 分期阈值插值（Wake 0.2 / 其它 0.1；单 epoch 超阈导 >10% 记坏段不插值）；fig1 5×5 头皮地形图用清洗后数据 + 混合模板（自适应头半径、RdYlBu_r、contours=4）；直接删除侧颞–面颊电极做清洗效果有限（仍会残留于邻近头皮导）

## 关键文件地图

- 正文：`my_manuscript_introduction.md`、`my_manuscript_method.md`、`my_manuscript_results.md`、`my_manuscript_discussion.md`
- 任务清单：`论文问题清单.md`
- 单通道/地形图脚本：`code/single/`（fig1_topography_yasa.py、fig1_topography_kmeans.py、fig11_cv_cumulative_convergence.py、fig12_kmeans_cv_convergence.py 等）
- 异质性/源空间图脚本：`code/heterogeneity_formal/`（h1b_power_cv_topography.py、h1c_rel_power_cv_topography.py、h4_source_cv_publication.py 等）
- ICA / 源定位：`code/m4_ica_artifact_removal.py`、`code/m5_source_localization.py`
- 数据说明：`data/README.md`；小汇总表在 `data/`（大文件被 .gitignore 排除）

## 唯一事实源清单

- 任务/问题清单：[论文问题清单.md](论文问题清单.md)
- 本状态文件：[STATUS.md](STATUS.md)

## 最近改动（倒序，收工时追加一行）

- 2026-12-30 | laptop | 补充材料按建议重构：① 拆为 Supplementary Methods（S1–S6 精简为方法式表述）/ Supplementary Tables（新增 Table S2 电极集 32 参考导+30 重导、Table S3 全流程样本量与排除、Table S4 分期 beta/EMG 汇总；保留 Table S1）/ Supplementary Results and Figures；② 补充图统一重编号 S1–S8（原 H7/H8 → S7/S8，F7/F8 图内去掉 F7/F8 前缀重绘），主文 Results/Discussion md+docx 引用同步为 `Supplementary Fig. S7/S8`；③ 主文 `S1 (lateral/medial view)` 图注改 `H4 (...)` 消除与补充 Figure S1 冲突；④ 待 compute-e 确认数字清单记入 `my_manuscript_results_notes.md`（fractal 口径、04 vs Table 2、9.1 Acc/ARI、Fig1 19 vs twelve、epoch 76,744 vs 78,766）
- 2026-12-30 | laptop | 主文/补充材料再更新：H8 移出主文进入 `101night_supplementary.docx`（Results/Discussion md 与 docx 引用改为 `Supplementary Fig. H8` / `H8e`）；两份文档所有图片统一补充详细图注（内容、坐标、颜色/单位、关键标注与样本量）；补充材料新增 S5 段与 Figure H8（共 8 图）；主文 17 图/40 页，补充材料 8 图/7 页
- 2026-12-30 | laptop | 以用户修改版 `101night_manuscript.docx` 为基准增量更新：① 主文新增/合并主图 Fig 3（88 夜睡眠分期热图）、Fig 4（A 各期绝对时长 + B 三夜 hypnogram 合并）、Fig 5（特征波逐夜计数）、Fig 6（elbow，置于 Methods §2.10）、Figure 1 续图（11c k-means 聚类组成收敛）；② H7 移出主文并改引 `Supplementary Fig. H7`（Results/Discussion md 与 docx 同步）；③ 修复 F7（标题上移、两夜及各子图标注 Night 36/22）与 H7（图例重叠）并重绘；④ 新建 `101night_supplementary.docx`（Table S1、摘要方法说明 S1–S6、补充结果与图 S1–S6 + H7：04/05/9.1/9.2/F7/F8/H7）；⑤ `.trae/rules/project_rules.md` 增第 8 条（Word 以用户修改版为准、后续先改 md 再同步 docx，三机通用）
- 2026-12-28 | laptop | 新建 `101night_manuscript.docx`：合并 Introduction/Methods/Results/Discussion/References 为单一 Word 手稿（A4、页码、标题层级、10 张结果表转 Word 表格），并在 Results 对应位置插入 14 张结果图（Fig. 12A/B、H1b/H1c、状态条件化 5×5 地形图与 Figure 2 相似矩阵、H7/H8、H4/S1、Figure 1 收敛图），逐图附简要图注
- 2026-12-28 | laptop | Results §3.1：精简 Recording artefacts 段；消除 Nathalie-3 “excluded from all epoch-level and whole-brain” 与单通道纳入的表述冲突（改为 whole-brain excluded，并注明单通道保留；明确 epoch-level whole-brain analyses 为全记录、wake-inclusive、87 夜 84,401 epoch）；Discussion 删除末尾“References [31]–[47]…”说明句
- 2026-12-28 | laptop | Methods 修订：预处理第 6 条改写参考方案（average reference 属重参考，改为缓存保留 vertex 参考、仅在地形图/源定位使用点应用平均参考）；删除 Part II 导语“three respects”整段与 §2.17 “Because raw recordings…proxy”句；Results 删除开篇“sleep period only…”句（睡眠期含觉醒）；Discussion §4.3 重写实践意义段（删除“more promising/for this participant/N=1 局限”，改为 shape 与 amplitude 回答不同问题、可重复性≠实用性）
- 2026-12-28 | compute-e | 残余肌电对高频成分敏感性分析（对应 Discussion §4.7 肌电段，**直接 EMG 频带口径**）：① 直接指标从原始 250 Hz `.mff` 解析（`raw_emg_band_extract.py`）：32 个侧颞–面颊导每 30 s epoch 的 30–45 Hz Welch 功率；分期中位 Wake 2.02 / N1 1.00 / N2 0.68 / N3 0.67 / REM 0.73 µV²（Wake vs N3/REM p=1.2×10⁻¹⁵）。② 状态内相对 beta CV（Wake .417 / N1 .539 / N2 .482 / N3 .462 / REM .397；全夜 .980；绝对 beta CV .348–.407，N3 最大 .407 / 单导 3.45）；beta 空间相似性 Wake .663 → N3 .521（共同 83 夜，五状态均值 .599）。③ 逐夜直接 EMG 功率与 nightly 相对 beta ρ=+.314（p=3.0×10⁻³）、绝对 beta ρ=+.520（p=2.4×10⁻⁷），与空间 CV ρ=+.100（p=.36）、图偏差 ρ=+.202（p=.060）；逐电极中位 r=+.290（全部为正）；分期内 Wake +.177 / N1 +.276 / N2 +.170 / N3 +.268 / REM −.061。早期 flags/被排除导代理版已废弃删除，Methods §2.17、Results §3.5、Discussion §4.7、data README、code README 与 H7/H8 已同步更新。
- 2026-12-28 | laptop | Discussion 修订：§4.2 删除“graded partition along the relative dominance of slow activity”无直接结果支撑的表述，改为仅保留 Table 4 支持的部分一致性；§4.6 六条压为四条（PAC 缩为 3 句；坏导+整导脱落合并；源定位/统计各 1–2 句；原(6)绝对/相对压缩两句移入 §4.3），与 §4.8 去重，约减半；新建 `my_manuscript_discussion_notes.md` 存档移出内容与文献待人工核对清单（[32][11][12][36][37][40][41][44][46][47]）
- 2026-12-27 | compute-e | 新增 NREM 分期分层 PAC（MI）：按 Part II 口径（肌电清洗后 226 导、87 夜）重算逐 epoch MI + 8 次随机时间滞后替代；新脚本 `code/PAC/m3b_pac_stages.py`、`m3c_pac_stage_summary.py`；N3 最高（0.001532 ± 0.000163）、REM 最低（0.001193 ± 0.000165），替代重现大部分阶段差异，仅 N3 超额小但一致（1.71 × 10⁻⁵，约 1.1% MI，p = 2.8 × 10⁻⁷）；正对照更正为 0.078（旧 0.0025 有误）；更新 Methods §2.13、Results §3.6 + Table 5b/5c、Discussion §4.6(1)/§4.7、data/pac、xlsx（新增 PAC_Stage）、code/PAC 与 data README
- 2026-12-26 | compute-e | Discussion 修订：§4.1 首段明确主目标为跨夜异质性与空间分辨标记稳定性、单导联聚类降为次要；§4.2 精简（保留 0.569/κ=0.432、分期 recall 与两条限制）；§4.6(1) 重写 PAC/MI 段（承认未做 NREM 分层是设计缺陷，明确所需 NREM 分层+正负对照，不再以“全夜稀释”辩解）；§4.7 扩写文献联系（现有文献 + 新增 17 篇 [31]–[47]：个体指纹、最少夜数、慢波/纺锤地形、偏侧化、EMG、季节漂移、PAC）；同步 `my_manuscript_references.md`（31–47）
- 2026-12-25 | compute-e | 全研究 Part II 频带统一为 delta 0.5–4 / theta 4–8 / alpha 8–12 / sigma 12–16 / beta 16–30，相对功率分母均为五带之和（0.5–30）。重算 88 夜电极 PSD（`heterogeneity_reg_epi_4hz/psd`，复用原插值 flags）、源空间相对功率（源绝对功率不变）、全部 CV/xlsx/compare、H1b/H1c/H4/S1/fig1 5×5 与 state-conditioned r；同步 Methods/Results/Discussion/notes/S1/data README
- 2026-12-25 | compute-e | Methods §2.12 删除“Four of the ten target markers derive directly from this tensor”整段（记入 method notes）；Results 核查并更正绝对 beta CV 空间格局（226 导：max 2.212 在 E110 后部单导、其余 0.221–1.105，非左颞热点；相对 beta 0.489–1.698）；Results 清除防御性/局限性写作，移入新建 `my_manuscript_results_notes.md`
- 2026-12-25 | compute-e | Methods §2.12 通道数一致性核对：PSD 句与 tensor 形状由 256 改为 226 导（与排除 30 肌电重导后的分析口径一致）；明确平均参考在缓存 256 导数据上完成、30 重导不参与所有已报告 scalp 统计/地形图；其余 256 导表述（采集、预处理、坏导上限、SSSM）保留
- 2026-12-25 | compute-e | state-conditioned 跨夜 Spearman r 按清洗后 PSD + 226 导重算并同步：YASA delta/theta/alpha/sigma/beta = 0.893/0.871/0.811/0.769/0.599，k-means = 0.901/0.891/0.815/0.785/0.617；区间 0.60–0.90，最大分区间差 0.020；Methods §2.12 改为 226 导，Results §3.5 与 Discussion §4.1/4.4/4.9 数字更新
- 2026-12-25 | compute-e | fig1 5×5 地形图（fig1_topography_yasa/kmeans）改用 226 导插值 + 30 肌电重导灰点（与 H1b/H1c 一致）；Methods §2.12 删除“仍计算 256 导”的存储说明句并注明 5×5 图按 226 导显示；notes 记录
- 2026-12-23 | compute-e | 正文口径修订：ear-region → lateral temporal–facial（Method/Results/Discussion/notes）；CV 定义提前为新 §2.4 并顺延章节（§2.4–2.17；原 §2.11 引用改为 §2.12）；空间模式复现明确仅源空间 ROI 矩阵并简化为 2 个变体（rel_profile、abs_raw），Results §3.8/Table 7/Discussion 同步
- 2026-12-23 | compute-e | `my_manuscript_method.md` §2.7 特征表移出正文：Table 1 → Supplementary Table S1（新建 `my_manuscript_supplementary.md`），正文改为概述段落并引用 Supplementary Table S1（同时消除与 Results Table 1 的编号冲突）
- 2026-12-23 | compute-e | `my_manuscript_method.md` 清理防御性/解释性表述（仅保留客观流程、参数与判定规则）；移出内容集中到新建 `my_manuscript_method_notes.md`（按 §2.x 对应，含 §2.3 单侧方差判据/方差门控等设计理由）
- 2026-12-22 | desktop | 按更新后的 `part2_heterogeneity_87nights.xlsx` 同步正文：Results §3.5/§3.8/§3.9 与 Table 5a/7 数字改用清洗后+226 导口径（电极级相对 beta 1.064→0.979、源相对 beta 0.813→0.767、delta 相对 0.094→0.078、源稳定性 rel_profile 0.991→0.993、abs_spatial 0.947→0.943、abs_raw 0.946→0.948、rel_spatial 0.865→0.856）；Discussion §4.1/4.3/4.6/4.7/4.8/4.9 数字同步；Methods §2.2/Part II/§2.11/§2.14/§2.15 补侧颞–面颊肌电回归+逐 epoch 插值清洗及排除 30 肌电重导（226 导）口径
- 2026-12-22 | compute-e | H1b/H1c 电极分布模板改为与 fig1 混合模板一致（传 info 用 MNE 3D→2D 球面投影，替代原 pos=loc[:2]；226 导作图 + 30 肌电重导灰点标记），重绘两图
- 2026-12-22 | compute-e | 全脑CV/源定位按「清洗后数据 + 排除30个肌电重导（E62…E98、E162…E202）」更新：88 夜源定位重算（226导平均参考，`heterogeneity_reg_epi_excl_emg/source`）；`part2_heterogeneity_87nights.xlsx` 的 Power_*/Source_* 表（CV_Scalp/CV_Source/Nightly_*/Summary/稳定性）更新；H1b/H1c（226导插值+重导灰点）与 H4/S1 重绘；新增对照 `data/heterogeneity_cv_compare_emgclean.csv`；电极相对CV中位 beta 0.979(226导)/0.947(清洗后256导)/1.064(旧)、源空间 beta 0.767(排除重导)/0.759(清洗后256导)/0.813(旧)
- 2026-12-21 | compute-e | 侧颞–面颊肌电改走 12–40 Hz 回归 + 逐 epoch 插值；全量 88 夜重算 PSD/源定位（heterogeneity_reg_epi）；电极级 beta 相对 CV 1.064→0.947、源空间 0.813→0.759；重绘 fig1_topography_kmeans/yasa（清洗数据 + 混合模板）；含 m4 ICA 修复版（未采用，仅存档）
- 2026-12-19 | desktop | 协作规则与本文件设备分工表补充 desktop 工作区路径 `F:\paper\101night`
- 2026-12-18 | laptop | 参考文献统一：新建 `my_manuscript_references.md`（30 条按首次出现编号 + 4 条原未引用条目附后）；四份正文的 author-year 括号引用全部改为 [n]；Methods 末尾旧 References 段删除；补充 Feinberg & Floyd (1979) 条目，合并重复的 Regard & Dumas (2023)，Rosenblum 统一为 2025
- 2026-12-18 | laptop | 将本文件升级为完整交接单（快速上手/下一步/待拍板/文件地图）；更正计算端原始数据为 `D:\101Night` 约 800 GB
- 2026-12-18 | 设备 A | 回退侧颞–面颊电极剔除方案，改 ICA 方向；新增 `code/m4_ica_artifact_removal.py`；建 `.gitignore` 与本文件
- 2026-12-18 | laptop | 建 Git 工作区 `D:\zhaochenhao\101night`（232 文件/151.9 MB），覆盖推送至 GitHub `master`（commit `3f79a65`）；配置本机身份 `laptop` 与代理 `127.0.0.1:7897`
- 2026-12-18 | compute-e | 单夜 ICA 试跑后暂停（详见 `ICA_diagnostic_report.md`）：m4 在 mne-icalabel 0.10 下静默失效（返回键/标签名不匹配 → 永远 0 剔除）；n_components=0.95 仅 11 成分（0.99→48）；Nathalie-100 各设置 P(muscle)≥0.5 均为 0（最大 0.401）；未跑全量/PSD/源定位，待定参数
