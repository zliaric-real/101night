# 绘图代码（相对路径版）· Figure code

本目录的脚本已改造为**相对路径**，可在任意机器上运行，只需保持目录结构：

```
paper/
├── code/            <- 本目录（脚本）
├── fig/             <- 输出图片
└── data/            <- 输入数据
    ├── pkl/features_pkl_3/   (92 个 .pkl + hypno_stages.csv)
    ├── psd/                  (88 个 .npz)
    ├── night_metrics.csv
    ├── epoch_labels_kmeans_k5.csv
    └── ...
```

路径在脚本内由 `Path(__file__).resolve().parent` 推导，**与当前工作目录无关**（notebook 除外，见下）。

---

## 一、脚本与图片对应

| 脚本 | 原文件名 | 输出图片 |
|---|---|---|
| `fig01_single_channel_structure.py` | visualize_single_channel.py | `01_sleep_staging_heatmap.png`、`03_stage_duration_absolute.png`、`04_transition_matrix.png`、`05_transitions_all_pairs.png`、`06_feature_wave_counts.png` |
| `fig02_periodicity.py` | visualize_periodicity.py | `09_periodicity_summary.png` |
| `fig03_cv_convergence.py` | visualize_cv_cumulative.py | `11_cv_cumulative_convergence.png` |
| `fig04_topography.py` | analysis_step2_figures.py | `fig1_topography_yasa.png`、`fig1_topography_kmeans.png`、`fig2_sim_yasa.png`、`fig2_sim_kmeans.png` |
| `fig05_hypnogram.py` | analysis_stepB_hypnogram.py | `fig_hypnogram_3nights.png` |
| `kmeans_k5_pipeline.ipynb` | K_3.ipynb | `elbow_kmeans.png`、`9.1_confusion_matrix.png`、`9.2_tsne.png`、`9.3_stage_composition.png` |
| `single_channel_data.py` | 同名（共享模块） | — （被 fig02/fig03 import） |
| `fig06_aperiodic_stability.py` | make_aperiodic_figures.py | `F9_aperiodic_stability_and_stages.png/pdf` |
| `fig07_cycle_mismatch.py` | make_aperiodic_mismatch_figure.py | `F10_cycle_mismatch_diagnostic.png/pdf` |
| `aperiodic_cycles_analysis.py` | 同名（数据生成，非作图） | 输出 `data/aperiodic/` 下 5 个 csv/json |
| `m5_source_localization.py` | 同名（M5 正式管线） | 输出 `data/source_work/source/{night}_src.npz` |
| `source_loc_standalone.py` | 同名（单夜独立工具） | 单夜调试，脑地形图可选 |
| `step4_source_loc.py` | 同名（早期切片版） | 逐夜独立进程，内存自动回收 |

---

## 二、运行方式

```bash
conda activate eeg_101night

python fig01_single_channel_structure.py     # 5 张图
python fig02_periodicity.py                  # 1 张（Lomb-Scargle）
python fig03_cv_convergence.py               # 1 张
python fig04_topography.py                   # 4 张（需 data/psd/）
python fig05_hypnogram.py                    # 1 张（需 data/night_metrics.csv）
```

notebook 需在 `code/` 目录下启动 Jupyter 后顺序执行（其路径由 `Path.cwd()` 推导）。

---

## 三、2026-11-27 修改记录

全部脚本相比原始版本做了三项改动：

**① 数据源切换**
`features_pkl_2`（21 keys，仅 EEG）→ `features_pkl_3`（41 keys，含 EOG），且改为读取 `data/pkl/features_pkl_3/`。

**② 路径相对化**
- 输入：`../data/...`
- 输出：`../fig/`
- 共享模块 `single_channel_data.py` 的 `ROOT` 改为 `Path(__file__).resolve().parent.parent`，`PKL_DIR` 指向 `data/pkl/features_pkl_3`

**③ 移除 `--psd-fixed` 开关**
`fig02`/`fig03` 原有的 `--psd-fixed` 参数原本用于切换到 `features_pkl_2_psd_fixed/` 目录。新数据源 `features_pkl_3` 的 PSD 本身就是未归一化版本（五带和 median ≈ 0.92），无需该开关，代码中已删除 `PSD_FIXED` 相关分支，`SUF` 恒为空串。

**④ 附带修正**
`fig04_topography.py` 的标签文件由 `epoch_labels_full_kmeans.csv` 改为 `data/epoch_labels_kmeans_k5.csv`（同一内容，更明确的名字）；`mapping.json` 与 `sim_*.csv` 改为写入 `data/` 而非图片目录。

每个脚本文件头部均有对应修改记录注释块。

---

## 四、各脚本的数据依赖

| 脚本 | 必需输入 | `data/` 是否已备 |
|---|---|---|
| fig01 | `pkl/features_pkl_3/*.pkl` | ✅ 92 个（1.15 GB） |
| fig02 | 同上 | ✅ |
| fig03 | 同上 | ✅ |
| fig04 | `psd/*.npz` + `epoch_labels_kmeans_k5.csv` | ✅ 88 个 npz（0.37 GB）+ csv |
| fig05 | `pkl/features_pkl_3/*.pkl` + `night_metrics.csv` | ✅（night_metrics 已按 88 夜重建） |
| kmeans notebook | `pkl/features_pkl_3/*.pkl` | ✅ |

---

## 五、与旧版图片的差异

`../fig/` 下现有的 16 张图生成于 2026 年 9–11 月，用的是 **86 夜**、`features_pkl_2`。用本目录脚本重跑将得到 **88 夜**、`features_pkl_3` 的结果，数值会与旧图不同——这是预期行为，重跑后的图与稿件正文口径一致。

`fig02` 与 `fig03` 的输出文件名不再带 `_psd_fixed` 后缀。

---

## 六、非周期（aperiodic）分析线

| 脚本 | 作用 |
|---|---|
| `aperiodic_cycles_analysis.py` | 用 IRASA 非周期斜率的夜内 z 化序列「峰—峰间期」定义睡眠周期，输出 `data/aperiodic/{cycles,per_night,stage_slope,band_vs_classical_counts}.csv` 与 `summary.json` |
| `fig06_aperiodic_stability.py` | F9：非周期斜率的跨夜稳定性与分期信息 |
| `fig07_cycle_mismatch.py` | F10：非周期周期与常规分期的错配诊断 |

数据流：
```
data/pkl/features_pkl_3/  (aperiodic.slope_per_epoch, E21, IRASA)
        |
        v  aperiodic_cycles_analysis.py
data/aperiodic/*.csv  +  summary.json
        |
        +--> fig06_aperiodic_stability.py  ->  fig/F9_*.png/pdf
        +--> fig07_cycle_mismatch.py       ->  fig/F10_*.png/pdf
```

注意：`aperiodic_cycles_analysis.py` 只需 pkl，不依赖其它脚本；两个作图脚本只读 `data/aperiodic/` 的 csv，可在不重算的情况下直接出图。

---

## 七、源定位（source localization）分析线

三个脚本是同一技术的三种封装，用途不同：

| 脚本 | 定位 | 输入 | 特点 |
|---|---|---|---|
| `m5_source_localization.py` | **正式管线**（产出论文用的 92 个 `_src.npz`） | 工作目录下 `preprocessed/*_eeg.fif` | 逐夜批处理；前向解只算一次并存盘复用；`--limit/--method/--stride` |
| `source_loc_standalone.py` | 单夜独立工具 | `--mff` 直接给原始 .mff | 零外部依赖、`# %%` 可当 notebook 跑、6 频带（含 gamma）、可选脑图 |
| `step4_source_loc.py` | 早期切片版 | `--mff` + `--night` | 分时间片加载以控制内存，跑完进程退出回收约 2 GB |

共同的技术参数：fsaverage 模板脑、3 层 BEM（0.3 / 0.006 / 0.3 S/m）、dSPM 或 eLORETA、Desikan-Killiany 68 区、平均参考。

**输出结构**（`{night}_src.npz`）：
```
roi_rel           (68, 5)   相对源功率中位数
roi_abs           (68, 5)   绝对源功率中位数（dSPM 单位）
roi_per_epoch_rel (n_epoch, 68, 5)
roi_names / band_names / n_epoch_used
```

### ⚠️ 运行前提

源定位的**输入不是 pkl，而是预处理后的连续数据** `{night}_eeg.fif`（约 2 GB/夜，92 夜合计约 184 GB），这部分**不在 `data/` 中**。因此：

- `m5_source_localization.py` 默认工作目录为 `../data/source_work`，需先把 `preprocessed/*_eeg.fif` 放进去，或用环境变量覆盖：

```bash
set HET_DIR=E:\zhaochenhaoAnight_analyAnight-master\heterogeneity
python m5_source_localization.py --method dSPM --stride 10
```

- `source_loc_standalone.py` / `step4_source_loc.py` 由命令行直接给 `.mff` 路径，无固定依赖。
- `m5` 没有 `-h` 选项，直接运行即进入批处理；缺 fif 时会因 `cache_files[0]` 为空而报 `IndexError`，这属正常提示而非代码错误。

源空间的下游分析（跨夜稳定性、脑图）见 `data/part2_heterogeneity_87nights.xlsx` 的 `CV_Source` / `Source_Stability` / `Nightly_Source` 工作表。
