# 慢波–纺锤波耦合（PAC）· Phase–amplitude coupling

本目录收录计算慢波（delta）相位与纺锤波（sigma）幅度耦合强度的代码。

对应稿件 §2.13（Methods）、§3.6 与 Table 5b/5c（Results）、§4.6(1) 与 §4.7（Discussion）。

---

## 一、文件

| 文件 | 作用 |
|---|---|
| `m3_coupling.py` | **旧版**（2026-11）：逐夜 256 导、未清洗数据的 Tort 调制指数（模块 M3）；仅作历史存档，其数值已被新版取代 |
| `m3b_pac_stages.py` | **新版**（2026-12-27）：在与 Part II 其他标记相同的口径上（肌电清洗后数据、226 个保留导、87 夜）计算逐 epoch MI，并保存 8 次随机时间滞后替代值；供分阶段汇总 |
| `m3c_pac_stage_summary.py` | 汇总 `{night}_pac_ep.npz`：按 YASA 分期（Wake/N1/N2/N3/REM/NREM）与全夜统计 MI、替代 MI、配对超额、CV、Wilcoxon 检验 |

`m3_coupling.py` 原文件位于 `E:\zhaochenhao\101night_analy\101night-master\m3_coupling.py`，仓库副本仅改动工作目录默认值。

---

## 二、方法（新版 m3b_pac_stages.py）

**与 Part II 一致的前处理**（逐 epoch，与 `psd_4hz_worker.py` 相同）：

- 输入：`heterogeneity_formal/preprocessed/{night}_eeg.fif`（88 夜合并文件，含 Nathalie-27/34/95）
- 12–40 Hz 侧颞–面颊参考导（32 导）前 12 PC 逐 epoch 自适应回归（留一法）→ 按既有 `epoch_flags` 插值超阈导 → 256 导平均参考
- 仅保留 226 个非肌电重导（排除 30 导：E62…E98、E162…E202）
- 分析夜数 87（排除 Nathalie-3）

**PAC 参数**：

| 项 | 取值 |
|---|---|
| 相位来源 | delta 0.5–4 Hz |
| 幅度来源 | sigma 12–16 Hz |
| 滤波 | 4 阶 Butterworth 带通，零相位（`sosfiltfilt`） |
| 相位/幅度 | 解析信号（`scipy.fft` 单精度 FFT） |
| 相位 bin 数 | 18（Tort 标准） |
| epoch 长度 | 30 s |
| 滤波/Hilbert 分块 | 每 50 epoch（25 min）为一块，左右各留 10 epoch（5 min）清洗后上下文；夜晚边缘用镜像填充；每块只保留中间 50 epoch 的结果 |
| 每通道聚合 | 该阶段（或全夜）epoch 的**中位数** |
| 分阶段 | YASA 标签（`data/epoch_labels_kmeans_k5.csv`）；NREM = N1–N3；每个 stage–night 单元至少 10 个 30-s epoch；贡献夜数 85–87 |

**对照**：

- **正对照**：合成信号 `s(t) = sin(2π·1·t) + 0.3·sin(2π·14·t)·[1 + 0.9·sin(2π·1·t)]`（1 Hz 慢波 + 14 Hz 纺锤波，受 1 Hz 相位调制、深度 0.9），经同一滤波、Hilbert、18-bin、30 s epoch 流程，**MI = 0.078**。
- **负对照**：在每个 30 s epoch 内将 sigma 幅度做 8 次循环移位，滞后从 3–27 s（300–2700 采样点）均匀随机抽取，每个 epoch 重新抽取；记录替代 MI 的均值与 SD。配对超额 = 观测 MI − 替代 MI；对每夜跨导中位数的配对超额做双侧 Wilcoxon 符号秩检验。

**与 2026-11 旧版的差异**：

1. 旧的 positive control 记录为 MI = 0.0025；按 README 所写的 `sin(2π·14t)[1+0.9·sin(2π·1t)]` 定义复算无法得到该值（该定义缺少独立的 delta 相位分量，delta 滤波输出为数值噪声）。2026-12-27 起改用上式的复合合成信号，理论值与实测值均约 0.078，并统一更新 Methods/Results/Discussion。
2. 旧版全夜 MI 用未清洗 256 导；新版统一为清洗后 226 导，与 Part II 其他标记一致，因此旧值（mean 0.001335、CV 0.089 等）已被替换。

---

## 三、输入与输出

**输入**：

- `E:\zhaochenhao\101night_analy\101night-master\heterogeneity_formal\preprocessed\{night}_eeg.fif`（约 2 GB/夜；大文件不在 Git）
- `heterogeneity_reg_epi\logs\epoch_flags\{night}_flags.npz`（逐 epoch 插值 flags）
- `data/epoch_labels_kmeans_k5.csv`（YASA 分期标签；`gepoch` 由脚本按夜合并文件顺序拼接）

**输出**（计算端，不在 Git）：

`E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\pac_nrem\{night}_pac_ep.npz`

```
mi_epoch        (n_ep, 226) float32   逐 epoch 观测 MI
mi_surr_epoch   (n_ep, 226) float32   8 次随机滞后替代的 MI 均值
mi_surr_std     (n_ep, 226) float32   替代 MI 的 SD
stage           (n_ep,) int8          0 Wake, 1 N1, 2 N2, 3 N3, 4 REM, -1 缺标签
ch_names        (226,) <U4
n_ep            int32
```

**运行**：

```powershell
$env:NUMBA_CACHE_DIR="C:\Users\z\AppData\Local\Temp\101night_scratch\numba"
python code/PAC/m3b_pac_stages.py --worker 0/4
# 可并行多个 --worker i/4；已存在的 {night}_pac_ep.npz 自动跳过
```

汇总：

```powershell
python code/PAC/m3c_pac_stage_summary.py `
  --dir "E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\pac_nrem" `
  --npz "C:\...\pac_nrem_agg.npz" --csv "C:\...\pac_nrem_stage_summary.csv"
```

---

## 四、稿件中的数值（2026-12-27，87 夜 × 226 导）

### 1. 全夜（Table 5b 的 `Coupling_PAC` 行）

| 量 | 值 |
|---|---|
| 典型电极 MI（跨夜均值 ± SD，导间中位） | 0.001376 ± 0.000128 |
| 全域中位数 | 0.001358 |
| 全域 IQR | [0.001242, 0.001472] |
| 全域最大值 | 0.005989 |
| 全域范围 / 中位数 | 4.41 × |
| 跨夜 CV 中位 / 最大 | 0.093 / 0.369 |
| 替代 MI（典型电极） | 0.001357 |
| 配对超额（夜×导中位） | 1.0 × 10⁻⁵（64% 夜 > 0；Wilcoxon p = 2.7 × 10⁻⁵） |
| 导均值 vs CV Spearman | ρ = 0.439, p = 4.3 × 10⁻¹² |

### 2. 分阶段（Table 5c）

| Stage | Nights | Epochs/night (median) | Observed MI (typical electrode) | Surrogate MI | Excess MI (median) | Nights excess > 0 | Wilcoxon p | Median CV |
|---|---|---|---|---|---|---|---|---|
| Wake | 87 | 127 | 0.001320 ± 0.000204 | 0.001306 | −5.1 × 10⁻⁶ | 39% | 0.063 | 0.158 |
| N1 | 85 | 48 | 0.001258 ± 0.000227 | 0.001246 | −4.6 × 10⁻⁶ | 46% | 0.178 | 0.180 |
| N2 | 86 | 364 | 0.001263 ± 0.000120 | 0.001257 | 6.3 × 10⁻⁶ | 64% | 4.7 × 10⁻³ | 0.094 |
| N3 | 85 | 245 | 0.001532 ± 0.000163 | 0.001505 | 1.71 × 10⁻⁵ | 72% | 2.8 × 10⁻⁷ | 0.105 |
| REM | 85 | 102 | 0.001193 ± 0.000165 | 0.001192 | −1.27 × 10⁻⁵ | 26% | 1.1 × 10⁻⁵ | 0.139 |
| NREM | 87 | 672 | 0.001362 ± 0.000126 | 0.001351 | 5.1 × 10⁻⁶ | 63% | 4.3 × 10⁻³ | 0.092 |
| Whole-night | 87 | — | 0.001376 ± 0.000128 | 0.001357 | 1.0 × 10⁻⁵ | 64% | 2.7 × 10⁻⁵ | 0.093 |

配对比较（每夜跨导中位配对超额，双侧 Wilcoxon）：N3 超额 > Wake (p = 3.0 × 10⁻⁴)、N1 (p = 4.5 × 10⁻⁷)、N2 (p = 9.9 × 10⁻⁵)、REM (p = 6.5 × 10⁻¹²)。

**正对照**：MI = 0.078（深度 0.9 的 1 Hz + 14 Hz 复合合成信号）。因此 N3 的 MI 约为正对照的 2%（约 1/50），N3 超出替代的超额约为正对照的 0.02%（约 1/4500）。

---

## 五、解释限制（与 §4.6(1)、§4.7 一致）

1. 阶段分层后，N3 的 MI 最高、REM 最低，但随机移位替代重现了大部分阶段差异；超越替代的只有 N3 一个很小但跨夜一致的超额（约 N3 MI 的 1.1%），N2/NREM 更弱。
2. 替代 MI 在 REM 与 N1 高于观测 MI，说明循环移位零分布本身存在阶段依赖偏差；因此不能把阶段间 MI 差异直接解释为耦合强度差异。
3. 动态范围仍极窄：N3 的跨夜 CV（0.105）低，但相对强耦合正对照仍小两个数量级；不能作为稳定的个体耦合标记。
4. 更合适的后续分析：SWS 内事件相关（慢波触发平均）或相位分辨耦合，并配合正/负对照；目前的 30 s epoch 中位 MI 只作为可行性探针。

---

## 六、下游数据

| 文件 | 内容 |
|---|---|
| `data/pac/pac_nrem_stage_per_night_channel.csv` | 87 夜 × 226 导 × 6 阶段 + 全夜的观测/替代 MI（19,662 行 × 16 列，4.2 MB；`*_obs` / `*_sur`） |
| `data/pac/pac_nrem_stage_summary.csv` | Table 5c 的汇总表 |
| `data/part2_heterogeneity_87nights.xlsx` | `Summary`/`CV_Scalp`/`Nightly_Scalp` 的 `Coupling_PAC` 已更新为清洗后 226 导全夜口径；新增 `PAC_Stage` 工作表 |
| `data/pac/*_pac.npz`、`pac_mi_long.csv`、`pac_mi_per_night_channelstats.csv` | 2026-11 旧版（256 导、未清洗、92 夜）结果，保留作历史对照，不再对应稿件数字 |
