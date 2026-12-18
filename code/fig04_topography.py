# -*- coding: utf-8 -*-
# ============================================================
# 修改记录 2026-11-27
#   原文件: analysis_step2_figures.py
#   改动: 1) 输入数据改为相对路径 ../data（pkl: data/pkl/features_pkl_3）
#         2) 输出图片改为 ../fig
#         3) 数据源由 features_pkl_2(21 keys) 改为 features_pkl_3(41 keys)
# ============================================================
"""
step2: 图1（5x5 平均地形图，两套标签）+ 图2（相关矩阵，两套标签 x 5 类）
=========================================================================
输入:
  heterogeneity_formal/psd/*.npz           (n_epoch, 5, 256) 绝对功率
  analysis_kmeans_topography/epoch_labels_full_kmeans.csv
输出:
  fig1_topography_yasa.png / fig1_topography_kmeans.png
  fig2_sim_yasa.png / fig2_sim_kmeans.png
  fig2_methods_compare.png
  step2_report.txt
"""
from pathlib import Path
import re, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from scipy.stats import pearsonr, spearmanr
import mne

_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent
DATA = _PAPER / "data"
PSD = DATA / "psd"
OUT = _PAPER / "fig"
OUT.mkdir(exist_ok=True)

DPI = 300
MIN_EPOCH = 10          # 每夜每类少于此数 -> 留白
EPS_FRAC = 1e-6
BANDS = ["delta", "theta", "alpha", "sigma", "beta"]
STAGE_NAMES = ["W", "N1", "N2", "N3", "REM"]
N_CH = 256
# EGI-256 最外圈（颈部/面部）电极的 2D 投影半径达 0.146，
# MNE 默认头圈 0.095 会使 59 个电极落在轮廓外；取 0.15 保证全部包住。
HEAD_RADIUS = 0.15

# ── 电极位置 ────────────────────────────────────────────────
CH_NAMES = [f"E{i}" for i in range(1, N_CH + 1)]
montage = mne.channels.make_standard_montage("GSN-HydroCel-256")
info = mne.create_info(CH_NAMES, 100.0, "eeg")
try:
    info.set_montage(montage, on_missing="ignore", match_case=False)
    print(f"[montage] ok, {len(info.ch_names)} channels")
except Exception as e:
    print(f"[montage] set_montage failed: {e}")

# ── psd 文件索引 ───────────────────────────────────────────
psd_files = {}
for f in PSD.glob("*.npz"):
    m = re.search(r"Nathalie-(\d+)", f.name)
    if m:
        psd_files[int(m.group(1))] = f
print(f"[psd] {len(psd_files)} 夜")


def rel_power(P, eps_frac=EPS_FRAC):
    """绝对功率 (n,5,256) -> 逐导相对功率 (n,5,256)，每导 5 band 和=1"""
    s = P.sum(axis=1, keepdims=True)                    # (n,1,256)
    pos = np.where(s > 0, s, np.nan)
    med = np.nanmedian(pos, axis=0, keepdims=True)      # (1,1,256)
    med = np.nan_to_num(med, nan=1.0)
    eps = eps_frac * np.maximum(med, 1e-30)
    den = np.maximum(s, eps)
    rel = P / den
    return np.clip(rel, 0.0, 1.0)


def split_half(rel_epochs, rng, n_rep=20):
    """每夜每类：随机分半 -> 两半均值图的相关（分频带 Pearson 平均）。
    这是该夜该类空间图的测量信度上限。"""
    n = len(rel_epochs)
    if n < 4:
        return np.nan
    rs = []
    for _ in range(n_rep):
        perm = rng.permutation(n)
        h1 = rel_epochs[perm[: n // 2]].mean(axis=0)
        h2 = rel_epochs[perm[n // 2:]].mean(axis=0)
        r = sim_bandwise(h1, h2, "pearson")
        if not np.isnan(r):
            rs.append(r)
    return float(np.nanmean(rs)) if rs else np.nan


def night_means(night, P, lab_row, yasa_row, rng):
    """返回 {(kind,c): ((5,256) mean, count, split_half_r)}"""
    rel = rel_power(P)
    out = {}
    for kind, row in [("yasa", yasa_row), ("kmeans", lab_row)]:
        for c in range(5):
            idx = np.where(row == c)[0]
            if len(idx) >= MIN_EPOCH:
                vec = rel[idx].mean(axis=0)
                out[(kind, c)] = (vec, len(idx), split_half(rel[idx], rng))
    return out


def build_all(labels_csv):
    lab = pd.read_csv(labels_csv)
    lab["night"] = lab["night"].astype(int)
    lab["epoch"] = lab["epoch"].astype(int)

    rng = np.random.RandomState(42)
    per_night = {}     # night -> {"yasa":(n,), "kmeans":(n,), "n": int}
    means = {}         # (night, kind, c) -> (5,256)
    counts = {}
    rel_half = {}      # (night, kind, c) -> split-half r

    for night, f in sorted(psd_files.items()):
        z = np.load(f, mmap_mode="r")
        P = np.asarray(z["power"], dtype=np.float32)
        n = P.shape[0]
        yasa = np.full(n, -1, dtype=int)
        kmeans = np.full(n, -1, dtype=int)

        sub = lab[lab["night"] == night]
        ep = sub["epoch"].values
        ok = (ep >= 0) & (ep < n)
        yasa[ep[ok]] = sub["yasa_label"].values[ok]
        kmeans[ep[ok]] = sub["cluster"].values[ok]

        per_night[night] = dict(n=n, yasa=yasa, kmeans=kmeans)
        m = night_means(night, P, kmeans, yasa, rng)
        for (kind, c), (vec, cnt, rh) in m.items():
            means[(night, kind, c)] = vec.astype(np.float32)
            counts[(night, kind, c)] = cnt
            rel_half[(night, kind, c)] = rh

        if night % 20 == 0:
            print(f"  processed night {night}: n={n}, valid_yasa={(yasa>=0).sum()}, "
                  f"valid_km={(kmeans>=0).sum()}")
    return per_night, means, counts, rel_half


# ── 图1：5x5 地形图 ─────────────────────────────────────────
def fig_topography(means, per_night, kind, order, fname, title):
    fig = plt.figure(figsize=(16, 17.5))
    gs = fig.add_gridspec(6, 5, height_ratios=[1, 1, 1, 1, 1, 0.07],
                          hspace=0.10, wspace=0.04)

    # 每个频带独立色标（该频带、全部 stage 的 99 分位）
    vmaxes = []
    for j in range(5):
        vals = [v[j].ravel() for (n, k, c), v in means.items() if k == kind]
        vmaxes.append(float(np.percentile(np.concatenate(vals), 99)))

    for i, c in enumerate(order):
        for j, band in enumerate(BANDS):
            ax = fig.add_subplot(gs[i, j])
            vecs = [v[j] for (n, k, cc), v in means.items() if k == kind and cc == c]
            if not vecs:
                ax.axis("off")
                continue
            data = np.nanmean(np.stack(vecs), axis=0)
            mne.viz.plot_topomap(
                data, info, axes=ax, show=False, cmap="RdBu_r",
                vlim=(0, vmaxes[j]), contours=0, extrapolate="head",
                sphere=(0, 0, 0, HEAD_RADIUS),
            )
            ax.set_xticks([]); ax.set_yticks([])
            if i == 0:
                ax.set_title(band, fontsize=11, pad=4)
            if j == 0:
                ax.text(-0.30, 0.5, STAGE_NAMES[c] if kind == "yasa" else f"C{c}",
                        transform=ax.transAxes, rotation=90,
                        va="center", ha="center", fontsize=13)

    for j, band in enumerate(BANDS):
        cax = fig.add_subplot(gs[5, j])
        sm = plt.cm.ScalarMappable(norm=Normalize(0, vmaxes[j]), cmap="RdBu_r")
        cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
        cb.set_label(f"{band}: 0–{vmaxes[j]:.2f}", fontsize=9)
        cb.ax.tick_params(labelsize=7)

    fig.suptitle(title, fontsize=14, y=0.945)
    fig.savefig(OUT / fname, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[fig1] {fname}  vmax per band = {[round(v,3) for v in vmaxes]}")


# ── 相似性 ─────────────────────────────────────────────────
def sim_bandwise(a, b, method="pearson"):
    """a,b: (5,256). 分频带计算后取均值。"""
    rs = []
    for j in range(a.shape[0]):
        x, y = a[j], b[j]
        if np.allclose(x, x[0]) or np.allclose(y, y[0]):
            continue
        if method == "pearson":
            r = np.corrcoef(x, y)[0, 1]
        elif method == "spearman":
            r = spearmanr(x, y).statistic
        elif method == "cosine":
            r = np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-12)
        rs.append(r)
    return float(np.nanmean(rs)) if rs else np.nan


def sim_flat(a, b):
    """band-wise 归一后拼 1280 维 Pearson"""
    an = a / (a.mean(axis=1, keepdims=True) + 1e-12)
    bn = b / (b.mean(axis=1, keepdims=True) + 1e-12)
    return float(np.corrcoef(an.ravel(), bn.ravel())[0, 1])


def sim_matrix(means, kind, c, nights, method="pearson"):
    N = len(nights)
    M = np.full((N, N), np.nan)
    for i, ni in enumerate(nights):
        a = means.get((ni, kind, c))
        if a is None:
            continue
        for j in range(i, N):
            b = means.get((nights[j], kind, c))
            if b is None:
                continue
            v = sim_flat(a, b) if method == "flat" else sim_bandwise(a, b, method)
            M[i, j] = M[j, i] = v
    return M


def fig_sim(mats, nights, kind, order, fname, title, method_label, vlim=(0, 1)):
    fig, axes = plt.subplots(1, 5, figsize=(24, 5.2))
    im = None
    for k, c in enumerate(order):
        ax = axes[k]
        M = mats[c]
        im = ax.imshow(M, cmap="RdBu_r", vmin=vlim[0], vmax=vlim[1],
                       interpolation="nearest")
        ax.set_title(f"{STAGE_NAMES[c] if kind=='yasa' else 'C%d' % c}", fontsize=11)
        ax.set_xlabel("night")
        if k == 0:
            ax.set_ylabel("night")
        ticks = list(range(0, len(nights), max(1, len(nights) // 6)))
        ax.set_xticks(ticks)
        ax.set_yticks(ticks)
        ax.set_xticklabels([nights[i] for i in ticks], fontsize=7, rotation=45)
        ax.set_yticklabels([nights[i] for i in ticks], fontsize=7)
    cbar = fig.colorbar(im, ax=axes, shrink=0.8, pad=0.012)
    cbar.set_label(f"{method_label}  ({vlim[0]:g}–{vlim[1]:g})", fontsize=10)
    fig.suptitle(title, fontsize=14, y=1.02)
    fig.savefig(OUT / fname, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[fig2] {fname}")


def main():
    labels_csv = DATA / "epoch_labels_kmeans_k5.csv"
    per_night, means, counts, rel_half = build_all(labels_csv)

    nights_all = sorted(psd_files)
    # 保留同时具备两套标签（各自至少一类达到 MIN_EPOCH）的夜；其余由 NaN 留白
    nights = [n for n in nights_all
              if any((n, "yasa", c) in counts for c in range(5))
              and any((n, "kmeans", c) in counts for c in range(5))]
    print(f"[nights] {len(nights)} 夜参与绘图（psd {len(nights_all)}）")

    # K-means 的簇按匈牙利映射排序，使两套图的列语义对应
    order_km = [1, 3, 0, 4, 2]   # 由 step1 的 mapping 决定，脚本末尾会覆盖
    mp = DATA / "mapping.json"
    if mp.exists():
        mapping = {int(k): int(v) for k, v in json.loads(mp.read_text()).items()}
        order_km = [c for c, _ in sorted(mapping.items(), key=lambda kv: kv[1])]
    order_yasa = list(range(5))

    fig_topography(means, per_night, "yasa", order_yasa,
                   "fig1_topography_yasa.png",
                   "Mean topography per YASA stage (per-channel relative power, 5 bands)")
    fig_topography(means, per_night, "kmeans", order_km,
                   "fig1_topography_kmeans.png",
                   "Mean topography per K-means cluster (per-channel relative power, 5 bands)")

    # 图2：主方法 M1
    for kind, order, nm in [("yasa", order_yasa, "yasa"),
                            ("kmeans", order_km, "kmeans")]:
        mats = {c: sim_matrix(means, kind, c, nights, "pearson") for c in range(5)}
        for c in range(5):
            pd.DataFrame(mats[c], index=nights, columns=nights).to_csv(
                DATA / f"sim_{nm}_C{c}.csv")
        fig_sim(mats, nights, kind, order, f"fig2_sim_{nm}.png",
                f"Cross-night similarity of spatial pattern — {nm.upper()} "
                f"(per-band Pearson, mean over 5 bands)", "Pearson r", vlim=(0, 1))
        fig_sim(mats, nights, kind, order, f"fig2_sim_{nm}_zoom.png",
                f"Cross-night similarity, contrast-enhanced 0.5–1 — {nm.upper()}",
                "Pearson r", vlim=(0.5, 1))

    # 方法对比（补充）：pearson / spearman / cosine / flat
    methods = [("pearson", "Pearson"), ("spearman", "Spearman"),
               ("cosine", "Cosine"), ("flat", "flat-1280 Pearson")]
    for kind, order, nm in [("yasa", order_yasa, "yasa"),
                            ("kmeans", order_km, "kmeans")]:
        fig, axes = plt.subplots(4, 5, figsize=(20, 16))
        for r, (meth, lbl) in enumerate(methods):
            for k, c in enumerate(order):
                M = sim_matrix(means, kind, c, nights, meth)
                ax = axes[r, k]
                im = ax.imshow(M, cmap="RdBu_r", vmin=0, vmax=1,
                               interpolation="nearest")
                if r == 0:
                    ax.set_title(f"{STAGE_NAMES[c] if kind=='yasa' else 'C%d' % c}",
                                 fontsize=10)
                if k == 0:
                    ax.set_ylabel(lbl, fontsize=9)
                ax.set_xticks([]); ax.set_yticks([])
        cbar = fig.colorbar(im, ax=axes, shrink=0.4, pad=0.01)
        cbar.set_label("similarity", fontsize=9)
        fig.suptitle(f"Similarity methods comparison — {nm.upper()}", fontsize=14)
        fig.savefig(OUT / f"fig2_methods_{nm}.png", dpi=DPI,
                    bbox_inches="tight", facecolor="white")
        plt.close(fig)
        print(f"[fig2] fig2_methods_{nm}.png")

    # 一致性：方法之间的矩阵相关
    rows = []
    for kind in ["yasa", "kmeans"]:
        for c in range(5):
            base = sim_matrix(means, kind, c, nights, "pearson")
            for meth in ["spearman", "cosine", "flat"]:
                other = sim_matrix(means, kind, c, nights, meth)
                m = ~np.isnan(base) & ~np.isnan(other)
                rows.append(dict(kind=kind, cluster=c, method=meth,
                                 r_with_pearson=pearsonr(base[m], other[m])[0]))
    pd.DataFrame(rows).to_csv(OUT / "method_agreement.csv", index=False)
    print("[saved] method_agreement.csv")

    # 覆盖度报告
    rep = []
    for kind in ["yasa", "kmeans"]:
        for c in range(5):
            ns = [n for n in nights if (n, kind, c) in counts]
            ep = [counts[(n, kind, c)] for n in ns]
            rh = [rel_half[(n, kind, c)] for n in ns if not np.isnan(rel_half.get((n, kind, c), np.nan))]
            rep.append(dict(kind=kind, cluster=c, n_nights=len(ns),
                            total_epochs=sum(ep),
                            median_epochs=np.median(ep) if ep else 0,
                            median_split_half_r=np.median(rh) if rh else np.nan))
    pd.DataFrame(rep).to_csv(OUT / "coverage.csv", index=False)
    print(pd.DataFrame(rep).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
