# 全脑异质性图集（H1–H6）· Heterogeneity figures

对应 `../../fig/heterogeneity_formal/` 下的图片，服务稿件 §3.7–§3.11（Table 5a/5b/6/7 的图形式呈现）。

---

## 一、脚本与图片对应

| 脚本 | 输出图片 | 内容 |
|---|---|---|
| `visualize_heterogeneity_cv.py` | `H1_cv_topography.png` | 9 个标记 × (插值地形图 / 原始电极散点) 并列 |
| 同上 | `H2_cv_vs_mean.png` | CV–均值散点 9 宫格 + Spearman ρ（底效应诊断） |
| 同上 | `H3_cv_ranking.png` | 全部标记的 CV 排序（中位数 + IQR） |
| 同上 | `H4_source_cv_heatmap.png` | 68 DK 区 × 5 频段源空间 CV 热图（rel / abs 双面板） |
| 同上 | `H5_source_stability.png` | 4 种稳定性度量 + 88×88 跨夜相关矩阵 |
| 同上 | `H6_spindle_detectors.png` | SSSM vs YASA 双检测器对比 |
| `diagnose_cv_hotspot.py` | `CV_hotspot_diagnosis.png` | 头顶 CV 热点的成因诊断（含/不含 Nathalie-3 对照） |
| `raw_emg_band_extract.py` | 计算端 `heterogeneity_reg_epi_4hz/raw_emg/*.npz` | 从原始 250 Hz `.mff`（`signal1.bin` 直接按块解析，仅读左右侧颞–面颊通道簇）提取每 30 s epoch、32 个侧颞–面颊导的 30–45 Hz `Welch` 功率（并保存 30–40、40–45、原始 16–30 Hz） |
| `emg_sensitivity_analysis.py` | `data/emg_sensitivity/*.csv` | 残余肌电敏感性分析：分期 beta CV/空间格局 + 直接 30–45 Hz EMG 功率的分期差异、逐夜/逐电极/分期内的 beta–EMG 相关 |
| `h7_h8_emg_sensitivity_figures.py` | `H7_emg_beta_stage_sensitivity.png/.pdf` | 分期 beta 相对/绝对 CV、空间相似性、各状态直接 30–45 Hz EMG 功率与逐状态 beta CV 地形图（226 导 + 30 重导灰点） |
| 同上 | `H8_emg_beta_correlations.png/.pdf` | 逐夜直接 EMG 功率 vs beta 水平/空间 CV/图偏差、逐电极相关分布与地形图、逐状态 EMG–beta 相关 |

---

## 二、运行

```bash
conda activate eeg_101night
python visualize_heterogeneity_cv.py --formal
python diagnose_cv_hotspot.py --formal
```

`--formal` 表示使用 87 夜正式口径（已拼接多段夜、已排除 Nathalie-3）。不带该参数会走原版 92 记录路径，本目录已统一指向 `--formal` 数据源，建议始终加此参数。

输出写入 `../../fig/heterogeneity_formal/`。

---

## 三、依赖与改造

**2026-11-27 改动**（详见各文件头部注释）：

| 项 | 原 | 现 |
|---|---|---|
| 根路径 | 硬编码 `E:\zhaochenhao\...` | `Path(__file__).resolve().parent.parent` |
| 汇总表 | `heterogeneity_formal/heterogeneity_results_exclNathalie-3.xlsx` | `../../data/part2_heterogeneity_87nights.xlsx` |
| 输出 | `results/heterogeneity_formal/` | `../../fig/heterogeneity_formal/` |
| 电极坐标 | 读 `preprocessed/*_eeg.fif` 的 info | **MNE 标准 `GSN-HydroCel-256` montage** |

坐标来源改动的理由：原始脚本从缓存 fif 里取 EGI 实测坐标，而预处理数据不在 `data/` 中。标准 montage 用的是同一套 EGI 256 布局，对地形插值无实质影响。

---

## 四、数据依赖状态

| 依赖 | 状态 |
|---|---|
| `data/part2_heterogeneity_87nights.xlsx`（87 夜正式口径，5 个工作表） | ✅ 已备 |
| `data/emg_sensitivity/*.csv`（残余肌电敏感性分析输出） | ✅ 已备（2026-12-28） |
| 计算端 `heterogeneity_reg_epi_4hz/psd`、`raw_emg`（H7/H8 分析输入）与原始 `D:\101Night\*.mff` | 仅计算端有 |
| `data/source_work/heterogeneity_results.xlsx`（88 夜含 N-3，仅诊断图作对照） | ✅ 已备（3.6 MB） |
| MNE 标准 montage | ✅ 内置 |
| `results_pkl/*_results.pkl`（88 个，649 MB） | ❌ **未复制** |

**实测结果**（2026-11-27）：

```
H1_cv_topography.png         2343.0 KB  ✅
H2_cv_vs_mean.png            1040.3 KB  ✅
H3_cv_ranking.png             345.5 KB  ✅
H4_source_cv_heatmap.png      463.9 KB  ✅
CV_hotspot_diagnosis.png     1051.1 KB  ✅
H5_source_stability.png                ❌ 需 results_pkl
H6_spindle_detectors.png               ❌ 未执行（H5 中断）
```

诊断图重跑还当场复现了 Nathalie-3 的成因（脚本自带输出）：

```
delta CV Top-6 通道:
   E196  CV=7.08  (去N3后 0.42)
   E132  CV=7.03  (去N3后 0.39)
   E186  CV=6.80  (去N3后 0.39)
   E61   CV=0.84  (去N3后 0.85)
   E10   CV=0.55  (去N3后 0.56)
   E72   CV=0.55  (去N3后 0.54)

delta 中 CV>1 的通道数: 含N3=3, 去N3=0
```

即三个插值通道贡献了全部极端 CV，其余通道几乎不受影响——与 §3.1 的记述一致。

H5 在 `np.vstack([mats[k] for k in keys])` 处报 `ValueError: need at least one array to concatenate`，因为 `results_pkl/` 目录不存在，取不到任何 `source.roi_rel` 矩阵。

---

## 五、关于 H6：对应章节已删除

`H6_spindle_detectors.png` 画的是 SSSM 与 YASA 两个纺锤波检测器的通道散点与地形图对比。稿件 §3.8（Spindle and slow-wave event detection）已于 2026-11-27 整节删除，YASA 纺锤波检测不再出现于正文。

因此 H6 目前**无需重跑**，其代码保留仅为历史可追溯。若将来恢复该节，需先补 `results_pkl`。

---

## 六、若要跑通 H5

需要把 `heterogeneity_formal/results_pkl/*_results.pkl`（88 个，649 MB）复制到 `data/results_pkl/`。这些 pkl 每夜含 `source.roi_rel`（68×5 相对源功率），H5 用它重算 88×88 跨夜相关矩阵。

注意 H5 的**结论**（Stability_rel_profile r = 0.991、Stability_abs_spatial 0.947 等）已完整记录在
`data/part2_heterogeneity_87nights.xlsx` 的 `Summary` 与 `Source_Stability` 工作表里，不重跑也能核对稿件数字；只有重新生成这张图需要 pkl。
