# 101night 项目协作规则（所有设备通用）

本仓库由多台设备（laptop / desktop / compute-e）共同维护，文本、代码、小数据在 Git 中同步，大文件不入 Git。

## 强制工作流（每个任务都必须遵守）

1. **开工先同步**：任何修改前，先在仓库根目录执行 `git pull`，然后阅读根目录 `STATUS.md`（共享进度的唯一事实源）。
2. **只在 Git 工作区改**：本仓库目录为唯一工作区（laptop: `D:\zhaochenhao\101night`；desktop: `F:\paper\101night`；计算端: `E:\zhaochenhao\101night_git`）。不要改另外的网盘副本。
3. **收工必提交**：任务结束时：
   - 更新 `STATUS.md` 的「最近改动」（格式：`日期 | 设备名 | 做了什么/关键结果`）
   - `git add -A && git commit -m "<简述>" && git push`
   - 若 push 被拒（远端有更新），先 `git pull --rebase` 解决后再 push；不要把冲突留着不管。
4. **大文件不入 Git**：`data/pkl`、`data/psd`、`data/source_work`、`data/fsaverage`、`*.npz`、`*.pkl` 被 `.gitignore` 排除；原始数据（计算端 `D:\101Night`，约 800 GB）不参与 Git，也不得删除或移动。
5. **绝不执行 `git clean`、`git reset --hard` 或强制覆盖他人提交**；计算端有不在仓库中的额外分析代码（在 `E:\zhaochenhao\101night_analy\101night-master`），不得删除/覆盖。
6. **结论口径以 STATUS.md 为准**：不要凭本地记忆另起一套；有变化先在 STATUS.md 记录再改正文。
7. **计算端分工**：需要原始数据或重算（ICA / 源定位 / PSD）的任务只交给计算端（compute-e）；其他设备只改文字与画图（读中间产物）。
8. **Word 手稿与 md 同步**：`101night_manuscript.docx` 以 2026-12-30 用户在 Word 中修改后的版本为当前基准，三台设备都不得再用 md 重新生成并覆盖它（保留其中手动输入的公式与排版）。后续正文内容修改仍先在对应的 `my_manuscript_*.md`（intro / method / results / discussion / references）中进行，再同步到 `101night_manuscript.docx`；补充材料以 `101night_supplementary.docx` 为准。

## 关键文档
- 进度与口径：[STATUS.md](../../STATUS.md)
- 任务/问题清单：[论文问题清单.md](../../论文问题清单.md)
