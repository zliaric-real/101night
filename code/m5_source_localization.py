# ============================================================
# 修改记录 2026-11-27  (源定位分析线)
#   原文件: m5_source_localization.py
#   改动: 工作目录默认值改为相对 ../data/source_work（可用环境变量 HET_DIR 覆盖）
#         该目录需含 preprocessed/*_eeg.fif；原始预处理数据不在 data 中（约 2 GB/夜）
# ============================================================
"""
模块 M5：源定位特征（fsaverage + eLORETA/dSPM，ROI 频带功率）
================================================
改编自用户已验证的源定位代码。适配:
  - 逐晚处理, 输出每夜的 ROI×频带 源功率 (供跨晚异质性分析)
  - 绕开睡眠分期 (不分期聚合)

流程:
  cache(100Hz,Cz ref) → average重参考 → 30s epochs
  → fsaverage源空间 + 3层BEM + 前向解 (只算一次, 存盘复用)
  → 噪声协方差 + 逆算子 → 逐epoch逆解 → ROI(DK)时间序列
  → Welch频带功率 (绝对+相对) → 跨epoch中位数 → (n_roi, n_bands)

输出: heterogeneity/source/{night}_src.npz
  - roi_rel: (n_roi, n_bands) 相对源功率中位数
  - roi_abs: (n_roi, n_bands) 绝对源功率中位数
  - roi_per_epoch_rel: (n_used_epoch, n_roi, n_bands)
  - roi_names, band_names, n_epoch_used

特征对应: 特征6 慢波源定位(delta), 特征7 纺锤波源定位(sigma),
          特征8 源分布稳定性(逐晚源分布向量)

用法: python m5_source_localization.py [--limit N] [--method dSPM|eLORETA] [--stride K]
"""
import os, gc, time, sys, re
from pathlib import Path
import numpy as np
import scipy.signal
import mne
from mne.minimum_norm import make_inverse_operator, apply_inverse_epochs

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
OUTPUT_DIR = Path(os.environ.get(
    "HET_DIR", str(_PAPER / "data" / "source_work")))
CACHE_DIR = OUTPUT_DIR / "preprocessed"
SRC_DIR = OUTPUT_DIR / "source"
SRC_DIR.mkdir(parents=True, exist_ok=True)
FWD_FILE = OUTPUT_DIR / "forward_fsaverage.fif"

EPOCH_SEC = 30.0
SPACING = 'oct5'
BEM_CONDUCTIVITY = (0.3, 0.006, 0.3)
FILTER_LOW, FILTER_HIGH = 0.5, 40.0
DEPTH = 0.8
FREQ_BANDS = {'delta': (0.5, 4), 'theta': (4, 8), 'alpha': (8, 12),
              'sigma': (12, 16), 'beta': (16, 30)}


def list_cache_files():
    return sorted(f for f in CACHE_DIR.glob("*_eeg.fif") if not re.search(r'-\d+\.fif$', f.name))


def build_forward_once(raw_for_info):
    """构建 fsaverage 前向解 (全晚共用), 存盘复用"""
    if FWD_FILE.exists():
        print(f"  [前向解] 读取缓存 {FWD_FILE.name}")
        return mne.read_forward_solution(str(FWD_FILE), verbose=False)

    print(f"  [前向解] 构建中 (fsaverage, {SPACING})...")
    fs_dir = mne.datasets.fetch_fsaverage(verbose=False)
    subjects_dir = str(Path(fs_dir).parent)
    src = mne.setup_source_space('fsaverage', spacing=SPACING,
                                 subjects_dir=subjects_dir, add_dist=False, verbose=False)
    bem_sol = os.path.join(fs_dir, 'bem', 'fsaverage-5120-5120-5120-bem-sol.fif')
    bem = mne.read_bem_solution(bem_sol, verbose=False)
    trans = mne.coreg.estimate_head_mri_t('fsaverage', subjects_dir=subjects_dir, verbose=False)
    fwd = mne.make_forward_solution(raw_for_info, trans=trans, src=src, bem=bem,
                                    meg=False, eeg=True, mindist=5.0, n_jobs=1, verbose=False)
    fwd = mne.convert_forward_solution(fwd, surf_ori=True, force_fixed=False,
                                       copy=False, verbose=False)
    fwd.save(str(FWD_FILE), overwrite=True)
    print(f"  [前向解] 完成并保存: {fwd['nsource']} sources")
    return fwd


def get_labels(subjects_dir):
    labels = mne.read_labels_from_annot('fsaverage', parc='aparc',
                                        subjects_dir=subjects_dir, verbose=False)
    return [l for l in labels if not l.name.startswith('unknown')]


def process_night(cache_path, fwd, labels, src, subjects_dir,
                  method='dSPM', stride=1, welch_sec=4.0):
    raw = mne.io.read_raw_fif(str(cache_path), preload=True, verbose=False)
    # MNE EEG 逆解必须带 average reference 投影器 (projection=True, 不 apply)
    raw.set_eeg_reference('average', projection=True, verbose=False)
    # 注意: 必须先滤波再降 float32 (MNE filter 只接受 float64)
    raw.filter(FILTER_LOW, FILTER_HIGH, fir_design='firwin', verbose=False)
    raw._data = raw._data.astype(np.float32)   # 滤波后降 float32 省 epoching 内存

    events = mne.make_fixed_length_events(raw, id=1, duration=EPOCH_SEC)
    epochs = mne.Epochs(raw, events, event_id=1, tmin=0.0,
                        tmax=EPOCH_SEC - 1.0 / raw.info['sfreq'],
                        baseline=None, preload=True, verbose=False)
    del raw; gc.collect()
    epochs = epochs[::stride]     # 降采样 epoch 数加速
    print(f"    epochs: {len(epochs)} (stride={stride})")

    noise_cov = mne.make_ad_hoc_cov(epochs.info, verbose=False)
    inv = make_inverse_operator(epochs.info, fwd, noise_cov,
                                loose=0.2, depth=DEPTH, verbose=False)

    sfreq = epochs.info['sfreq']
    n_times = len(epochs.times)
    nperseg = int(min(welch_sec * sfreq, n_times))
    freqs = scipy.signal.welch(np.zeros((1, n_times)), fs=sfreq, nperseg=nperseg)[0]
    band_names = list(FREQ_BANDS.keys())
    band_masks = {b: (freqs >= fl) & (freqs <= fh) for b, (fl, fh) in FREQ_BANDS.items()}
    total_mask = (freqs >= FILTER_LOW) & (freqs <= FILTER_HIGH)

    n_roi = len(labels)
    n_ep = len(epochs)
    per_ep_abs = np.zeros((n_ep, n_roi, len(band_names)), dtype=np.float32)
    per_ep_rel = np.zeros((n_ep, n_roi, len(band_names)), dtype=np.float32)

    gen = apply_inverse_epochs(epochs, inv, lambda2=1.0 / (2 ** 2),
                               method=method, pick_ori='normal',
                               return_generator=True, verbose=False)
    t0 = time.time()
    for i, stc in enumerate(gen):
        ts = mne.extract_label_time_course(stc, labels, src, mode='mean_flip',
                                           allow_empty=True, verbose=False)
        del stc
        _, psd = scipy.signal.welch(ts, fs=sfreq, nperseg=nperseg, axis=-1)
        tot = np.trapz(psd[:, total_mask], freqs[total_mask], axis=-1)
        for j, b in enumerate(band_names):
            m = band_masks[b]
            p = np.trapz(psd[:, m], freqs[m], axis=-1)
            per_ep_abs[i, :, j] = p
            per_ep_rel[i, :, j] = p / (tot + 1e-30)
        del psd, ts
        if (i + 1) % 20 == 0:
            el = time.time() - t0
            print(f"      {i+1}/{n_ep} ({el:.0f}s, eta {el/(i+1)*(n_ep-i-1)/60:.1f}min)", flush=True)

    del inv, epochs; gc.collect()

    roi_names = np.array([l.name for l in labels])
    roi_rel = np.nanmedian(per_ep_rel, axis=0)
    roi_abs = np.nanmedian(per_ep_abs, axis=0)
    return {'roi_rel': roi_rel, 'roi_abs': roi_abs,
            'roi_per_epoch_rel': per_ep_rel.astype(np.float32),
            'roi_names': roi_names, 'band_names': np.array(band_names),
            'n_epoch_used': n_ep}


def main():
    cache_files = list_cache_files()
    limit = None
    method = 'dSPM'
    stride = 1
    if '--limit' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--limit') + 1])
    if '--method' in sys.argv:
        method = sys.argv[sys.argv.index('--method') + 1]
    if '--stride' in sys.argv:
        stride = int(sys.argv[sys.argv.index('--stride') + 1])
    cache_files = cache_files[:limit] if limit else cache_files
    print(f"源定位 {len(cache_files)} 晚 (method={method}, stride={stride})...")

    # 前向解 (只算一次) — 必须带 average reference 投影器, 与逆解一致
    probe = mne.io.read_raw_fif(str(cache_files[0]), preload=False, verbose=False)
    probe.set_eeg_reference('average', projection=True, verbose=False)
    fwd = build_forward_once(probe.info)
    del probe; gc.collect()
    fs_dir = mne.datasets.fetch_fsaverage(verbose=False)
    subjects_dir = str(Path(fs_dir).parent)
    src = mne.setup_source_space('fsaverage', spacing=SPACING,
                                 subjects_dir=subjects_dir, add_dist=False, verbose=False)
    labels = get_labels(subjects_dir)
    print(f"  ROI: {len(labels)} (DK)")

    for i, cf in enumerate(cache_files, 1):
        night = cf.name.replace('_eeg.fif', '')
        out_path = SRC_DIR / f"{night}_src.npz"
        if out_path.exists():
            print(f"  [{i}/{len(cache_files)}] 跳过 {night}")
            continue
        t0 = time.time()
        print(f"  [{i}/{len(cache_files)}] {night} ...")
        # 内存守卫: M5 峰值 ~16GB (float64 raw + epochs), 不足则跳过
        from memguard import require_memory, free_gb
        if not require_memory(min_gb=14.0, label=night):
            print(f"    ⚠ 内存不足({free_gb():.1f}GB < 14GB), 跳过 {night}")
            continue
        try:
            res = process_night(cf, fwd, labels, src, subjects_dir, method, stride)
            np.savez_compressed(out_path, **res)
            print(f"    ✅ ({time.time()-t0:.0f}s)")
        except Exception as e:
            import traceback; traceback.print_exc()
            gc.collect()


if __name__ == '__main__':
    main()
