# -*- coding: utf-8 -*-
# ============================================================
# 单图脚本 10：Elbow 曲线（确定簇数 k）
# ------------------------------------------------------------
# 正文对应：Methods §2.9 / Results §3.5
#
# 做法（按 Methods §2.9）：
#   k = 2…15，在 15,000 个随机 epoch 的子样本上拟合 K-means，
#   记录 inertia（簇内平方和），肘部取"离首尾连线最远"的点。
#   同时标出理论候选 k = 5（AASM 五期）。
#
# 特征与预处理与 9.2 / 9.1 完全一致（六步，最终 42 维），
# 以保证三张图描述的是同一个特征空间。
#
# 注：旧版 notebook 用的是 k = 2…10 且不抽样；如需复现旧图，
#     把 K_MAX 改为 10、N_SUBSAMPLE 改为 None 即可。
#
# 输出：fig/elbow_kmeans.png
# 运行：python fig10_elbow_kmeans.py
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
from sklearn.cluster import KMeans
from sklearn.feature_selection import f_classif
from sklearn.preprocessing import Normalizer, StandardScaler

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
OUT_NAME = "elbow_kmeans.png"

# ============================================================
# 参数
# ============================================================
K_MIN, K_MAX = 2, 15
N_SUBSAMPLE = 15000
N_INIT, MAX_ITER = 50, 500
SEED = 42
WINDOWS_PER_EPOCH = 10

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
    "font.size": 11, "font.family": "sans-serif",
    "axes.labelsize": 13, "legend.fontsize": 9,
    "xtick.labelsize": 11, "ytick.labelsize": 11,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.1,
})


def file_features(feats: dict) -> tuple[np.ndarray, list[str], np.ndarray]:
    n = len(feats["sleep_stages"]["stages"])
    raw = [str(s).upper() for s in feats["sleep_stages"]["stages"].values]
    yasa = np.array([_LABEL_MAP.get(s, -1) for s in raw], dtype=np.int16)

    cols: list[np.ndarray] = []
    names: list[str] = []

    def add(name, arr):
        if arr is None:
            return
        a = np.asarray(arr)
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

    for suf in ["", "_eog"]:
        key = "feature_waves" + suf
        if key in feats:
            w = np.asarray(feats[key]).ravel()
            wpe = w.size // n if n else 0
            if wpe > 0:
                w = w[: n * wpe].reshape(n, wpe)
                cnt = np.stack([(w == c).sum(axis=1) for c in range(7)], axis=1)
                for j, nm in enumerate(WAVE_NAMES):
                    cols.append(cnt[:, [j]].astype(np.float32))
                    names.append(nm + suf)

    for suf in ["", "_eog"]:
        key = "psd" + suf
        if key in feats and isinstance(feats[key], dict):
            pf = feats[key].get("psd_features")
            bands = feats[key].get("band_names") or ["delta", "theta", "alpha", "beta", "gamma"]
            if pf is not None:
                pf = np.asarray(pf)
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

    Xs, yasas = [], []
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
                raise RuntimeError(f"{p.name} 的特征列与首夜不一致")
            Xs.append(X)
            yasas.append(yasa)
    return np.vstack(Xs), names_ref, np.concatenate(yasas)


def preprocess(X, names, y):
    df = pd.DataFrame(X, columns=names)
    df["yasa"] = y
    feat_cols = [c for c in df.columns if c != "yasa"]

    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    keep = [c for c in feat_cols if df[c].isnull().mean() <= 0.5]
    df = df[keep + ["yasa"]].dropna()
    feat_cols = keep

    for c in [c for c in feat_cols if c.startswith(("psd_", "wavelet_", "adv_"))]:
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
        selected.update(np.array(feat_cols)[ok][np.argsort(f[ok])[-20:]])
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
        blocks.append(StandardScaler().fit_transform(Xall[:, [idx_map[c] for c in gcols]]))
    Xs = Normalizer(norm="l2").fit_transform(np.hstack(blocks))
    return Xs


def elbow_index(ks: np.ndarray, sse: np.ndarray) -> int:
    """离首尾连线最远的点（kneedle 近似）"""
    x = (ks - ks.min()) / (ks.max() - ks.min())
    y = (sse - sse.min()) / (sse.max() - sse.min())
    d = np.abs((y[-1] - y[0]) * x - (x[-1] - x[0]) * y + x[-1] * y[0] - y[-1] * x[0])
    d /= np.hypot(y[-1] - y[0], x[-1] - x[0])
    return int(np.argmax(d))


def main():
    print("=" * 64)
    print("1. 重建特征矩阵")
    X, names, y = load_all()
    print(f"   {X.shape[0]:,} epochs × {X.shape[1]} 特征")

    print("2. 六步预处理")
    Xs = preprocess(X, names, y)
    print(f"   {Xs.shape[0]:,} epochs × {Xs.shape[1]} 维")

    if N_SUBSAMPLE is not None:
        rng = np.random.default_rng(SEED)
        idx = rng.choice(len(Xs), min(N_SUBSAMPLE, len(Xs)), replace=False)
        Xf = Xs[idx]
    else:
        Xf = Xs
    print(f"3. Elbow: k = {K_MIN}…{K_MAX}，样本 {len(Xf):,}")

    ks = np.arange(K_MIN, K_MAX + 1)
    sse = []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=N_INIT, max_iter=MAX_ITER,
                    random_state=SEED).fit(Xf)
        sse.append(km.inertia_)
        print(f"   k={k:2d}  SSE={km.inertia_:.0f}")
    sse = np.array(sse)
    ie = elbow_index(ks, sse)
    print(f"   肘部 = k {ks[ie]}")

    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    ax.plot(ks, sse, "o-", lw=2.2, ms=7, color="#1f4e79")
    ax.axvline(5, color="crimson", ls="--", lw=1.1, alpha=0.8)
    ax.text(5.05, sse.max() * 0.98, "k = 5", color="crimson", fontsize=9, va="top")

    ax.set_xlabel("Number of clusters, k")
    ax.set_ylabel("Within-cluster sum of squares (inertia)")
    ax.set_xticks(ks)
    ax.grid(alpha=0.25, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)

    # 图内不放标题（投稿体例）；图注建议：
    # "Fig. 10 | Elbow curve used to choose the number of clusters. Inertia is
    #  plotted against k for k = 2–15 on a random subsample of 15,000 epochs;
    #  the dashed line marks the theory-driven candidate k = 5 (AASM five-stage
    #  framework)."

    out_path = OUT / OUT_NAME
    fig.tight_layout()
    for _ext in (".png", ".pdf"):          # pdf 为矢量版
        fig.savefig(out_path.with_suffix(_ext), dpi=300,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[saved] {out_path}")


if __name__ == "__main__":
    main()
