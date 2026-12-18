# Results 修订执行报告（待确认）

> 生成：2026-11-26
> 基准文件：`my_manuscript_method.md`（已校订 Methods）、`论文问题清单.md`（Q02–Q30）
> 待改文件：`manuscript_results_revised_v2.md`（301 行）
> 状态：**仅完成核对与规划，未改动任何稿件内容**

---

## 0. 基准确认（这一条与之前的记录冲突，必须先定）

`my_manuscript_method.md` 的实际内容是：

| 小节 | 内容 | 含义 |
|---|---|---|
| §2.8 | 六步预处理（Step 6 = Within-domain standardisation，即我上次给的改写版） | 单通道特征管线**保留** |
| §2.9 | elbow → k = 5，与 AASM 五期一致 | **k=5 保留** |
| §2.10 | k=5 全量拟合 + silhouette / ARI / NMI | **k=5 保留** |

而问题清单 D1 写明：「k=5 单通道多域聚类为定稿方案，不删除」。

**但这与我此前在 `E:\zhaochenhao\101night_analy` 做的 v7 方向相反**——v7 删掉了整条 k=5 线，改成了全脑 k=4。

→ **本次一律以 `my_manuscript_method.md` 为准，v7 作废**（建议改名加 `_obsolete`，避免后续误用）。请确认。

---

## 1. 三项已核实（不需要你再回答）

### C3｜Table 5–8 用哪套数据？——**已答：heterogeneity（92 夜）**

我用 `Nightly_Scalp` 表逐通道复算了 median CV：

| Band | Table 5 的值 | original（92 夜） | formal（87 夜） |
|---|---|---|---|
| delta | 0.444 | **0.444** ✓ | 0.399 |
| theta | 0.215 | **0.215** ✓ | 0.207 |
| alpha | 0.313 | **0.313** ✓ | **0.205** |
| sigma | 0.212 | **0.212** ✓ | 0.187 |
| beta | 0.492 | **0.492** ✓ | 0.413 |

结论：**稿件数字 100% 来自 original（92 records / 88 nights）**，与 Methods 口径一致。
α 在两套之间差 35%（0.313 → 0.205），若改用 formal，§3.7 的排序叙述会变，因此**不能混用**。

→ 处理：删除 §3.1 与 §3.13 末关于「87-night parallel summary」的全部叙述（即 Q02 的第 1、2 条）。

### C2｜源空间是否"每 10 个 epoch 取 1"？——**已答：主流是，但有 3 个例外**

88 个 `*_src.npz` 的 `n_epoch_used`：

- 中位数 **102**（≈51 min，与"≈53 min"相符）
- 80 个落在 60–200 区间 → stride = 10
- **Nathalie-27 / -34 / -95 三个文件 > 400（分别为 stride = 1）**

→ 处理：Methods 补一句 strat=10 的描述（Q03c），并在 §3.11 注明这 3 夜用了全部 epoch，抽样密度与其他夜不同。

### Q06｜功率单位——**确认错误**

Methods §2.13 明写 trapezoidal integration，PSD（µV²/Hz）在 Hz 上积分后单位是 **µV²**。
Table 5 的 5 行与 §3.7 正文两处 `µV²/Hz` 全部要改。

---

## 2. 24 个问题的可执行性分类

### A 类：纯文字，我可立即执行（10 项）

| Q | 内容 | 触及位置 |
|---|---|---|
| Q02 | 删编辑注记（§3.1 末 open decision、§3.13 末 Note (v4)） | §3.1、§3.13 |
| Q06 | µV²/Hz → µV² | §3.7 正文 2 处 + Table 5 五行 |
| Q13 | 删伪重复 p 值（10⁻¹⁹ / 10⁻¹³² 等），改描述性 | §3.7、§3.8、§3.9 |
| Q14 | Table 5 拆 5a/5b；PAC 与 YASA 标为不可解释 | Table 5、§3.8、§3.9、§3.12 |
| Q16 | 4,186 对非独立，明确说明 | §3.11、Table 8 注 |
| Q23 | spindle 率改称 window-level rate | §3.4 |
| Q24 | AP 梯度取极端四分位、跨过纺锤峰 | §3.10 |
| Q25 | 表格缺最小值、偏态量统计、表注 | Table 5、Table 1、Table 8 |
| Q28 | Section 3.2 → 3.6/3.13 | §3.12 |
| Q29 | "directly comparable" 过度声称 | §3.7 |

### B 类：需补算，不能只改文字（8 项）

| Q | 需要算什么 | 数据是否齐 |
|---|---|---|
| Q05 | 核实 psd 管线的频带边界与滤波下限；若实为 0.5–4/0.5–40，需改 Methods 而非 Results | 可查（`model_recipe.json`、npz 的 band_names） |
| Q08 | ① E248 眼动负荷 vs 额部 delta CV；② 限 N2+N3 重算 CV | 逐 epoch 张量已有 |
| Q09 | 每夜分半信度 → 噪声校正 CV | 逐 epoch 张量已有 |
| Q10 | 逐频带 r + 双中心化 r + 相位随机化零模型 | 需 `roi_per_epoch_rel`（已存）|
| Q11 | 去掉 delta 后的 4 带整体 r | 同上 |
| Q12 | 逐带 spatial stability（5×2 个数） | 同上 |
| Q15 | 空间 marker 的 r(k) 收敛曲线 + 图 | 需逐 epoch 或夜级均值 |
| Q18 | 传感器层 rel_profile 的跨夜 r | `psd/*.npz` 已有 |

### C 类：需你决策（3 项）

| 项 | 问题 | 我的建议 |
|---|---|---|
| **C1 / Q30** | 全脑 k=4 是否进本文 | **另文报告**。本文结构已围绕 k=5 + 8 个空间 marker；全脑 k=4 是 1,280 维完全不同的特征空间，并列会稀释主线。在 Limitations 加一句 "whole-brain spatial clustering is reported separately" 即可 |
| **Q17** | Discussion 缺 k=5 小节 | 必补（D1 已定保留 k=5）。建议新增 4.2，用 Table 4 的 N3 recall 0.911 vs N1 recall 0.154 支撑"捕获强度、不捕获细结构" |
| **Q22** | N3 25.9% 偏高 | 补 SSSM 慢波密度交叉验证（现有产物即可），§4.6 加一句自动分期偏倚不影响 Part II 不分期结论 |

---

## 3. 三个必须先解决的文字硬伤（不改会被直接扣分）

1. **§3.13 的 CV(k) 公式**：现为 `CV(k) = |σ(k)μ(k)|`，除号丢失，读作「σ 乘 μ」。
2. **§3.11 引用 Section 2.17**：源分析是 2.16，2.17 是异质性量化。
3. **§3.7 单句内含两个分母约定**："fraction of the total 0.1–40 Hz power" vs §3.11 的 "0.5–40 Hz filter band"。

---

## 4. 建议执行顺序

| 批次 | 内容 | 前置条件 | 预计 |
|---|---|---|---|
| **第 1 批** | Q02 + Q06 + Q13 + Q14 + Q16 + Q23 + Q24 + Q25 + Q28 + Q29 | 无，纯文字 | 可立即做 |
| **第 2 批** | Q03（§3.13 重写、口径统一）+ Q05 核实 | 需你确认 Q05 若需重算是否接受 | 1 轮确认 |
| **第 3 批** | Q08 层 1+2、Q09 分半信度、Q15 收敛曲线 | 需你同意补算 | 需跑代码 |
| **第 4 批** | Q10 + Q11 + Q12 + Q18（源空间加固，共用一次重算） | 同上 | 需跑代码 |
| **第 5 批** | Q17（Discussion）+ Q22 + Q20 + Q21 + Q26 | C1 定案后 | 文字 |

**第 1 批是安全的**：全部是删注记、改单位、删 p 值、拆表、补限定，不改变任何数值结论。

---

## 5. 执行第 1 批时会连带产生的改动（提前说明，避免你以为我擅自动了结论）

| 改动 | 连带影响 |
|---|---|
| Q06 单位 µV²/Hz → µV² | §3.7 两句 + Table 5 表头，数值不变 |
| Q13 删 p 值 | §3.7/3.8/3.9 的 "correlated positively" 需改为描述性措辞（仍保留 ρ 值） |
| Q14 拆表 | Table 5 行序改变 → **§3.12 的"ranking"叙述必须同步改**，否则表与正文对不上 |
| Q02 删 open decision | Nathalie-3 的处置要写成定论（"retained; its three interpolated channels changed no aggregate stability measure by more than 0.013"）—— 这个 0.013 需要你确认是否为实测值 |

---

## 6. 需要你回复三件事

1. **确认 v7（删 k=5）作废**，本次以 `my_manuscript_method.md` 为准？
2. **C1 是否同意"全脑 k=4 另文报告"**？
3. **第 1 批纯文字（10 项）是否现在执行**？执行后我会输出 `manuscript_results_revised_v3.md`，并附逐条 diff 说明。
