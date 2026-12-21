# 协作状态 STATUS（唯一事实源）

> **使用规则**：每台设备的智能体开工前 `git pull` 并读本文件对齐进度；收工后更新「最近改动」并 `git push`。这里的结论口径是全局一致的，不要凭本地 memory 另起一套。

## 新会话 / 新设备快速上手（按顺序读）

1. 本文件：当前阶段 → 进行中的任务 → 下一步 → 待用户拍板的问题
2. [论文问题清单.md](论文问题清单.md)：全部未决问题与已修条目
3. `git log -5 --stat`：最近谁改了什么（laptop / desktop / compute-e）
4. 按「进行中的任务」的**下一步**直接做；不确定的看「待用户拍板」

## 当前阶段

文字：相对功率已并入 Methods/Results/Discussion，Discussion 待全篇复核；
重算：耳部肌电（EMG）路线定为「12–40 Hz 耳区参考导 PC 回归 + 逐 epoch 分期阈值插值（Wake 0.2 / 其它 0.1，单 epoch >10% 通道超阈记坏段不插值）」；计算端已全量 88 夜重算 PSD/源定位（输出 `E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi`，旧 `heterogeneity_formal` 未动）；fig1 两张 5×5 地形图已用清洗后数据 + 混合模板（自适应头半径 + RdYlBu_r + contours=4）重绘。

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
- 被 `.gitignore` 排除的大数据目录（`data/pkl`、`data/psd`、`data/source_work`、`data/fsaverage`）不进 Git；
  在工作区可用目录联接指向同步目录（PowerShell）：
  `New-Item -ItemType Junction -Path D:\zhaochenhao\101night\data\psd -Target "D:\BaiduSyncdisk\当前任务\文章\paper\data\psd"`

## 正在编辑（认领表，开工填写 / 收工删除）

| 设备 | 文件 / 章节 | 开始时间 |
|---|---|---|
| — | — | — |

## 进行中的任务与下一步

1. [x] **耳部肌电 ICA（已弃用）**：修复版 `code/m4_ica_artifact_removal.py` 三夜试跑后确认 ICLabel 在 0.1–40 Hz 数据上失效（重污染夜 N70 判不出 muscle，干净夜 N100 反而检出），改用回归 + 插值路线。
2. [x] **回归 + 逐 epoch 插值全量重算（计算端已完成）**：88 夜清洗后的 PSD 与 dSPM 源定位（stride=10）在 `heterogeneity_reg_epi/{psd,source}`；前后 CV 对比见 `heterogeneity_reg_epi/logs/cv_compare.csv`：电极级相对 CV 中位 beta 1.064→0.947、delta 0.094→0.080；源空间 beta 0.813→0.759；alpha/sigma 中位 CV 略升（经确认可接受）。
3. [ ] **Discussion 全篇复核（laptop）**
   - 下一步：对照「关键结论口径」通读 `my_manuscript_discussion.md`，确认无旧"绝对/相对相反"表述残留、引用数字与 Results 一致

## 待用户拍板（未决，来自 2026-12-15 Results 修订）

1. §4.1 发现一 "CVs from 0.108 to 0.813" 已过时（电极级相对 beta 1.064 成为最高可解释 CV）→ 区间上界应改还是另写？
2. Methods §2.11 定义的 "±5% 收敛点" 在 Results §3.11 删掉"±10% 需夜数"段后无对应结果 → 是否同步删掉该定义？
3. Results §3.11/§4.4 的 "twelve metrics" 与 fig11 现在的 19 个指标不一致 → 需确认 fig11 实际指标数后统一

## 关键结论口径（已定，勿重复改动）

- 相对功率 = 每导五频带归一（和 = 1）；术语统一用 `form`，不用 `convention`；"reorders" 不用 "reverses"
- CV 度量的是**稳定性（波动程度）**，不是估算精度；CV 相等 ≠ 估算水平相等
- 源定位与 PSD 的重算只在一台设备（计算端）做，其他设备只读产物
- 电极水平相对功率 CV 排序（ICA 前）：delta 0.094 < theta 0.185 < alpha 0.547 ≈ sigma 0.607 < beta 1.064；
  源空间相对：delta 0.091 最稳、beta 0.813 最高
- 耳部 beta/sigma 热点 = 颞肌/咬肌 EMG 伪迹；已否决"剔耳部电极"方案，改走 ICA
- 肌电清洗口径（2026-12-21 定）：12–40 Hz 耳区参考导（32 导）前 12 PC 逐 epoch 自适应回归 + 逐 epoch 分期阈值插值（Wake 0.2 / 其它 0.1；单 epoch 超阈导 >10% 记坏段不插值）；fig1 5×5 头皮地形图用清洗后数据 + 混合模板（自适应头半径、RdYlBu_r、contours=4）；直接删除耳部电极效果有限（仍会残留于邻近头皮导）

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

- 2026-12-21 | compute-e | 耳部肌电改走 12–40 Hz 回归 + 逐 epoch 插值；全量 88 夜重算 PSD/源定位（heterogeneity_reg_epi）；电极级 beta 相对 CV 1.064→0.947、源空间 0.813→0.759；重绘 fig1_topography_kmeans/yasa（清洗数据 + 混合模板）；含 m4 ICA 修复版（未采用，仅存档）
- 2026-12-19 | desktop | 协作规则与本文件设备分工表补充 desktop 工作区路径 `F:\paper\101night`
- 2026-12-18 | laptop | 参考文献统一：新建 `my_manuscript_references.md`（30 条按首次出现编号 + 4 条原未引用条目附后）；四份正文的 author-year 括号引用全部改为 [n]；Methods 末尾旧 References 段删除；补充 Feinberg & Floyd (1979) 条目，合并重复的 Regard & Dumas (2023)，Rosenblum 统一为 2025
- 2026-12-18 | laptop | 将本文件升级为完整交接单（快速上手/下一步/待拍板/文件地图）；更正计算端原始数据为 `D:\101Night` 约 800 GB
- 2026-12-18 | 设备 A | 回退耳部电极剔除方案，改 ICA 方向；新增 `code/m4_ica_artifact_removal.py`；建 `.gitignore` 与本文件
- 2026-12-18 | laptop | 建 Git 工作区 `D:\zhaochenhao\101night`（232 文件/151.9 MB），覆盖推送至 GitHub `master`（commit `3f79a65`）；配置本机身份 `laptop` 与代理 `127.0.0.1:7897`
- 2026-12-18 | compute-e | 单夜 ICA 试跑后暂停（详见 `ICA_diagnostic_report.md`）：m4 在 mne-icalabel 0.10 下静默失效（返回键/标签名不匹配 → 永远 0 剔除）；n_components=0.95 仅 11 成分（0.99→48）；Nathalie-100 各设置 P(muscle)≥0.5 均为 0（最大 0.401）；未跑全量/PSD/源定位，待定参数
