# 慢波–纺锤波耦合（PAC）· Phase–amplitude coupling

本目录收录计算慢波（delta）相位与纺锤波（sigma）幅度耦合强度的代码。

对应稿件 §3.9（Slow wave–spindle coupling）与 Table 5b 中的 `Coupling_PAC` 行。

---

## 一、文件

| 文件 | 作用 |
|---|---|
| `m3_coupling.py` | 逐夜计算 256 导的 Tort 调制指数（模块 M3） |

原文件位于 `E:\zhaochenhao\101night_analy\101night-master\m3_coupling.py`，本副本仅改动工作目录默认值并补充修改记录，计算逻辑未动。

---

## 二、方法

**度量**：Tort 调制指数（Tort et al., 2010）

```
MI = (log N − H) / log N
H  = −Σ P(j) · log P(j)
P(j) = 第 j 个相位 bin 的平均幅度 / 各 bin 平均幅度之和
```

MI = 0 表示幅度与相位无关（均匀分布），MI 越大表示相位–幅度依赖越强。

**参数**

| 项 | 取值 |
|---|---|
| 相位来源 | delta 0.5–4 Hz |
| 幅度来源 | sigma 12–16 Hz |
| 滤波 | 4 阶 Butterworth 带通，`filtfilt` 零相位双向 |
| 相位/幅度 | Hilbert 变换（`angle` / `abs`） |
| 相位 bin 数 | 18（Tort 标准） |
| epoch 长度 | 30 s |
| 每通道聚合 | 跨 epoch 取**中位数**（抗离群） |
| 通道分块 | 32 导/块，控制内存 |
| 数据加载 | `preload=False` 分块读（避免一次载入 256 导全夜约 6.5 GB） |

**为何取中位数**：逐 epoch 的 MI 在伪迹或低幅度 epoch 上不稳定，中位数比均值更能代表该通道的典型耦合强度，与稿件其他标记的聚合口径一致。

---

## 三、输入与输出

**输入**：`{HET_DIR}/preprocessed/{night}_eeg.fif`

预处理后的连续数据（100 Hz、256 导、Cz 硬件参考、2 GB/夜）。**该数据不在 `data/` 中**。

**输出**：`{HET_DIR}/coupling/{night}_pac.npz`

```
mi_delta_sigma   (256,)   float32，每通道的 Tort MI（跨 epoch 中位数）
ch_names         (256,)   通道名
```

---

## 四、运行

```bash
conda activate eeg_101night

# 默认工作目录 = paper/data/source_work
set HET_DIR=E:\zhaochenhao\101night_analy\101night-master\heterogeneity
python m3_coupling.py
```

工作目录需同时包含 `preprocessed/`（输入）与 `coupling/`（输出，脚本自动创建）。已存在的 `{night}_pac.npz` 会被跳过，可安全中断重跑。

---

## 五、稿件中的数值（87 夜 × 256 导）

| 量 | 值 |
|---|---|
| 平均 MI（典型电极） | 0.001335 ± 0.000121 |
| 中位数 | 0.001327 |
| 四分位距 | [0.001244, 0.001421] |
| 最大值 | 0.004026 |
| 全域范围 | 3.03 × 中位数 |
| 跨夜 CV | 0.089（全表最低，但**不可读作稳定性**） |
| 正对照 MI | 0.0025（14 Hz 振荡被 1 Hz 相位以 depth 0.9 调制，经同一处理链） |

**正对照的构造**：合成信号 `sin(2π·14t) · [1 + 0.9·sin(2π·1t)]`，按相同滤波、Hilbert、18-bin、30 s epoch 流程计算。观测值约为正对照的一半，说明真实耦合处于极窄的动态范围内。

---

## 六、解释上的两个限制（与 §3.9 一致）

**① 无负对照。** 未实现「相位与幅度统计独立」的合成信号，因此 0.0013 这个数值无法判定是真实耦合还是估计量的方法学地板。

**② 低 CV 不等于稳定。** 受压缩动态范围支配的指标必然方差小。全导 CV 与 MI 本身正相关（ρ = +0.613），即「最稳定」的通道恰是那些 MI 贴近地板的通道。稿件中该行在 Table 5b 标为 `no — floor effect`，不参与跨标记 CV 排序。

---

## 七、下游

PAC 的跨夜变异与其它 7 个标记一起汇总在
`../data/part2_heterogeneity_87nights.xlsx` 的 `Summary` / `CV_Scalp` / `Nightly_Scalp` 工作表（后者含 `Coupling_PAC` 逐夜逐导值）。

汇总代码为 `m6_heterogeneity_cv.py`（全标记脚本，覆盖 8 个标记，未单独复制到本目录）。

---

## 八、结果数据位置与复现

**数据已复制到 `../../data/pac/`**：

| 文件 | 内容 | 规模 |
|---|---|---|
| `*_pac.npz`（92 个） | 逐夜每导 MI（`mi_delta_sigma` 256 维 + `ch_names`） | 0.16 MB |
| `pac_mi_long.csv` | 长表：`night_file, channel, MI_delta_sigma` | 23,552 行（92 夜 × 256 导） |
| `pac_mi_per_night_channelstats.csv` | 逐夜跨导统计（median/mean/std/min/max） | 92 行 |

### 「典型电极」的口径（重要）

稿件 §3.9 的 `0.001335 ± 0.000121` **不是**全域 87×256 个值的均值 ± SD（那是 0.001339 ± 0.000147），而是：

1. 对每个电极，算它跨 87 夜（排除 Nathalie-3）的均值与 SD → 得到 256 组 (mean, SD)
2. 取这 256 个 mean 的**中位数** → 0.001335
3. 取这 256 个 SD 的**中位数** → 0.000121

即「一个典型电极自身的水平及其自身的跨夜波动」。

### 复现核验（2026-11-27）

用 `data/part2_heterogeneity_87nights.xlsx` 的 `Nightly_Scalp[Coupling_PAC]` 重算：

| 量 | 复算值 | 稿件 |
|---|---|---|
| 每导跨夜 CV 的中位数 | 0.0889 | 0.089 ✓ |
| 典型电极均值（256 导中位） | 0.001335 | 0.001335 ✓ |
| 典型电极跨夜 SD（256 导中位） | 0.000121 | 0.000121 ✓ |
| 全域中位数 | 0.001327 | 0.001327 ✓ |
| 最大值 | 0.004026 | 0.004026 ✓ |
| 全域范围比 | 3.03 × | 3.03 × ✓ |
| 全域 IQR | [0.001244, 0.001421] | 同 ✓ |

七项全部一致，说明 `data/pac/` 与稿件数字同源。
