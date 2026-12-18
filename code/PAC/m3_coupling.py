# ============================================================
# 修改记录 2026-11-27
#   原文件: m3_coupling.py（模块 M3）
#   改动: 工作目录默认值 -> ../data/source_work（环境变量 HET_DIR 可覆盖）
#         路径基准改为 _PAPER = code/PAC 的上两级
#   说明: 输入为 preprocessed/*_eeg.fif，该数据不在 data 中（约 2 GB/夜）
# ============================================================
"""
模块 M3：慢波-纺锤波耦合 (Phase-Amplitude Coupling, PAC)
================================================
计算慢波(delta 0.5-4Hz)相位 与 纺锤波(sigma 12-16Hz)幅度 的耦合强度。
度量: Tort 调制指数 MI = (log(N) - H) / log(N)
      H = -sum P(j) log P(j)，P(j) = 第 j 个相位 bin 的平均幅度 / 总平均幅度

逐 30s epoch 计算 MI，再对 epoch 取中位数 -> 每通道一个耦合值。

输出: heterogeneity/coupling/{night}_pac.npz
  - mi_delta_sigma: (256,) 每通道 PA 耦合强度
  - ch_names

特征对应: 特征3 慢波-纺锤波耦合
"""
import sys, gc, os, time, re
from pathlib import Path
import numpy as np
import mne
from scipy.signal import butter, filtfilt, hilbert

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent          # code/PAC -> paper
OUTPUT_DIR = Path(os.environ.get(
    "HET_DIR", str(_PAPER / "data" / "source_work")))
CACHE_DIR = OUTPUT_DIR / "preprocessed"
PAC_DIR = OUTPUT_DIR / "coupling"
PAC_DIR.mkdir(parents=True, exist_ok=True)

SFREQ = 100
EPOCH_SEC = 30
N_BINS = 18            # 相位 bin 数 (Tort 标准)
CHUNK_CH = 32          # 每次处理的通道数 (控制内存)


def list_cache_files():
    return sorted(f for f in CACHE_DIR.glob("*_eeg.fif") if not re.search(r'-\d+\.fif$', f.name))


def mod_index(phase, amp, n_bins=N_BINS):
    """Tort 调制指数 (对单通道单段)"""
    bins = np.linspace(-np.pi, np.pi, n_bins + 1)
    idx = np.digitize(phase, bins) - 1
    idx = np.clip(idx, 0, n_bins - 1)
    mean_amp = np.zeros(n_bins)
    for j in range(n_bins):
        m = idx == j
        mean_amp[j] = amp[m].mean() if m.any() else 0.0
    total = mean_amp.sum()
    if total <= 0:
        return 0.0
    P = mean_amp / total
    P = P[P > 0]
    H = -np.sum(P * np.log(P))
    return float((np.log(n_bins) - H) / np.log(n_bins))


def process_night(cache_path):
    # preload=False: 从磁盘分块读, 避免一次性载入 256ch 全夜 (6.5GB)
    raw = mne.io.read_raw_fif(str(cache_path), preload=False, verbose=False)
    sf = raw.info['sfreq']
    ch_names = list(raw.ch_names)
    n_ch = len(ch_names)
    n_total = raw.n_times
    ep_len = int(EPOCH_SEC * sf)
    n_ep = n_total // ep_len
    n_use = n_ep * ep_len

    # 滤波器 (delta 相位, sigma 幅度)
    nyq = sf / 2
    b_d, a_d = butter(4, [0.5 / nyq, 4 / nyq], btype='band')
    b_s, a_s = butter(4, [12 / nyq, 16 / nyq], btype='band')

    mi = np.zeros(n_ch, dtype=np.float32)
    t0 = time.time()

    for start in range(0, n_ch, CHUNK_CH):
        end = min(start + CHUNK_CH, n_ch)
        # 只读该块的通道 (preload=False -> 按需从磁盘读)
        seg = raw.get_data(picks=list(range(start, end)), start=0, stop=n_use)
        seg = (seg * 1e6).astype(np.float64)      # uV
        d_f = filtfilt(b_d, a_d, seg, axis=1)
        s_f = filtfilt(b_s, a_s, seg, axis=1)
        ph = np.angle(hilbert(d_f, axis=1))
        am = np.abs(hilbert(s_f, axis=1))
        del d_f, s_f, seg

        nc = end - start
        ph_e = ph.reshape(nc, n_ep, ep_len)
        am_e = am.reshape(nc, n_ep, ep_len)
        mi_chunk = np.zeros(nc, dtype=np.float32)
        for c in range(nc):
            vals = [mod_index(ph_e[c, e], am_e[c, e]) for e in range(n_ep)]
            mi_chunk[c] = np.median(vals)
        mi[start:end] = mi_chunk
        del ph, am, ph_e, am_e
        gc.collect()
        print(f"    通道 {end}/{n_ch} ({time.time()-t0:.0f}s)", flush=True)

    del raw; gc.collect()
    return {'mi_delta_sigma': mi, 'ch_names': np.array(ch_names)}


def main():
    cache_files = list_cache_files()
    print(f"计算 {len(cache_files)} 晚的 PAC 耦合...")
    for i, cf in enumerate(cache_files, 1):
        night = cf.name.replace('_eeg.fif', '')
        out_path = PAC_DIR / f"{night}_pac.npz"
        if out_path.exists():
            print(f"  [{i}/{len(cache_files)}] 跳过 {night}")
            continue
        t0 = time.time()
        print(f"  [{i}/{len(cache_files)}] {night} ...")
        try:
            res = process_night(cf)
            np.savez_compressed(out_path, **res)
            print(f"    ✅ MI 中位={np.median(res['mi_delta_sigma']):.4f} ({time.time()-t0:.0f}s)")
        except Exception as e:
            import traceback; traceback.print_exc()
            gc.collect()


if __name__ == '__main__':
    main()
