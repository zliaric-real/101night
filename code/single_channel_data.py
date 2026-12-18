# ============================================================
# 修改记录 2026-11-27
#   原文件: single_channel_data.py
#   改动: 1) ROOT 改为相对本文件位置，新增 DATA
#         2) PKL_DIR 由 features_pkl_2 改为 ../data/pkl/features_pkl_3
# ============================================================
#!/usr/bin/env python
# coding: utf-8
"""
单通道数据加载 (共享模块)
================================================================
把 features_pkl_2 的加载/拼接/裁剪逻辑集中一处, 供可视化脚本复用。

关键事实 (已实地核对全部 90 个 pkl):
  * stage 原始标签为 WAKE / N1 / N2 / N3 / REM  (不是 'R')
  * feature_waves 为 (1, n_epoch*10) 的 int64, 每 30s epoch 对应 10 个
    3s 窗 (SSSM step=300 @100Hz)
  * SSSM 类别顺序来自 sssm.py L35-36:
      0=Spindle(SS) 1=K-complex(KC) 2=Slow wave(SW) 3=Sawtooth(SAW)
      4=Vertex Sharp(VSW) 5=Background(BG) 6=Arousal(AR)
  * recording_date['datetime'] 是 tz-aware UTC, 需 tz_localize(None)
  * 多段夜晚: N27(a,b,c) N34(a,b) N95(a,b), 按时间戳拼接, 间隙填 Wake
"""
from __future__ import annotations

import pickle
import re
from pathlib import Path

import numpy as np
import pandas as pd

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
ROOT = _PAPER
DATA = _PAPER / "data"
PKL_DIR = DATA / "pkl" / "features_pkl_3"

EPOCH_SEC = 30
WINDOWS_PER_EPOCH = 10          # 30s / 3s

STAGE_ORDER = ["W", "N1", "N2", "N3", "R"]
STAGE_FULL = {"W": "Wake", "N1": "N1", "N2": "N2", "N3": "N3", "R": "REM"}
STAGE_COLORS = {"W": "#fc8d62", "N1": "#66c2a5", "N2": "#8da0cb",
                "N3": "#a6d854", "R": "#e78ac3"}

WAVE_LABELS = {0: "Spindle", 1: "K-complex", 2: "Slow wave",
               3: "Sawtooth", 4: "Vertex Sharp", 5: "Background", 6: "Arousal"}
WAVES_PLOT = ["Spindle", "Slow wave", "K-complex", "Sawtooth", "Vertex Sharp", "Arousal"]
WAVE_COLORS = {"Spindle": "#377eb8", "Slow wave": "#4daf4a", "K-complex": "#984ea3",
               "Sawtooth": "#ff7f00", "Vertex Sharp": "#a65628", "Arousal": "#f781bf"}

_STAGE_MAP = {"WAKE": "W", "W": "W", "N1": "N1", "N2": "N2", "N3": "N3", "REM": "R", "R": "R"}


def find_sleep_onset(stages, min_nonwake: int = 6) -> int:
    """第一个连续 min_nonwake 个非 Wake epoch 的起点 (否则 0)"""
    for i in range(max(0, len(stages) - min_nonwake + 1)):
        if all(s != "W" for s in stages[i:i + min_nonwake]):
            return i
    return 0


def load_nights(pkl_dir: Path = PKL_DIR, verbose: bool = True):
    """读取全部夜晚 -> (df, night_data)

    df          : 每夜一行 (含各阶段占比/epoch 数、各特征波计数、真实日期)
    night_data  : {night: {'stages': np.ndarray[str], 以及 df 的同名字段}}
    """
    night_files: dict[int, list[dict]] = {}
    for pkl_path in sorted(pkl_dir.glob("features_night*.pkl")):
        m = re.search(r"night(\d+)(?:_([a-z]))?\.pkl$", pkl_path.name)
        if not m:
            continue
        night, suffix = int(m.group(1)), (m.group(2) or "")
        with open(pkl_path, "rb") as fh:
            feats = pickle.load(fh)

        dt = pd.Timestamp(feats["recording_date"]["datetime"]).tz_localize(None)
        raw = [str(s).upper() for s in feats["sleep_stages"]["stages"].values]
        unknown = sorted(set(raw) - set(_STAGE_MAP))
        if unknown:
            raise ValueError(f"{pkl_path.name}: 未知 stage 标签 {unknown}")
        night_files.setdefault(night, []).append({
            "suffix": suffix, "datetime": dt,
            "stages": [_STAGE_MAP[s] for s in raw],
            "waves": np.asarray(feats["feature_waves"]).ravel().astype(np.int8),
            "n_epochs": len(raw),
        })
        del feats

    night_data: dict[int, dict] = {}
    for night, files in night_files.items():
        files.sort(key=lambda x: x["datetime"])
        ms, mw, prev_end = [], [], None
        for f in files:
            if prev_end is not None:
                gap = (f["datetime"] - prev_end).total_seconds()
                if gap > 0:
                    gap_ep = int(np.ceil(gap / EPOCH_SEC))
                    ms.extend(["W"] * gap_ep)
                    mw.append(np.full(gap_ep * WINDOWS_PER_EPOCH, 5, dtype=np.int8))  # 5=Background
            ms.extend(f["stages"])
            mw.append(f["waves"])
            prev_end = f["datetime"] + pd.Timedelta(seconds=f["n_epochs"] * EPOCH_SEC)

        ms_arr = np.array(ms)
        mw_arr = np.concatenate(mw) if mw else np.array([], dtype=np.int8)
        onset = find_sleep_onset(ms_arr)
        stages = ms_arr[onset:]
        n_ep = len(stages)
        lo = onset * WINDOWS_PER_EPOCH
        waves_ep = mw_arr[lo: lo + n_ep * WINDOWS_PER_EPOCH]
        if waves_ep.size < n_ep * WINDOWS_PER_EPOCH:      # 容错对齐
            waves_ep = mw_arr[lo:]

        sleep_ep = max(1, int(np.sum(stages != "W")))
        rec = {
            "night": night, "date": files[0]["datetime"].normalize(),
            "n_segments": len(files), "onset_epoch": onset,
            "total_epochs": n_ep, "sleep_epochs": sleep_ep,
            "total_hours": n_ep * EPOCH_SEC / 3600,
            "sleep_hours": sleep_ep * EPOCH_SEC / 3600,
            "efficiency": sleep_ep / n_ep * 100,
        }
        for s in STAGE_ORDER:
            rec[f"{s}_epochs"] = int(np.sum(stages == s))
            rec[f"{s}_pct"] = float(np.mean(stages == s) * 100)
        for cid, lab in WAVE_LABELS.items():
            rec[f"wave_{lab}"] = int(np.sum(waves_ep == cid))
        night_data[night] = {"stages": stages, **rec}

    df = pd.DataFrame(night_data.values()).sort_values("date").reset_index(drop=True)
    df["night_index"] = np.arange(1, len(df) + 1)
    df["month"] = df["date"].dt.month
    df["t_days"] = (df["date"] - df["date"].iloc[0]).dt.days.astype(float)

    if verbose:
        multi = ", ".join(f"N{k}({len(v)})" for k, v in sorted(night_files.items()) if len(v) > 1)
        print(f"  {len(df)} 晚 / {sum(len(v) for v in night_files.values())} 分段"
              + (f" (多段: {multi})" if multi else ""))
        print(f"  {df['date'].min().date()} ~ {df['date'].max().date()} "
              f"(跨度 {int(df['t_days'].max())} 天)")
        print(f"  阶段占比: " + ", ".join(f"{s}={df[f'{s}_pct'].mean():.1f}%" for s in STAGE_ORDER))
    return df, night_data
