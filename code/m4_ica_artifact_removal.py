# -*- coding: utf-8 -*-
"""
模块 M4b：ICA 肌肉伪迹去除（源定位 / PSD 之前，需连续 *_eeg.fif）
===================================================================
在预处理后的连续 EEG 上做 ICA，用 ICLabel 自动识别并剔除肌肉（muscle）成分，
消除颞肌/咬肌肌电对 beta/sigma 频段的污染（fig1 耳部热点、beta 相对功率 CV 偏高）。

输入：{HET_DIR}/preprocessed/*_eeg.fif   （256 导连续信号，Cz ref，100 Hz，约 2 GB/夜）
输出：{HET_DIR}/preprocessed_ica/*_eeg.fif（ICA 去肌电后，average reference 已应用）

流程：
  1. 读 raw
  2. 1 Hz 高通（ICA 前必须，去除慢漂移；肌电/脑电成分在高频区分更清晰）
  3. average reference（projection=True，ICA.fit 时会自动 apply）
  4. ICA(infomax, n_components=0.95) fit（decim 降采样加速，不改变最终数据）
  5. ICLabel 自动标注每个成分（brain/muscle/eye/heart/line noise/channel noise/other）
  6. 剔除 muscle 成分
  7. 重建，del_proj 后保存（下游源定位脚本会重新设置 reference 投影）

依赖：mne、mne_icalabel（pip install mne-icalabel）

用法：
  python m4_ica_artifact_removal.py [--limit N] [--muscle-thresh 0.5]

注意：
  - 本机（绘图机）无 *_eeg.fif，须在原始数据机（E:）运行。
  - ICA 对「弥散、多点、与脑电混合」的伪迹最有效；耳部肌电虽局灶，但 ICA 可
    在不丢电极的前提下从信号层面减去肌肉贡献，保留 256 导空间完整性。
  - 跑完后下游需重算：
      a. PSD（data/psd/*.npz，地形图 fig1 用）——用本机原有 PSD 脚本，指向 ICA 后 fif
      b. 源定位（m5_source_localization.py）——把 preprocessed_ica/*_eeg.fif 复制到
         preprocessed/ 覆盖后再跑，或用 HET_DIR 指向 ICA 后的工作目录
"""
import os, gc, sys
from pathlib import Path

import numpy as np
import mne

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
WORK_DIR = Path(os.environ.get("HET_DIR", str(_PAPER / "data" / "source_work")))
IN_DIR = WORK_DIR / "preprocessed"
OUT_DIR = WORK_DIR / "preprocessed_ica"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FILTER_LOW = 1.0           # ICA 前高通下限（Hz）
N_COMPONENTS = 0.95        # 保留 95% 方差的成分数
ICA_METHOD = "infomax"     # EEG 常用；备选 "fastica"
ICA_DECIM = 5              # fit 时降采样倍数（100 Hz → 20 Hz，加速 fit，不影响重建）
RANDOM_STATE = 97


def list_input():
    return sorted(IN_DIR.glob("*_eeg.fif"))


def process_one(fif_path, out_path, muscle_thresh):
    raw = mne.io.read_raw_fif(str(fif_path), preload=True, verbose=False)
    raw.filter(FILTER_LOW, None, fir_design="firwin", verbose=False)
    raw.set_eeg_reference("average", projection=True, verbose=False)

    ica = mne.preprocessing.ICA(
        n_components=N_COMPONENTS, method=ICA_METHOD,
        random_state=RANDOM_STATE, max_iter=500, verbose=False)
    ica.fit(raw, decim=ICA_DECIM)
    n_comp = ica.n_components_

    from mne_icalabel import label_components
    ic_labels = label_components(raw, ica, method="iclabel")
    labels = ic_labels["labels"]                       # 每个成分的 argmax 标签
    proba = ic_labels.get("y_pred_proba", None)        # (n_comp, n_class)

    # 找出 muscle 成分：以概率阈值为主（更稳健），标签兜底
    muscle_idx = []
    if proba is not None:
        class_names = list(ic_labels.get("labels_order", []))
        # mne_icalabel 有时把类别名放在不同键，这里做兼容
        if not class_names and "y_pred" in ic_labels:
            class_names = list(ic_labels["y_pred"].columns) if hasattr(ic_labels["y_pred"], "columns") else []
        if "muscle" in class_names:
            j = class_names.index("muscle")
            muscle_prob = proba[:, j]
            muscle_idx = [i for i, p in enumerate(muscle_prob) if p >= muscle_thresh]
        else:
            muscle_idx = [i for i, l in enumerate(labels) if l == "muscle"]
    else:
        muscle_idx = [i for i, l in enumerate(labels) if l == "muscle"]

    print(f"    ICA 成分 {n_comp} 个，剔除 muscle {len(muscle_idx)} 个")

    raw_clean = raw.copy()
    if muscle_idx:
        ica.apply(raw_clean, exclude=muscle_idx)
    raw_clean.del_proj()               # average reference 已 apply，清 proj 供下游重建
    raw_clean.save(str(out_path), overwrite=True)

    del raw, raw_clean, ica
    gc.collect()


def main():
    files = list_input()
    limit = None
    muscle_thresh = 0.5
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    if "--muscle-thresh" in sys.argv:
        muscle_thresh = float(sys.argv[sys.argv.index("--muscle-thresh") + 1])
    files = files[:limit] if limit else files
    if not files:
        raise SystemExit(f"未找到输入文件：{IN_DIR}（需先放入 *_eeg.fif）")

    print(f"ICA 去肌电 {len(files)} 夜 (muscle_thresh={muscle_thresh})...")
    for i, f in enumerate(files, 1):
        out = OUT_DIR / f.name
        if out.exists():
            print(f"  [{i}/{len(files)}] 跳过 {f.name}")
            continue
        print(f"  [{i}/{len(files)}] {f.name} ...")
        try:
            process_one(f, out, muscle_thresh)
        except Exception as e:
            import traceback
            traceback.print_exc()
            gc.collect()


if __name__ == "__main__":
    main()
