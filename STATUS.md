# 协作状态 STATUS（唯一事实源）

> **使用规则**：每台设备的智能体开工前 `git pull` 并读本文件对齐进度；收工后更新「最近改动」并 `git push`。这里的结论口径是全局一致的，不要凭本地 memory 另起一套。

## 当前阶段

Discussion 改善 + 耳部肌电 ICA 处理（待重算）

## 设备分工

| 设备 | 角色 | git 身份 (`user.name`) | 说明 |
|---|---|---|---|
| 本机 laptop | 文字修改 + 画图 | `laptop` | 读中间数据，不做重算 |
| 设备 B | 文字修改 + 画图 | `desktop`（待该机设置） | 同上 |
| E: 机器 | 计算端（重算） | `compute-e`（待该机设置） | 有原始数据 184 GB，跑 ICA / 源定位 / PSD 重算 |

## Git 协作规范

- 远程：`https://github.com/zliaric-real/101night`（私有仓库，分支 `master`）
- 工作区：`D:\zhaochenhao\101night`（**不要**把工作区放网盘同步目录）
- 新设备首次接入：`git clone https://github.com/zliaric-real/101night.git`，并设置本机身份：
  `git config --global user.name "该设备名"` 与 `git config --global user.email "该设备名@users.noreply.github.com"`
  （本机已设为 `laptop`；SSH key 或 GitHub 登录凭据按提示配置）
- 日常：开工 `git pull` → 读本文件 → 干活 → 更新本文件「最近改动」→ `git add -A && git commit && git push`
- 被 `.gitignore` 排除的大数据目录（`data/pkl`、`data/psd`、`data/source_work`、`data/fsaverage`）不进 Git；
  在工作区可用目录联接指向同步目录，例如：
  `cmd /c mklink /J D:\zhaochenhao\101night\data\psd "D:\BaiduSyncdisk\当前任务\文章\paper\data\psd"`

## 进行中的任务

- [ ] 耳部肌电 ICA：`code/m4_ica_artifact_removal.py` 已就绪，待 E: 机器装 `mne-icalabel` 后运行
- [ ] ICA 后重算 PSD（`data/psd/*.npz`）与源定位，复核 beta 相对功率 CV 排序是否变
- [ ] Discussion 全篇复核（§4.1/§4.3/§4.5 已改相对功率口径）

## 关键结论口径（已定，勿重复改动）

- 相对功率 = 每导五频带归一（和 = 1）；术语统一用 `form`，不用 `convention`
- CV 度量的是**稳定性（波动程度）**，不是估算精度；CV 相等 ≠ 估算水平相等
- 源定位与 PSD 的重算只在一台设备（E: 机器）做，其他设备只读产物

## 唯一事实源清单

- 任务/问题清单：[论文问题清单.md](论文问题清单.md)
- 本状态文件：[STATUS.md](STATUS.md)

## 最近改动（倒序，收工时追加一行）

- 2026-12-18 | 设备 A | 回退耳部电极剔除方案，改 ICA 方向；新增 `code/m4_ica_artifact_removal.py`；建 `.gitignore` 与本文件
- 2026-12-18 | laptop | 建 Git 工作区 `D:\zhaochenhao\101night`（232 文件/151.9 MB），覆盖推送至 GitHub `master`（commit `3f79a65`）；配置本机身份 `laptop` 与代理 `127.0.0.1:7897`
