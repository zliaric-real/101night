# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 9.2：K-means(k=5) 的 t-SNE 可视化
# ------------------------------------------------------------
# 正文对应：Results §3.5（聚类结构的可视化）
#
# 数据来源与口径（与 notebook kmeans_k5_pipeline.ipynb 一致）：
#   1) 从 data/pkl/features_pkl_3/*.pkl 重建多域特征矩阵
#   2) 六步预处理：清洗 -> 对数 -> 去零方差 -> 去高相关
#      -> 分期判别性筛选 -> 分组标准化 + L2
#   3) t-SNE（5000 个随机 epoch，固定种子）二维投影
#   4) 颜色分别按 YASA 分期与簇标签（簇标签取自
#      data/epoch_labels_kmeans_k5.csv，按 night+epoch 对齐）
#
# 说明：aperiodic 特征与 notebook 一致按常数 0 处理（随后被零方差步骤剔除），
#       以保证本图与 9.1 混淆矩阵使用同一套特征。
#
# 输出：fig/9.2_tsne.png
# 运行：python fig92_tsne.py
# ============================================================
from __future__ import annotations

import pickle
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans  # noqa: F401  (保持与 notebook 相同的依赖检查)
from sklearn.feature_selection import f_classif
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler, Normalizer

warnings.filterwarnings("ignore")

# ============================================================
# 路径
# ============================================================
_HERE = Path(__file__).resolve().parent
_PAPER = _HERE.parent.parent
DATA = _PAPER / "data"
PKL_DIR = DATA / "pkl" / "features_pkl_3"
OUT = _PAPER / "fig"
OUT.mkdir(parents=True, exist_ok=True)
LABEL_CSV = DATA / "epoch_labels_kmeans_k5.csv"
OUT_NAME = "9.2_tsne.png"

# ============================================================
# 参数
# ============================================================
N_SAMPLE = 5000
SEED = 42
EPOCH_SEC = 30
WINDOWS_PER_EPOCH = 10

STAGE_NAMES = {0: "Wake", 1: "N1", 2: "N2", 3: "N3", 4: "REM"}
STAGE_COLORS = {0: "#d62728", 1: "#9ecae1", 2: "#3182bd", 3: "#08306b", 4: "#ffd92f"}
CLUSTER_COLORS = ["#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e"]

_LABEL_MAP = {"WAKE": 0, "W": 0, "N1": 1, "N2": 2, "N3": 3, "REM": 4, "R": 4}

SCALAR_KEYS = ["spectral_entropy", "hjorth_mobility", "hjorth_complexity",
               "sample_entropy", "permutation_entropy", "approximate_entropy",
               "lz_complexity", "higuchi_fd", "dfa"]
DICT_KEYS = {
    "rqa": ["RR", "DET", "LAM", "L_max", "L_mean", "TT", "ENTR"],
    "statistical": ["mean", "variance", "skewness", "kurtosis", "rms",
                    "line_length", "zero_crossing_rate"],
    "wavelet": ["delta", "theta", "alpha", "beta", "gamma"],
    "adv_spectral": ["centroid", "spread", "skewness", "kurtosis", "sef50",
                     "sef90", "sef95", "theta_beta_ratio", "delta_alpha_ratio",
                     "alpha_beta_ratio"],
    "autocorrelation": ["acf_zc", "acf_first_min", "acf_decay", "acf_lag1", "acf_lag10"],
}
WAVE_NAMES = ["sssm_Spindle", "sssm_K-complex", "sssm_Slow wave", "sssm_Sawtooth",
              "sssm_Vertex sharp", "sssm_Background", "sssm_Arousal"]

plt.rcParams.update({
    "font.size": 10, "font.family": "sans-serif",
    "axes.labelsize": 11, "legend.fontsize": 9, "xtick.labelsize": 9,
    "ytick.labelsize": 9, "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def _arr(v):
    a = np.asarray(v)
    return a


def file_features(feats: dict) -> tuple[np.ndarray, list[str], np.ndarray]:
    """把一个 pkl 展开成 (n_epoch, n_feat) 矩阵 + 列名 + 分期标签"""
    n = len(feats["sleep_stages"]["stages"])
    raw = [str(s).upper() for s in feats["sleep_stages"]["stages"].values]
    yasa = np.array([_LABEL_MAP.get(s, -1) for s in raw], dtype=np.int16)

    cols: list[np.ndarray] = []
    names: list[str] = []

    def add(name, arr):
        if arr is None:
            return
        a = _arr(arr)
        if a.ndim == 1 and a.shape[0] == n:
            a = a[:, None]
        elif a.ndim != 2 or a.shape[0] != n:
            return
        cols.append(a.astype(np.float32))
        if a.shape[1] == 1:
            names.append(name)
        else:
            names.extend([f"{name}_{j}" for j in range(a.shape[1])])

    for base in SCALAR_KEYS:
        for suf in ["", "_eog"]:
            key = base + suf
            if key in feats and isinstance(feats[key], dict):
                add(key, feats[key].get("values"))

    for base, subkeys in DICT_KEYS.items():
        for suf in ["", "_eog"]:
            key = base + suf
            if key in feats and isinstance(feats[key], dict):
                vals = feats[key].get("values", {})
                for sk in subkeys:
                    if sk in vals:
                        add(f"{base}_{sk}{suf}", vals[sk])

    for base in ["catch22", "tsfresh"]:
        for suf in ["", "_eog"]:
            key = base + suf
            if key in feats and isinstance(feats[key], dict):
                add(key, feats[key].get("values"))

    # SSSM 特征波：每 epoch 的 10 个 3-s 窗按类别计数
    for suf in ["", "_eog"]:
        key = "feature_waves" + suf
        if key in feats:
            w = _arr(feats[key]).ravel()
            wpe = w.size // n if n else 0
            if wpe > 0:
                w = w[: n * wpe].reshape(n, wpe)
                cnt = np.stack([(w == c).sum(axis=1) for c in range(7)], axis=1)
                for j, nm in enumerate(WAVE_NAMES):
                    cols.append(cnt[:, [j]].astype(np.float32))
                    names.append(nm + suf)

    # PSD：每个 epoch 内多窗的均值与标准差
    for suf in ["", "_eog"]:
        key = "psd" + suf
        if key in feats and isinstance(feats[key], dict):
            pf = feats[key].get("psd_features")
            bands = feats[key].get("band_names") or ["delta", "theta", "alpha", "beta", "gamma"]
            if pf is not None:
                pf = _arr(pf)
                wpe = pf.shape[0] // n if n else 0
                if wpe > 0:
                    pf = pf[: n * wpe].reshape(n, wpe, -1)
                    for b, bn in enumerate(bands):
                        cols.append(pf[:, :, b].mean(axis=1)[:, None].astype(np.float32))
                        names.append(f"psd_{bn}_mean{suf}")
                        cols.append(pf[:, :, b].std(axis=1)[:, None].astype(np.float32))
                        names.append(f"psd_{bn}_std{suf}")

    X = np.hstack(cols) if cols else np.zeros((n, 0), dtype=np.float32)
    return X, names, yasa


def load_all():
    groups: dict[int, list[Path]] = {}
    for p in sorted(PKL_DIR.glob("features_night*.pkl")):
        m = re.search(r"night(\d+)", p.name)
        if m:
            groups.setdefault(int(m.group(1)), []).append(p)

    Xs, nights, files, eps, yasas = [], [], [], [], []
    names_ref = None
    for night, paths in sorted(groups.items()):
        paths.sort(key=lambda p: (re.search(r"_([a-z])\.pkl$", p.name).group(1)
                                  if re.search(r"_([a-z])\.pkl$", p.name) else "z"))
        for p in paths:
            with open(p, "rb") as fh:
                feats = pickle.load(fh)
            X, names, yasa = file_features(feats)
            del feats
            if names_ref is None:
                names_ref = names
            elif names != names_ref:
                raise RuntimeError(f"{p.name} 的特征列与首夜不一致，请检查 pkl 结构")
            Xs.append(X)
            nights.extend([night] * X.shape[0])
            files.extend([p.stem] * X.shape[0])      # CSV 的 file 列 = 文件名（无后缀）
            eps.extend(range(X.shape[0]))            # CSV 的 epoch 列 = 文件内序号
            yasas.append(yasa)
    return (np.vstack(Xs), names_ref, np.array(nights), np.array(files),
            np.array(eps), np.concatenate(yasas))


def preprocess(X, names, y):
    """notebook 六步（aperiodic 已按常数 0 处理，会在此被零方差剔除）"""
    df = pd.DataFrame(X, columns=names)
    df["yasa"] = y
    feat_cols = [c for c in df.columns if c != "yasa"]

    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    keep = [c for c in feat_cols if df[c].isnull().mean() <= 0.5]
    df = df[keep + ["yasa"]].dropna()
    feat_cols = keep

    power_cols = [c for c in feat_cols
                  if c.startswith(("psd_", "wavelet_", "adv_"))]
    for c in power_cols:
        v = df[c].values
        pos = v[v != 0]
        eps = np.min(np.abs(pos)) if pos.size else 1e-10
        df[c] = np.log(np.maximum(v, eps))

    feat_cols = [c for c in feat_cols if df[c].std() >= 1e-10]
    df = df[feat_cols + ["yasa"]]

    samp = df[feat_cols].sample(min(5000, len(df)), random_state=SEED)
    corr = samp.corr().abs().values
    drop = set()
    for i in range(len(feat_cols)):
        if i in drop:
            continue
        for j in range(i + 1, len(feat_cols)):
            if j not in drop and corr[i, j] > 0.95:
                drop.add(j)
    feat_cols = [c for k, c in enumerate(feat_cols) if k not in drop]
    df = df[feat_cols + ["yasa"]]

    Xall = np.nan_to_num(df[feat_cols].values.astype(np.float64), nan=0.0)
    yall = df["yasa"].values.astype(int)

    selected = set()
    for a, b in [(0, 4), (0, 1), (1, 2), (2, 3), (3, 4), (0, 2), (1, 3), (2, 4)]:
        m = np.isin(yall, (a, b))
        if m.sum() < 100:
            continue
        f, p = f_classif(Xall[m], yall[m])
        ok = np.isfinite(f) & (p < 0.001)
        idx = np.argsort(f[ok])[-20:]
        selected.update(np.array(feat_cols)[ok][idx])
    sel = [c for c in feat_cols if c in selected]

    groups = [
        ("adv_eeg", [c for c in sel if c.startswith("adv_") and not c.endswith("_eog")]),
        ("adv_eog", [c for c in sel if c.startswith("adv_") and c.endswith("_eog")]),
        ("sssm", [c for c in sel if c.startswith("sssm_")]),
        ("psd", [c for c in sel if c.startswith("psd_")]),
        ("catch22_eeg", [c for c in sel if c.startswith("catch22_") and not c.endswith("_eog")]),
        ("catch22_eog", [c for c in sel if "catch22_eog" in c]),
        ("rqa_eeg", [c for c in sel if c.startswith("rqa_") and not c.endswith("_eog")]),
        ("rqa_eog", [c for c in sel if c.startswith("rqa_") and c.endswith("_eog")]),
        ("stat_eeg", [c for c in sel if c.startswith("stat_") and not c.endswith("_eog")]),
        ("stat_eog", [c for c in sel if c.startswith("stat_") and c.endswith("_eog")]),
        ("wavelet_eeg", [c for c in sel if c.startswith("wavelet_") and not c.endswith("_eog")]),
        ("wavelet_eog", [c for c in sel if c.startswith("wavelet_") and c.endswith("_eog")]),
        ("tsfresh_eeg", [c for c in sel if c.startswith("tsfresh_") and not c.endswith("_eog")]),
        ("tsfresh_eog", [c for c in sel if c.startswith("tsfresh_eog")]),
    ]
    used = {c for _, g in groups for c in g}
    groups.append(("other", [c for c in sel if c not in used]))

    idx_map = {c: i for i, c in enumerate(feat_cols)}
    blocks = []
    for _, gcols in groups:
        if len(gcols) < 2:
            continue
        sub = Xall[:, [idx_map[c] for c in gcols]]
        blocks.append(StandardScaler().fit_transform(sub))
    Xs = np.hstack(blocks)
    Xs = Normalizer(norm="l2").fit_transform(Xs)

    return Xs, yall, df.index.values


def main():
    print("=" * 66)
    print("1. 重建特征矩阵")
    X, names, nights, files, eps, yasa = load_all()
    print(f"   {X.shape[0]:,} epochs × {X.shape[1]} 特征（{len(np.unique(nights))} 夜）")

    print("2. 六步预处理")
    Xs, yall, keep_idx = preprocess(X, names, yasa)
    files_k, eps_k = files[keep_idx], eps[keep_idx]
    print(f"   预处理后 {Xs.shape[0]:,} epochs × {Xs.shape[1]} 维")

    lab = pd.read_csv(LABEL_CSV)[["file", "epoch", "cluster"]]
    meta = pd.DataFrame({"file": files_k, "epoch": eps_k, "yasa": yall})
    meta = meta.merge(lab, on=["file", "epoch"], how="left")
    if len(meta) != len(Xs):
        raise RuntimeError("按 (file, epoch) 合并后行数变化，标签键不唯一")
    print(f"   可对齐簇标签: {int(meta['cluster'].notna().sum()):,} / {len(meta):,}")

    print("3. t-SNE")
    rng = np.random.default_rng(SEED)
    idx = rng.choice(len(Xs), min(N_SAMPLE, len(Xs)), replace=False)
    emb = TSNE(n_components=2, perplexity=50, max_iter=1000,
               random_state=SEED, init="pca").fit_transform(Xs[idx])
    print(f"   完成: {emb.shape[0]} 点")

    y_s = meta["yasa"].values[idx]
    c_s = meta["cluster"].values[idx]

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    ax = axes[0]
    for k in range(5):
        m = y_s == k
        ax.scatter(emb[m, 0], emb[m, 1], s=4, alpha=0.8,
                   c=STAGE_COLORS[k], label=STAGE_NAMES[k], linewidths=0)
    ax.set_title("Coloured by YASA stage", fontsize=11)
    ax.set_xlabel("t-SNE 1"); ax.set_ylabel("t-SNE 2")
    ax.set_xticks([]); ax.set_yticks([])
    ax.legend(markerscale=5, frameon=False, loc="best")

    ax = axes[1]
    for k in range(5):
        m = c_s == k
        if not m.any():
            continue
        ax.scatter(emb[m, 0], emb[m, 1], s=4, alpha=0.8,
                   c=CLUSTER_COLORS[k], label=f"C{k}", linewidths=0)
    ax.set_title("Coloured by K-means cluster", fontsize=11)
    ax.set_xlabel("t-SNE 1"); ax.set_yticks([]); ax.set_xticks([])
    ax.legend(markerscale=5, frameon=False, loc="best")

    # 图内不放总标题（投稿体例）；图注建议：
    # "Fig. 9.2 | t-SNE projection of the multi-domain feature space
    #  (5,000 randomly selected epochs). Points are coloured by YASA stage (left)
    #  and by K-means cluster (right)."

    out_path = OUT / OUT_NAME
    fig.tight_layout()
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
