# -*- coding: utf-8 -*-
"""
模块 M4b：ICA 肌肉伪迹去除（源定位 / PSD 之前，需连续 *_eeg.fif）
===================================================================
在预处理后的连续 EEG 上做 ICA，用 ICLabel 自动识别并剔除肌肉（muscle）成分，
消除颞肌/咬肌肌电对 beta/sigma 频段的污染（fig1 耳部热点、beta 相对功率 CV 偏高）。

输入：{HET_DIR}/preprocessed/*_eeg.fif   （256 导连续信号，Cz ref，0.1–40 Hz，100 Hz，约 2 GB/夜）
输出：{HET_DIR}/preprocessed_ica/*_eeg.fif（ICA 去肌电后，average reference 已应用）

流程（与 2026-12-18 旧版相比的关键修复）：
  1. 读 raw，真正施加 average reference（projection=False，旧版 projection=True 未生效）
  2. 拟合副本 1 Hz 高通（只用于 ICA 拟合 + ICLabel，旧版把 1 Hz 高通写进了输出、截掉 delta 0.5–1 Hz）
  3. ICA(infomax, extended=True, n_components=0.99) 全采样拟合（旧版 decim=5 会混叠 20–40 Hz 肌电）
  4. ICLabel 标注；muscle 概率取 ica.labels_scores_[:, 1]（旧版键名/标签不匹配，永远 0 剔除）
  5. 剔除 P(muscle) >= threshold 的成分
  6. 施加到原始（0.1–40 Hz，未额外高通）raw 后保存，保证 delta 口径与旧 PSD 可比

依赖：mne、mne_icalabel（pip install mne-icalabel）

用法：
  python m4_ica_artifact_removal.py [--limit N] [--threshold 0.5] [--n-components 0.99]
                                    [--no-extended] [--force]

审计产物（供复现与后续换阈值重判，不必重拟合）：
  preprocessed_ica/ica/{night}_ica.fif         ICA 对象
  preprocessed_ica/ica_log/{night}_ica.npz     完整 7 类概率 / 标签 / 剔除索引 / 参数
  preprocessed_ica/_ica_summary.csv            逐夜成分数 / P(muscle) 分布 / 各阈值剔除数 / 耗时

注意：
  - 本机（绘图机）无 *_eeg.fif，须在原始数据机（E:）运行。
  - 跑完后下游需重算：
      a. PSD（用 m1_psd_topography.py 指向 ICA 后 fif）
      b. 源定位（m5_source_localization.py 指向 ICA 后 fif）
"""
import argparse
import csv
import gc
import os
import time
from pathlib import Path

import numpy as np
import mne

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
WORK_DIR = Path(os.environ.get("HET_DIR", str(_PAPER / "data" / "source_work")))
IN_DIR = WORK_DIR / "preprocessed"
OUT_DIR = WORK_DIR / "preprocessed_ica"
ICA_DIR = OUT_DIR / "ica"
LOG_DIR = OUT_DIR / "ica_log"
SUMMARY_CSV = OUT_DIR / "_ica_summary.csv"

FIT_FILTER_LOW = 1.0        # 仅用于 ICA 拟合副本的高通下限（Hz）
ICA_METHOD = "infomax"
RANDOM_STATE = 97
MAX_ITER = 500
# ICLabel 7 类列顺序（mne_icalabel 0.10.0 文档）：muscle artifact 在第 1 列
CLASS_NAMES = ["brain", "muscle artifact", "eye blink", "heart beat",
               "line noise", "channel noise", "other"]
MUSCLE_COL = 1


def list_input():
    import re
    return sorted(f for f in IN_DIR.glob("*_eeg.fif")
                  if not re.search(r"-\d+\.fif$", f.name))


def fit_and_label(raw_fit, n_components, extended):
    """在 1 Hz 高通副本上拟合 ICA 并 ICLabel 标注，返回 ica 与 muscle 相关量。"""
    fit_params = dict(extended=True) if extended else None
    ica = mne.preprocessing.ICA(
        n_components=n_components, method=ICA_METHOD,
        fit_params=fit_params, random_state=RANDOM_STATE,
        max_iter=MAX_ITER, verbose=False)
    ica.fit(raw_fit)

    from mne_icalabel import label_components
    label_components(raw_fit, ica, method="iclabel")

    scores = ica.labels_scores_                    # (n_comp, 7)
    muscle_prob = scores[:, MUSCLE_COL]
    argmax = np.argmax(scores, axis=1)
    return ica, muscle_prob, argmax


def process_one(fif_path, out_path, threshold, n_components, extended, force):
    night = fif_path.name.replace("_eeg.fif", "")
    t0 = time.time()

    # ---------- 拟合 pass ----------
    raw = mne.io.read_raw_fif(str(fif_path), preload=True, verbose=False)
    raw.set_eeg_reference("average", projection=False, verbose=False)  # 真正施加 CAR
    raw_fit = raw.copy()
    raw_fit.filter(FIT_FILTER_LOW, None, fir_design="firwin", verbose=False)
    del raw
    gc.collect()

    ica, muscle_prob, argmax = fit_and_label(raw_fit, n_components, extended)

    n_comp = ica.n_components_
    muscle_idx = [int(i) for i, p in enumerate(muscle_prob) if p >= threshold]
    muscle_idx_ge_03 = [int(i) for i, p in enumerate(muscle_prob) if p >= 0.3]
    argmax_muscle_idx = [int(i) for i, a in enumerate(argmax) if a == MUSCLE_COL]
    max_muscle = float(muscle_prob.max()) if n_comp else float("nan")

    # 审计产物：ICA 对象 + 完整概率
    ICA_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ica.save(str(ICA_DIR / f"{night}_ica.fif"))
    np.savez_compressed(
        str(LOG_DIR / f"{night}_ica.npz"),
        labels_scores=ica.labels_scores_.astype(np.float32),
        argmax=argmax.astype(np.int16),
        muscle_prob=muscle_prob.astype(np.float32),
        muscle_idx=np.array(muscle_idx, dtype=np.int32),
        muscle_idx_ge_03=np.array(muscle_idx_ge_03, dtype=np.int32),
        argmax_muscle_idx=np.array(argmax_muscle_idx, dtype=np.int32),
        threshold=float(threshold), n_components=n_components,
        method=ICA_METHOD, extended=bool(extended),
        fit_filter_low=FIT_FILTER_LOW,
        class_names=np.array(CLASS_NAMES), muscle_col=int(MUSCLE_COL))
    del raw_fit
    gc.collect()

    # ---------- 施加 pass ----------
    raw2 = mne.io.read_raw_fif(str(fif_path), preload=True, verbose=False)
    raw2.set_eeg_reference("average", projection=False, verbose=False)
    if muscle_idx:
        ica.apply(raw2, exclude=muscle_idx)
    raw2.save(str(out_path), overwrite=True)
    del raw2, ica
    gc.collect()

    elapsed = time.time() - t0
    return {
        "night": night,
        "n_components": n_comp,
        "n_muscle_ge_thresh": len(muscle_idx),
        "n_muscle_ge_0.3": len(muscle_idx_ge_03),
        "n_argmax_muscle": len(argmax_muscle_idx),
        "max_muscle_prob": max_muscle,
        "muscle_idx": ",".join(map(str, muscle_idx)),
        "elapsed_s": round(elapsed, 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="只处理前 N 夜（调试）")
    ap.add_argument("--threshold", type=float, default=0.5, help="P(muscle) 剔除阈值")
    ap.add_argument("--n-components", type=float, default=0.99,
                    help="保留方差比例（0.95/0.99）或固定成分数（如 64）")
    ap.add_argument("--no-extended", action="store_true", help="关闭 extended infomax")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的输出")
    args = ap.parse_args()

    # 整数成分数（如 64）与方差比例（如 0.99）区分
    n_components = int(args.n_components) if args.n_components >= 1 else args.n_components
    extended = not args.no_extended

    files = list_input()
    if args.limit:
        files = files[:args.limit]
    if not files:
        raise SystemExit(f"未找到输入文件：{IN_DIR}（需先放入 *_eeg.fif）")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"ICA 去肌电 {len(files)} 夜 "
          f"(n_components={n_components}, threshold={args.threshold}, "
          f"extended={extended})...")

    # 汇总表：逐夜追加写，避免长跑中断丢结果
    fields = ["night", "n_components", "n_muscle_ge_thresh", "n_muscle_ge_0.3",
              "n_argmax_muscle", "max_muscle_prob", "muscle_idx", "elapsed_s"]
    write_header = not SUMMARY_CSV.exists()
    with open(SUMMARY_CSV, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if write_header:
            w.writeheader()

        for i, fif in enumerate(files, 1):
            out = OUT_DIR / fif.name
            if out.exists() and not args.force:
                print(f"  [{i}/{len(files)}] 跳过 {fif.name}（已存在，用 --force 覆盖）")
                continue
            print(f"  [{i}/{len(files)}] {fif.name} ...", flush=True)
            try:
                row = process_one(fif, out, args.threshold, n_components, extended,
                                  args.force)
                w.writerow(row)
                f.flush()
                print(f"     成分 {row['n_components']} 个，"
                      f"剔除 P≥{args.threshold} 的 muscle {row['n_muscle_ge_thresh']} 个，"
                      f"P≥0.3 共 {row['n_muscle_ge_0.3']}，argmax=muscle {row['n_argmax_muscle']}，"
                      f"最大 P(muscle)={row['max_muscle_prob']:.3f}，{row['elapsed_s']}s")
            except Exception as e:
                import traceback
                traceback.print_exc()
                gc.collect()

    print(f"\n汇总：{SUMMARY_CSV}")


if __name__ == "__main__":
    main()
