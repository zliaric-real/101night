# -*- coding: utf-8 -*-
# ============================================================
# 修改记录 2026-11-27  (源定位分析线)
#   原文件: source_loc_standalone.py
#   改动: 无（纯命令行工具，输入经 --mff 传入；仅补充本注释）
# ============================================================
"""
source_loc_standalone.py — 独立源定位分析 (eLORETA/dSPM/MNE)
============================================================
单文件、零外部依赖（仅 MNE + numpy/scipy），不依赖 feature_101night_analy.py。

流程:
  1. 加载 .mff → 设置 GSN-HydroCel-256 蒙太奇 → 滤波 → average 重参考
  2. 切分为固定长度 epochs
  3. 构建 fsaverage 源空间 + 3层 BEM + 前向解 (一次性)
  4. 噪声协方差 + eLORETA 逆算子 (一次性)
  5. 逐 epoch 逆解 → 源估计
  6. Desikan-Killiany ROI 时间序列 + 6 频带功率
  7. 可视化 (脑地形图可选)

用法:
  python source_loc_standalone.py --mff <path.mff>

Jupyter: 每个 `# %%` 分隔的 cell 可独立运行。
"""

# %% [1] Imports & Config =====================================================
import gc
import time
import argparse
from pathlib import Path
import numpy as np
import scipy.signal

import mne
from mne.minimum_norm import (make_inverse_operator, apply_inverse,
                               write_inverse_operator)

# ── 可调参数 ──
FILTER_LOW  = 0.5    # Hz
FILTER_HIGH = 40.0   # Hz
EPOCH_SEC   = 30.0   # epoch 长度 (秒)
MONTAGE_NAME = 'GSN-HydroCel-256'
SOURCE_SPACING = 'oct6'      # 'oct5'=~1026, 'oct6'=~4098 顶点
INVERSE_METHOD = 'eLORETA'   # 'eLORETA' | 'dSPM' | 'MNE'
DEPTH         = 0.8          # 深度加权
BEM_CONDUCTIVITY = (0.3, 0.006, 0.3)  # scalp, skull, brain
FREQ_BANDS = {
    'delta':   (0.5,  4),
    'theta':   (4,    8),
    'alpha':   (8,   12),
    'sigma':   (12,  16),
    'beta':    (16,  30),
    'gamma':   (30,  40),
}

# %% [2] 加载数据 & 设置蒙太奇 ================================================
def load_and_prepare(mff_path, filter_low=FILTER_LOW, filter_high=FILTER_HIGH):
    """加载 .mff，设置蒙太奇，滤波，average 重参考。

    Returns
    -------
    raw : mne.io.Raw
        预处理后的 Raw 对象 (preload=True, average 参考)
    """
    print(f"\n{'='*60}")
    print(f"[1/6] 加载数据: {Path(mff_path).name}")
    print(f"{'='*60}")

    t0 = time.time()

    # ── 读取原始数据 ──
    raw = mne.io.read_raw_egi(mff_path, preload=True, verbose=False)
    print(f"  通道: {len(raw.ch_names)}, 采样率: {raw.info['sfreq']:.0f} Hz, "
          f"时长: {raw.times[-1]/3600:.2f} h")

    # ── 只保留 EEG 通道 (E1-E256), 剔除 E257+ 参考通道 ──
    eeg_picks = mne.pick_types(raw.info, eeg=True, exclude=[])
    # EGI .mff 中有些通道类型可能是 'misc'，按名称模式筛选
    if len(eeg_picks) < 200:
        eeg_pattern = [ch for ch in raw.ch_names
                       if ch.startswith('E') and ch[1:].isdigit()
                       and 1 <= int(ch[1:]) <= 256]
        eeg_picks = [raw.ch_names.index(ch) for ch in eeg_pattern]
    raw.pick(picks=eeg_picks, verbose=False)
    n_eeg = len(raw.ch_names)
    print(f"  EEG 通道: {n_eeg} (剔除参考)")

    # ── 设置蒙太奇 (GSN-HydroCel-256) ──
    montage = mne.channels.make_standard_montage(MONTAGE_NAME)
    # 蒙太奇通道名格式与 raw 对齐
    raw.set_montage(montage, on_missing='warn', verbose=False)

    # ── 滤波 ──
    raw.filter(filter_low, filter_high, fir_design='firwin',
               verbose=False, n_jobs=1)
    print(f"  滤波: {filter_low}-{filter_high} Hz")

    # ── Cz → average 重参考 ──
    raw.set_eeg_reference('average', projection=False, verbose=False)
    print(f"  重参考: average")

    print(f"  ✓ 加载完成 ({time.time()-t0:.0f}s)")
    return raw


# %% [3] 切分 Epochs ==========================================================
def make_epochs(raw, epoch_sec=EPOCH_SEC):
    """将连续数据切分为等长 epochs。"""
    print(f"\n[2/6] 切分 Epochs ({epoch_sec}s)")

    events = mne.make_fixed_length_events(
        raw, id=1, start=0, duration=epoch_sec, overlap=0)
    epochs = mne.Epochs(raw, events, event_id=1,
                        tmin=0, tmax=epoch_sec,
                        baseline=None, preload=True,
                        reject=None, flat=None,
                        verbose=False)
    # 丢弃 bad epochs (基于 amplitude 的简单拒绝)
    n_before = len(epochs)
    reject_criteria = dict(eeg=200e-6)  # 200 μV
    epochs.drop_bad(reject=reject_criteria, verbose=False)
    print(f"  Epochs: {len(epochs)} x {epoch_sec}s "
          f"(discarded {n_before - len(epochs)} bad segments)")
    return epochs


# %% [4] 源空间 + BEM + 前向解 ================================================
def build_forward_model(raw, spacing=SOURCE_SPACING):
    """构建 fsaverage 源空间、3层BEM、前向解。

    Returns
    -------
    src : mne.SourceSpaces
    bem : mne.BemSolution
    fwd : mne.Forward
        自由方向前向解 (surf_ori=True)
    subjects_dir : str
    """
    print(f"\n[3/6] 构建前向模型 (fsaverage, {spacing})")

    # ── fsaverage ──
    fs_dir = mne.datasets.fetch_fsaverage(verbose=False)
    subjects_dir = str(Path(fs_dir).parent)

    # ── 源空间 ──
    src = mne.setup_source_space(
        'fsaverage', spacing=spacing,
        subjects_dir=subjects_dir, add_dist=False, verbose=False)
    n_src = sum(len(s['vertno']) for s in src)
    print(f"  源空间: ~{n_src} 顶点")

    # ── BEM ──
    model = mne.make_bem_model(
        'fsaverage', ico=4, conductivity=BEM_CONDUCTIVITY,
        subjects_dir=subjects_dir, verbose=False)
    bem = mne.make_bem_solution(model, verbose=False)
    print(f"  BEM: {len(bem['surfs'])} 层 (scalp/skull/brain)")

    # ── 电极 ↔ MRI 对齐 ──
    trans = mne.coreg.estimate_head_mri_t(
        'fsaverage', subjects_dir=subjects_dir, verbose=False)

    # ── 前向解 (自由方向, 表面约束) ──
    fwd = mne.make_forward_solution(
        raw.info, trans=trans, src=src, bem=bem,
        meg=False, eeg=True, mindist=5.0, n_jobs=1, verbose=False)
    fwd = mne.convert_forward_solution(
        fwd, surf_ori=True, force_fixed=False, copy=False, verbose=False)
    print(f"  前向解: {fwd['nsource']} sources × {fwd['nchan']} channels")
    print(f"  ✓ 前向模型完成")

    return src, bem, fwd, subjects_dir


# %% [5] 噪声协方差 + 逆算子 =================================================
def build_inverse_operator(epochs, fwd, method=INVERSE_METHOD, depth=DEPTH):
    """从 epochs 估计噪声协方差，构建逆算子。

    Returns
    -------
    inv_op : mne.minimum_norm.InverseOperator
    noise_cov : mne.Covariance
    """
    print(f"\n[4/6] 噪声协方差 + {method} 逆算子")

    noise_cov = mne.compute_covariance(
        epochs, method='shrunk', tmin=0, tmax=None,
        verbose=False, n_jobs=1)
    print(f"  噪声协方差: {noise_cov['data'].shape} (shrunk)")

    inv_op = make_inverse_operator(
        epochs.info, fwd, noise_cov,
        loose=0.2, depth=depth, verbose=False)
    print(f"  逆算子: {method}, depth={depth}")
    print(f"  ✓ 逆算子完成")

    return inv_op, noise_cov


# %% [6] 逐 Epoch 源定位 + ROI 提取 ==========================================
def run_source_localization(epochs, inv_op, fwd, src, subjects_dir,
                             method=INVERSE_METHOD):
    """对每个 epoch 执行源定位，提取 ROI 时间序列。

    Returns
    -------
    stcs : list of mne.SourceEstimate
        每 epoch 的源估计 (pick_ori='normal' → 标量每顶点)
    roi_ts : list of np.ndarray
        每 epoch shape=(n_rois, n_times) 的 ROI 均值时间序列
    roi_names : list of str
        Desikan-Killiany ROI 名称
    """
    print(f"\n[5/6] 源定位 — 逐 epoch 逆解 ({method})")

    # ── 加载 ROI 标签 (Desikan-Killiany, aparc 68 labels) ──
    labels = mne.read_labels_from_annot(
        'fsaverage', parc='aparc', subjects_dir=subjects_dir, verbose=False)
    roi_names = [l.name for l in labels]
    print(f"  ROI: {len(roi_names)} labels (Desikan-Killiany)")

    stcs = []
    roi_ts_list = []
    t_total = time.time()

    for i, epoch in enumerate(epochs):
        evoked = epoch.average()  # single-epoch "evoked"
        stc = apply_inverse(evoked, inv_op, method=method,
                            pick_ori='normal', verbose=False)
        stcs.append(stc)

        # 提取 ROI 均值时间序列: (n_rois, n_times)
        label_ts = mne.extract_label_time_course(
            stc, labels, src, mode='mean',
            allow_empty=True, verbose=False)
        roi_ts_list.append(label_ts)

        if (i + 1) % 50 == 0 or i == 0:
            elapsed = time.time() - t_total
            print(f"  {i+1}/{len(epochs)} epochs "
                  f"({elapsed:.0f}s, "
                  f"~{elapsed/(i+1)*(len(epochs)-i-1):.0f}s remaining)")

    elapsed = time.time() - t_total
    print(f"  ✓ 源定位完成: {len(stcs)} epochs ({elapsed:.0f}s, "
          f"{elapsed/len(epochs):.1f}s/epoch)")

    return stcs, roi_ts_list, roi_names


# %% [7] 频带功率 =============================================================
def compute_source_band_power(roi_ts_list, roi_names, sfreq,
                               bands=FREQ_BANDS):
    """从 ROI 时间序列计算各频带功率。

    Returns
    -------
    band_power : dict
        {band_name: np.ndarray shape=(n_epochs, n_rois)}
    """
    from scipy.integrate import trapezoid
    print(f"\n[6/6] 计算源空间频带功率")

    n_epochs = len(roi_ts_list)
    n_rois = len(roi_names)
    epoch_samples = roi_ts_list[0].shape[1]  # n_times per epoch

    band_power = {}
    for band_name, (fl, fh) in bands.items():
        band_power[band_name] = np.zeros((n_epochs, n_rois))

    for ep in range(n_epochs):
        ts = roi_ts_list[ep]  # (n_rois, n_times)
        freqs, psd = scipy.signal.welch(
            ts, fs=sfreq, nperseg=min(256, epoch_samples),
            axis=-1)
        for band_name, (fl, fh) in bands.items():
            bm = (freqs >= fl) & (freqs <= fh)
            band_power[band_name][ep] = trapezoid(
                psd[:, bm], freqs[bm], axis=-1)

    for bn, bp in band_power.items():
        print(f"  {bn:>6s}: mean={bp.mean():.2e}, "
              f"shape={bp.shape}")

    return band_power


# %% [8] 结果汇总 =============================================================
def aggregate_results(stcs, roi_names, roi_ts_list, band_power,
                       epochs_info, method=INVERSE_METHOD):
    """汇总为一个结构化的 dict，方便保存和分析。"""
    return {
        'method': method,
        'n_epochs': len(stcs),
        'n_rois': len(roi_names),
        'roi_names': roi_names,
        'sfreq': epochs_info['sfreq'],
        'epoch_sec': epochs_info.get('epoch_sec', EPOCH_SEC),
        'source_stc': stcs,                # list of SourceEstimate
        'roi_time_series': roi_ts_list,    # list of (n_rois, n_times)
        'band_power': band_power,          # {band: (n_epochs, n_rois)}
        'freq_bands': dict(FREQ_BANDS),
    }


# %% [9] 可视化 ===============================================================
def plot_source_results(results, night_name=''):
    """快速可视化：频带功率总结 + ROI 热图 + 左/右半球对比。

    纯 matplotlib，无 3D 后端依赖。
    """
    import matplotlib
    matplotlib.use('Agg')  # 非交互后端，兼容无显示器环境
    import matplotlib.pyplot as plt

    band_power = results['band_power']
    roi_names = results['roi_names']
    method = results['method']
    n_epochs = results['n_epochs']

    band_names = list(band_power.keys())
    n_bands = len(band_names)
    n_rois = len(roi_names)

    # ── 构建 ROI 排序：按左右半球分组 ──
    lh_idx = [i for i, n in enumerate(roi_names) if n.startswith('lh')]
    rh_idx = [i for i, n in enumerate(roi_names) if n.startswith('rh')]
    sorted_idx = lh_idx + rh_idx
    sorted_roi_names = [roi_names[i] for i in sorted_idx]

    # ── 平均频带功率矩阵 (n_rois, n_bands) ──
    bp_matrix = np.column_stack([
        band_power[bn].mean(axis=0) for bn in band_names
    ])
    bp_sorted = bp_matrix[sorted_idx]  # sort by hemisphere
    bp_log = np.log10(np.maximum(bp_sorted, 1e-14))

    fig = plt.figure(figsize=(16, 9))
    fig.suptitle(f'Source Localization — {night_name}  '
                 f'({method}, {n_epochs} epochs, {n_rois} ROIs)',
                 fontsize=14, fontweight='bold')

    # ── Top Left: 频带平均功率 (bar chart) ──
    ax1 = fig.add_subplot(2, 3, 1)
    mean_per_band = [band_power[bn].mean() for bn in band_names]
    colors = plt.cm.viridis(np.linspace(0.1, 0.9, n_bands))
    ax1.bar(range(n_bands), mean_per_band, color=colors, edgecolor='white')
    ax1.set_xticks(range(n_bands))
    ax1.set_xticklabels(band_names, rotation=45)
    ax1.set_ylabel('Mean Band Power')
    ax1.set_title('Global Band Power')
    ax1.grid(axis='y', alpha=0.3)

    # ── Top Center: 每 epoch 总功率分布 ──
    ax2 = fig.add_subplot(2, 3, 2)
    total_per_epoch = np.zeros(n_epochs)
    for bn in band_names:
        total_per_epoch += band_power[bn].sum(axis=1)
    ax2.plot(range(n_epochs), total_per_epoch, 'k-', alpha=0.6, linewidth=0.5)
    # rolling mean
    win = max(10, n_epochs // 20)
    if n_epochs > win:
        kernel = np.ones(win) / win
        smoothed = np.convolve(total_per_epoch, kernel, mode='valid')
        ax2.plot(range(win-1, n_epochs), smoothed, 'r-', linewidth=2,
                 label=f'{win}-epoch moving avg')
    ax2.set_xlabel('Epoch #')
    ax2.set_ylabel('Total power')
    ax2.set_title('Total Power Over Time')
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.3)

    # ── Top Right: 左右半球功率对比 ──
    ax3 = fig.add_subplot(2, 3, 3)
    lh_mean = bp_matrix[lh_idx].sum(axis=0) if lh_idx else np.zeros(n_bands)
    rh_mean = bp_matrix[rh_idx].sum(axis=0) if rh_idx else np.zeros(n_bands)
    x = np.arange(n_bands)
    w = 0.35
    ax3.bar(x - w/2, lh_mean, w, label='Left', color='steelblue', edgecolor='white')
    ax3.bar(x + w/2, rh_mean, w, label='Right', color='coral', edgecolor='white')
    ax3.set_xticks(x)
    ax3.set_xticklabels(band_names, rotation=45)
    ax3.set_ylabel('Total Power')
    ax3.set_title('Left vs Right Hemisphere')
    ax3.legend(fontsize=8)
    ax3.grid(axis='y', alpha=0.3)

    # ── Bottom (spans full width): ROI × Band 热图 ──
    ax4 = fig.add_subplot(2, 1, 2)
    im = ax4.imshow(bp_log.T, aspect='auto', cmap='inferno',
                    interpolation='nearest')
    ax4.set_yticks(range(n_bands))
    ax4.set_yticklabels(band_names)
    ax4.set_title('Log10 Mean Band Power per ROI (sorted: L→R hemisphere)')
    ax4.set_xlabel('ROI')
    # 标注半球分界
    if lh_idx and rh_idx:
        ax4.axvline(x=len(lh_idx)-0.5, color='cyan', linestyle='--',
                    linewidth=1.5, label='LH | RH')
        ax4.legend(fontsize=8, loc='upper right')
    # 每 10 个 ROI 显示一个标签
    tick_pos = range(0, n_rois, max(1, n_rois // 15))
    ax4.set_xticks(tick_pos)
    ax4.set_xticklabels([sorted_roi_names[i].replace('lh_','L_').replace('rh_','R_')[:8]
                         for i in tick_pos], rotation=90, fontsize=6)
    plt.colorbar(im, ax=ax4, label='log10 power', shrink=0.8)

    plt.tight_layout()
    return fig


# %% [10] 主流程 ==============================================================
def run_source_loc(mff_path, epoch_sec=EPOCH_SEC,
                    method=INVERSE_METHOD, spacing=SOURCE_SPACING,
                    filter_low=FILTER_LOW, filter_high=FILTER_HIGH):
    """一键源定位：加载 → epochs → 前向 → 逆解 → 频带功率。

    Returns
    -------
    dict with keys: method, n_epochs, n_rois, roi_names,
                    source_stc, roi_time_series, band_power, freq_bands
    """
    t_start = time.time()

    # [1] 加载 & 预处理
    raw = load_and_prepare(mff_path, filter_low, filter_high)

    # [2] 切分 epochs
    epochs = make_epochs(raw, epoch_sec)

    # [3] 前向模型
    src, bem, fwd, subjects_dir = build_forward_model(raw, spacing)

    # [4] 逆算子
    inv_op, noise_cov = build_inverse_operator(epochs, fwd, method)

    # [5] 源定位
    stcs, roi_ts_list, roi_names = run_source_localization(
        epochs, inv_op, fwd, src, subjects_dir, method)

    # [6] 频带功率
    band_power = compute_source_band_power(
        roi_ts_list, roi_names, int(raw.info['sfreq']))

    # ── 汇总 ──
    results = aggregate_results(
        stcs, roi_names, roi_ts_list, band_power,
        epochs_info={'sfreq': raw.info['sfreq'], 'epoch_sec': epoch_sec},
        method=method)

    # ── 清理 ──
    del raw, epochs, src, bem, fwd, inv_op, noise_cov
    gc.collect()

    elapsed = (time.time() - t_start) / 60
    print(f"\n{'='*60}")
    print(f"✓ 源定位完成 ({elapsed:.1f} min)")
    print(f"  Epochs: {results['n_epochs']} × {epoch_sec}s")
    print(f"  ROIs:   {results['n_rois']} (Desikan-Killiany)")
    print(f"  Bands:  {list(results['band_power'].keys())}")
    print(f"{'='*60}")

    return results


# %% [11] 命令行入口 ==========================================================
def main():
    parser = argparse.ArgumentParser(
        description='独立源定位分析 (eLORETA/dSPM/MNE)')
    parser.add_argument('--mff', required=True,
                        help='.mff 文件路径')
    parser.add_argument('--method', default=INVERSE_METHOD,
                        choices=['eLORETA', 'dSPM', 'MNE'])
    parser.add_argument('--epoch-sec', type=float, default=EPOCH_SEC,
                        help=f'epoch 长度 (秒, 默认 {EPOCH_SEC})')
    parser.add_argument('--spacing', default=SOURCE_SPACING,
                        choices=['oct5', 'oct6'],
                        help='源空间间距 (oct5=~1026, oct6=~4098)')
    parser.add_argument('--filter-low', type=float, default=FILTER_LOW)
    parser.add_argument('--filter-high', type=float, default=FILTER_HIGH)
    parser.add_argument('--output', default=None,
                        help='输出 .npz 路径 (可选)')
    parser.add_argument('--no-plot', action='store_true',
                        help='跳过可视化')
    args = parser.parse_args()

    mff_path = Path(args.mff)
    if not mff_path.exists():
        print(f"✗ .mff 不存在: {mff_path}")
        return 1
    night_name = mff_path.name.replace('.mff', '')

    results = run_source_loc(
        str(mff_path),
        epoch_sec=args.epoch_sec,
        method=args.method,
        spacing=args.spacing,
        filter_low=args.filter_low,
        filter_high=args.filter_high,
    )

    # 保存结果
    save_keys = {k: v for k, v in results.items()
                 if k != 'source_stc'}
    out_path = args.output or f'source_loc_{night_name}_{args.method}.npz'
    np.savez_compressed(out_path, **{
        k: v for k, v in save_keys.items()
        if isinstance(v, (np.ndarray, list, dict, str, int, float))
    }, allow_pickle=True)
    print(f"\n✓ 结果已保存: {out_path}")

    # 可视化
    if not args.no_plot and len(results['source_stc']) > 0:
        try:
            fig = plot_source_results(results, night_name)
            fig_path = f'source_loc_{night_name}_{args.method}.png'
            fig.savefig(fig_path, dpi=150, bbox_inches='tight')
            print(f"✓ 图片已保存: {fig_path}")
        except Exception as e:
            print(f"⚠ 可视化跳过: {e}")

    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())
