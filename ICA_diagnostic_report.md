# ICA 肌肉伪迹去除 · 单夜诊断报告（compute-e，2026-12-18）

> 状态：**已暂停**（按用户指示只交诊断，未跑全量 88 夜、未重算 PSD/源定位）。
> 结论一句话：`code/m4_ica_artifact_removal.py` 在当前 `mne-icalabel 0.10.0` 下**不会报错但永远剔除 0 个成分**；
> 且 `n_components=0.95` 在该数据上只保留 **11 个 ICA 成分**，ICLabel 对 `muscle artifact` 的概率整体偏低（单夜最大 0.401）。

---

## 1. 环境与数据位置（实测）

| 项 | 实际值 |
|---|---|
| 正式 HET_DIR | `E:\zhaochenhao\101night_analy\101night-master\heterogeneity_formal` |
| 输入 fif | `<HET_DIR>\preprocessed\*_eeg.fif` **88 个**（27/34/95 已拼接，含 Nathalie-3）；另有 79 个 `*_eeg-1.fif` 分片（MNE 2 GB 切分，读主文件自动拼接） |
| 旧非正式树 | `...\101night-master\heterogeneity\preprocessed` 92 个片段（27a/b/c、34a/b、95a/b 未拼接）——**未用** |
| 正式性核对 | `heterogeneity_formal\psd\*.npz`(88) 与论文 `data\psd` 的 `Nathalie-1` 逐字节一致；`heterogeneity_formal\source\*.npz` 88 个齐全；旧源定位日志 `m5_fixed.log`：`method=dSPM, stride=10` |
| Python 环境 | `E:\anaconda\envs\eeg_101night\python.exe`（MNE 1.12.1, numpy 1.26.4, scipy 1.14.1, scikit-learn 1.8.0, yasa 0.7.0） |
| 新装依赖 | `mne-icalabel 0.10.0` |
| Git 工作区 | `E:\zhaochenhao\101night_git`（remote `https://github.com/zliaric-real/101night.git`，分支 master） |
| 代理 | 本机 `127.0.0.1:7890`（Clash；7897 未监听），已写入全局 git http/https 代理 |
| 其他 | 每夜 fif 输入平均 1.95 GB（88 夜共 171.3 GB，E: 剩余 195 GB）；`D:\101Night` 下无 `*_eeg.fif` |

## 2. 单夜试跑（命令与日志）

```powershell
$env:HET_DIR="E:\zhaochenhao\101night_analy\101night-master\heterogeneity_formal"
cd E:\zhaochenhao\101night_git
python code\m4_ica_artifact_removal.py --limit 1
```

首夜为 `Nathalie-100_20171210_124029_eeg.fif`（3,197,967 采样点 @100 Hz，256 导，7.5 h 级），关键日志：

```
  [1/1] Nathalie-100_20171210_124029_eeg.fif ...
Fitting ICA to data using 256 channels (please be patient, this may take a while)
Selecting by explained variance: 11 components
Computing Infomax ICA
Fitting ICA took 63.6s.
RuntimeWarning: The provided Raw instance does not seem to be referenced to a common average reference (CAR)...
RuntimeWarning: The provided Raw instance is not filtered between 1 and 100 Hz...
RuntimeWarning: The provided ICA instance was fitted with a 'infomax' algorithm. ICLabel was designed with
  extended infomax ... ICA(method='infomax', fit_params=dict(extended=True))
    ICA 成分 11 个，剔除 muscle 0 个
Writing ...\preprocessed_ica\Nathalie-100_20171210_124029_eeg.fif
Writing ...\preprocessed_ica\Nathalie-100_20171210_124029_eeg-1.fif
```

- 输出 `<HET_DIR>\preprocessed_ica\Nathalie-100_20171210_124029_eeg.fif`（2.15 GB）+ `-1.fif`（1.13 GB）已生成（与输入相同的 2 GB 切分规则）。
- 输出属性核对：`n_times=3,197,967`、256 导、100 Hz、`highpass=1.0`、`lowpass=40.0`、`projs=0`，通道名与顺序一致。
- 单夜总耗时约 5–6 分钟（加载 ~10 s、1 Hz 高通 ~17 s、ICA fit 63.6 s、ICLabel ~26 s、重建+保存 ~2 min）。

## 3. 三个根因（均有代码/实测证据）

### 3.1 mne-icalabel 0.10 的 API 不匹配 → 静默 0 剔除（无异常）
`m4_ica_artifact_removal.py:69-88` 假定 `label_components()` 返回 `{y_pred_proba:(n_comp,7), labels_order:[...], y_pred}`。
实测 0.10.0（`mne_icalabel/label_components.py:55-69`）：

```python
component_dict = {
    "y_pred_proba": y_pred_proba,   # 一维 (n_components,)，仅 argmax 类的概率
    "labels": labels,               # 字符串列表，如 'brain' / 'muscle artifact' / 'eye blink' / 'channel noise' / 'other'
}
```

- `labels_order` 键不存在 → `class_names=[]` → `"muscle" in class_names` 为假 → 走兜底 `[i for i,l in enumerate(labels) if l == "muscle"]`；
- 但标签字符串是 **`'muscle artifact'`**（带空格+artifact），不是 `'muscle'` → 兜底也永远匹配不到；
- 因此 **m4 对任何输入都剔除 0 个成分**（本次 `muscle 0 个` 不是“该夜没有肌电”，而是判据失效）。
- 完整 7 类概率实际保存在调用后的 `ica.labels_scores_`（`shape (n_comp, 7)`，列序按 `mne_icalabel/iclabel/label_components.py` 文档：brain, muscle artifact, eye blink, heart beat, line noise, channel noise, other）。

### 3.2 `n_components=0.95` 只保留 11 个成分
MNE `ICA.fit` 以“每通道类型单一 std”标准化（`ica.py:845-857`）后做 PCA，1/f 与空间平滑使方差高度集中在少数成分：
同一夜 `pca_explained_variance_` 累计：k=5→0.9154，k=10→0.9475，**k=11→0.9510**，k=20→0.970，k=30→0.981，k=50→0.991，k=64→0.994。

### 3.3 平均参考实际未生效 + ICLabel 设计口径
- `raw.set_eeg_reference("average", projection=True)` 生成的 proj `active=False`（mini 探针实测）；MNE `ICA._compute_pre_whitener/_pre_whiten` 只应用 active 的 proj → **ICA 实际是在 Cz 参考（未 CAR）数据上拟合/重建**；输出数据仍保留 Cz 公共信号（通道均值幅度与输入同量级），`m4` 注释“average reference 已应用”与 `del_proj()` 的说法不准确。
- 下游 `m1_psd_topography.py` 与 `m5_source_localization.py` 都会自行 `set_eeg_reference('average', ...)`，所以对其数值无碍；但 ICLabel 按 **CAR + 1–100 Hz + extended infomax** 设计，本数据仅 1–40 Hz（低通 40 Hz 截掉了肌电高频主特征）、未 CAR、非 extended infomax，都会拉低 muscle 概率。
- 另注意：m4 对数据做了 **1 Hz 高通**；PSD 的 delta 为 0.5–4.5 Hz，即使 0 剔除，输出 delta 也会因 0.5–1 Hz 被截而改变（不是“零变化”）。

## 4. 同夜三组 n_components 诊断（ICLabel 完整概率）

| n_components | 成分数 | argmax 标签分布 | argmax='muscle artifact' | P(muscle)≥0.5 | ≥0.3 | ≥0.1 | 最大 P(muscle) |
|---|---|---|---|---|---|---|---|
| **0.95（原脚本）** | 11 | brain 1, channel noise 2, other 8 | 0 | 0 | 0 | 2 | 0.170 |
| 0.99 | 48 | brain 7, channel noise 19, eye blink 4, muscle artifact 1, other 17 | 1（P=0.401） | **0** | 1 | 6 | 0.401 |
| 64（固定） | 64 | brain 9, channel noise 26, eye blink 2, other 27 | 0 | **0** | 0 | 11 | 0.251 |

- 0.95 的 11 个成分概率明细：idx0 P(muscle)=0.170（other 0.657）、idx6 0.128（brain 0.201/other 0.456）、idx7 0.043、idx9 0.025、idx4/idx8 为 channel noise（0.96/0.87）、idx5 为 brain（0.724）、其余 other。
- 0.99 中唯一 argmax='muscle artifact' 的成分为 idx5：P(muscle)=0.401，other=0.342，brain=0.008，eye=0.037，line=0.003，chnoise=0.001。
- 64 成分时最高的 P(muscle) 仅 0.251（idx40，同时 brain=0.295）。
- 结论：**单夜数据上，无论 0.95/0.99/64，“P(muscle)≥0.5”均为 0 个**；即使修好 API，按原阈值仍不会剔除任何成分（其他夜是否不同需逐夜验证）。

## 5. 待决定事项（如需继续）

1. **判据**：修 API 后按原意用 `ica.labels_scores_[:, 1] >= 0.5`（或直接 `labels == "muscle artifact"`）；阈值是否仍取 0.5？argmax 口径该夜会剔 1 个（P=0.401）。
2. **成分数**：是否把 `n_components` 从 0.95（11 个）提高到 0.99（48 个）或固定 ~64？全量耗时估算：0.99 单夜 ICA ~220 s + ICLabel ~70 s；64 成分 ~270 s + ~87 s，88 夜约 10–12 h（不含 PSD/源定位）。
3. **是否 `apply_proj()` 真正做 CAR、是否 `fit_params=dict(extended=True)`**（更贴近 ICLabel 设计，但改变原脚本行为）。
4. **1 Hz 高通对 delta 的影响**：下游 PSD 前是否接受（或改用 0.5 Hz 等低于 delta 下限的高通，仅当需要保 0.5–1 Hz）。
5. 若改成其他参数重跑，需要先清理/覆盖已生成的单夜试跑输出：
   `heterogeneity_formal\preprocessed_ica\Nathalie-100_20171210_124029_eeg.fif` 与 `..._eeg-1.fif`（m4 遇同名会跳过）。

## 6. 本次产出/改动

- 新增输出（单夜试跑）：`<HET_DIR>\preprocessed_ica\Nathalie-100_20171210_124029_eeg.fif` + `-1.fif`（尚未清理）。
- 本报告：`ICA_diagnostic_report.md`；`STATUS.md` 追加一行记录。
- 临时诊断脚本与原始日志在 `C:\Users\z\Documents\Trae-CN\temp_20261217_01\scratch\`（`diag_ica_n100.py/.out`、`ica_trial.log`、`probe_proj.py` 等，未入 Git）。
- 未改动仓库内任何代码；未跑全量 ICA、PSD、源定位。
- 本机踩坑备忘：Trae 沙箱下 `import mne` 会卡在 numba 缓存（`tempfile.NamedTemporaryFile` 反复重试）；设置 `NUMBA_CACHE_DIR` 指向可写目录后 `import mne` 0.3 s。
