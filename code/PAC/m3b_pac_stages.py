# -*- coding: utf-8 -*-
"""Stage-stratified slow-spindle PAC (Tort MI) on EMG-cleaned Part II data.

Per night:
  - read heterogeneity_formal/preprocessed/{night}_eeg.fif
  - apply the same per-epoch lateral temporal-facial EMG regression + flagged-channel
    interpolation + 256-channel average reference as psd_4hz_worker.py
  - keep the 226 non-EMG-heavy electrodes
  - delta 0.5-4 Hz phase, sigma 12-16 Hz amplitude (4th-order Butterworth zero-phase;
    analytic signal via single-precision FFT)
  - epoch-level MI (18 phase bins) for every 30-s epoch
  - negative control: 8 circular shifts of sigma amplitude by random lags (3-27 s,
    redrawn each epoch)
  - save epoch-level MI arrays (+ YASA stage labels) for stage-stratified aggregation

Processing is done in groups of 50 epochs (25 min) with 10-epoch (5 min) cleaned context
on each side (night edges: reflection padding), so every saved epoch is free of block-edge
filter/Hilbert artefacts while filter/FFT overhead stays low (~1.4x).
"""
import os
import re
import time
import zlib
import argparse
import numpy as np
import pandas as pd
import mne
import scipy.fft as sfft
from scipy.signal import butter, sosfiltfilt

os.environ.setdefault("NUMBA_CACHE_DIR", r"C:\Users\z\AppData\Local\Temp\101night_scratch\numba")

HET_IN = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_formal"
OUT_ROOT = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz"
FLAG_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi\logs\epoch_flags"
LABEL_CSV = r"e:\zhaochenhao\101night_git\data\epoch_labels_kmeans_k5.csv"
OUT_DIR = os.path.join(OUT_ROOT, "pac_nrem")
LOG_DIR = os.path.join(OUT_ROOT, "logs")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

N_CH = 256
CH = [f"E{i}" for i in range(1, N_CH + 1)]
IX = {c: i for i, c in enumerate(CH)}
HEAVY = ["E62", "E63", "E64", "E69", "E70", "E71", "E72", "E74", "E75", "E76",
         "E84", "E85", "E86", "E96", "E97", "E98", "E162", "E163", "E164",
         "E171", "E172", "E173", "E179", "E180", "E181", "E182", "E192", "E193",
         "E194", "E202"]
KEEP_IDX = np.array([IX[c] for c in CH if c not in set(HEAVY)])
KEEP_NAMES = [c for c in CH if c not in set(HEAVY)]
N_KEEP = len(KEEP_IDX)  # 226

LEFT_REF = ["E48", "E49", "E50", "E51", "E56", "E57", "E58", "E63", "E64", "E65",
            "E66", "E69", "E70", "E71", "E72", "E74", "E75"]
RIGHT_REF = ["E177", "E178", "E179", "E180", "E182", "E183", "E189", "E190", "E192",
             "E193", "E195", "E202", "E205", "E211", "E212"]
REF_IDX = np.array([IX[c] for c in LEFT_REF + RIGHT_REF])
LO, HI = 12.0, 40.0
CHUNK_EP = 10       # cleaning granularity
GROUP_CHUNKS = 5    # 5 chunks = 50 central epochs (25 min) per FFT/filter block
CTX_CHUNKS = 1      # 10-epoch (5 min) cleaned context on each side
PAD_S = 10.0
K_PC = 12
K_NB = 4
N_BINS = 18
N_SURR = 8
SURR_LO, SURR_HI = 300, 2700   # random circular shifts (3-27 s) at 100 Hz
MIN_EPOCH = 10

_mont = mne.channels.make_standard_montage("GSN-HydroCel-256")
_posd = _mont.get_positions()["ch_pos"]
_XY = np.array([_posd[c][:2] for c in CH])
_DIST = np.linalg.norm(_XY[:, None] - _XY[None, :], axis=-1)
np.fill_diagonal(_DIST, np.inf)

_SOS_D = butter(4, [0.5, 4.0], btype="bandpass", fs=100.0, output="sos")
_SOS_S = butter(4, [12.0, 16.0], btype="bandpass", fs=100.0, output="sos")

_BINS = np.linspace(-np.pi, np.pi, N_BINS + 1)
_BASE = (np.arange(N_KEEP, dtype=np.int64) * N_BINS)[:, None]


def band_filter_ref(d, sf):
    sos = butter(4, [LO, HI], btype="bandpass", fs=sf, output="sos")
    return sosfiltfilt(sos, d, axis=-1)


def load_labels():
    lab = pd.read_csv(LABEL_CSV)
    sizes = {}
    for (night, f), g in lab.groupby(["night", "file"]):
        sizes.setdefault(night, {})[f] = int(g["epoch"].max()) + 1
    offs = {}
    for night, files in sizes.items():
        acc = 0
        for f in sorted(files):
            offs[(night, f)] = acc
            acc += files[f]
    lab["gepoch"] = [e + offs[(n, f)] for n, e, f in zip(lab["night"], lab["epoch"], lab["file"])]
    return lab


def list_nights():
    out = []
    for f in sorted(os.listdir(os.path.join(HET_IN, "preprocessed"))):
        if f.endswith("_eeg.fif") and not re.search(r"-\d+\.fif$", f):
            out.append(f)
    return out


def prep_phase(phase):
    idx = np.digitize(phase, _BINS) - 1
    np.clip(idx, 0, N_BINS - 1, out=idx)
    flat = (idx + _BASE).ravel()
    cnts = np.bincount(flat, minlength=N_KEEP * N_BINS).reshape(N_KEEP, N_BINS)
    return flat, cnts


def mi_from_flat(flat, cnts, amp):
    sums = np.bincount(flat, weights=amp.ravel(), minlength=N_KEEP * N_BINS).reshape(N_KEEP, N_BINS)
    mean_amp = sums / np.maximum(cnts, 1)
    total = mean_amp.sum(axis=1, keepdims=True)
    P = mean_amp / np.maximum(total, 1e-30)
    with np.errstate(divide="ignore", invalid="ignore"):
        H = -np.sum(np.where(P > 0, P * np.log(P), 0.0), axis=1)
    mi = (np.log(N_BINS) - H) / np.log(N_BINS)
    mi[total[:, 0] <= 0] = 0.0
    return mi.astype(np.float32)


def analytic32(block, sos):
    """Zero-phase band-pass + analytic signal (returns complex64)."""
    y = sosfiltfilt(sos, block.astype(np.float64), axis=-1)
    y32 = y.astype(np.float32)
    del y
    n = y32.shape[-1]
    X = sfft.rfft(y32, axis=-1)
    del y32
    h = np.empty(X.shape[-1], dtype=np.float32)
    h[0] = 1.0
    if n % 2 == 0:
        h[-1] = 1.0
        h[1:-1] = 2.0
    else:
        h[1:] = 2.0
    X *= h
    return sfft.ifft(X, n=n, axis=-1)


def process_night(fif_in, night, log):
    t0 = time.time()
    rng = np.random.default_rng(zlib.crc32(night.encode("utf-8")))
    raw = mne.io.read_raw_fif(fif_in, preload=False, verbose=False)
    sf = raw.info["sfreq"]
    EP = int(30 * sf)
    PAD = int(PAD_S * sf)
    n_ep = raw.n_times // EP
    n_ref = len(REF_IDX)
    picks_all = np.arange(N_CH)
    T = n_ep * EP
    # cache the night as float32 (~3.2 GB instead of ~6.5 GB float64)
    data = np.empty((N_CH, T), dtype=np.float32)
    CH_LOAD = 100000
    for s0 in range(0, T, CH_LOAD):
        s1 = min(T, s0 + CH_LOAD)
        data[:, s0:s1] = raw.get_data(picks=picks_all, start=s0, stop=s1).astype(np.float32)
    del raw

    # stage labels (gepoch -> epoch index)
    lab = load_labels()
    num = int(re.match(r"Nathalie-(\d+)", night).group(1))
    g = lab[lab["night"] == num]
    stage = np.full(n_ep, -1, dtype=np.int8)
    epv = g["gepoch"].values.astype(int)
    ok = (epv >= 0) & (epv < n_ep)
    stage[epv[ok]] = g["yasa_label"].values.astype(np.int8)[ok]
    assert epv.max() < n_ep, f"{night}: label max epoch {epv.max()} >= n_ep {n_ep}"

    zf = np.load(os.path.join(FLAG_DIR, night + "_flags.npz"))
    assert int(zf["n_ep"]) == n_ep, f"{night} n_ep mismatch {zf['n_ep']} vs {n_ep}"
    flag_map = {}
    for epv2, chv in zip(zf["ep"], zf["ch"]):
        flag_map.setdefault(int(epv2), []).append(int(chv))

    # ---- global covariance of 32 lateral temporal-facial ref channels (12-40 Hz) ----
    G = np.zeros((n_ref, n_ref))
    for ep0 in range(0, n_ep, CHUNK_EP):
        n_this = min(CHUNK_EP, n_ep - ep0)
        start, mid = ep0 * EP, n_this * EP
        a, b = max(0, start - PAD), min(T, start + mid + PAD)
        d = data[:, a:b].copy()
        d -= d.mean(axis=0, keepdims=True)
        f = band_filter_ref(d, sf)
        s = start - a
        R = f[:, s:s + mid][REF_IDX]
        G += R @ R.T
    tr_global = float(np.trace(G)) / n_ref
    lam, U = np.linalg.eigh(G)
    order = np.argsort(lam)[::-1][:K_PC]
    Uk = U[:, order].copy()
    loo_basis = {}
    for k in range(n_ref):
        idx = np.array([j for j in range(n_ref) if j != k])
        ls, Us = np.linalg.eigh(G[np.ix_(idx, idx)])
        o = np.argsort(ls)[::-1][:K_PC]
        loo_basis[REF_IDX[k]] = (idx, Us[:, o].copy())
    eyeK = np.eye(K_PC)
    del G, lam, U

    mi_epoch = np.zeros((n_ep, N_KEEP), dtype=np.float32)
    mi_surr_epoch = np.zeros((n_ep, N_KEEP), dtype=np.float32)
    mi_surr_std = np.zeros((n_ep, N_KEEP), dtype=np.float32)

    def clean_chunk(ep0):
        n_this = min(CHUNK_EP, n_ep - ep0)
        start, mid = ep0 * EP, n_this * EP
        a, b = max(0, start - PAD), min(T, start + mid + PAD)
        d_cz = data[:, a:b]
        d_car = d_cz - d_cz.mean(axis=0, keepdims=True)
        f = band_filter_ref(d_car, sf)
        s = start - a
        seg_f = f[:, s:s + mid]
        cleaned = np.empty((N_KEEP, n_this * EP), dtype=np.float32)
        for e in range(n_this):
            sl = slice(e * EP, (e + 1) * EP)
            y_ep = seg_f[:, sl]
            R_ep = y_ep[REF_IDX]
            V = Uk.T @ R_ep
            VV = V @ V.T
            tr = float(np.trace(VV))
            if tr > 1e-10 * tr_global:
                beta = np.linalg.solve(VV + 1e-8 * tr / K_PC * eyeK, V @ y_ep.T)
                fitted = beta.T @ V
            else:
                fitted = np.zeros((N_CH, EP))
            for c_idx, (idx, basis) in loo_basis.items():
                Vc = basis.T @ R_ep[idx]
                VcVc = Vc @ Vc.T
                trc = float(np.trace(VcVc))
                if trc <= 1e-10 * tr_global:
                    fitted[c_idx] = 0.0
                    continue
                bvec = np.linalg.solve(VcVc + 1e-8 * trc / K_PC * eyeK, Vc @ y_ep[c_idx])
                fitted[c_idx] = bvec @ Vc
            fitted -= fitted.mean(axis=0, keepdims=True)
            ccz = d_cz[:, s + e * EP:s + (e + 1) * EP] - fitted
            ep_idx = ep0 + e
            chs = flag_map.get(ep_idx)
            if chs:
                flag = np.zeros(N_CH, dtype=bool)
                flag[chs] = True
                cand = np.where(~flag)[0]
                for ci in chs:
                    nb = cand[np.argsort(_DIST[ci, cand])[:K_NB]]
                    w = 1.0 / _DIST[ci, nb]
                    w = w / w.sum()
                    ccz[ci] = (ccz[nb] * w[:, None]).sum(0)
            ccar = ccz - ccz.mean(axis=0, keepdims=True)
            cleaned[:, e * EP:(e + 1) * EP] = ccar[KEEP_IDX]
        return cleaned

    def process_central(prev, cur, nxt, ep0):
        n_this = cur.shape[1] // EP
        ctx = min(CTX_CHUNKS * CHUNK_EP, n_this)
        if prev is None:
            left = cur[:, :ctx * EP][:, ::-1]
        else:
            left = prev
        if nxt is None:
            right = cur[:, -ctx * EP:][:, ::-1]
        else:
            right = nxt
        block = np.concatenate([left, cur, right], axis=1)
        off = left.shape[1]
        # delta phase
        ad = analytic32(block, _SOS_D)
        ph = np.angle(ad[:, off:off + n_this * EP]).astype(np.float32)
        del ad
        # sigma amplitude
        asig = analytic32(block, _SOS_S)
        am = np.abs(asig[:, off:off + n_this * EP]).astype(np.float32)
        del asig, block
        ph = ph.reshape(N_KEEP, n_this, EP)
        am = am.reshape(N_KEEP, n_this, EP)
        for e in range(n_this):
            ep_idx = ep0 + e
            p_e = ph[:, e, :]
            a_e = am[:, e, :]
            flat, cnts = prep_phase(p_e)
            mi_epoch[ep_idx] = mi_from_flat(flat, cnts, a_e)
            lags = rng.integers(SURR_LO, SURR_HI, size=N_SURR)
            sv = np.empty((N_SURR, N_KEEP), dtype=np.float32)
            for li, lag in enumerate(lags):
                sv[li] = mi_from_flat(flat, cnts, np.roll(a_e, int(lag), axis=1))
            mi_surr_epoch[ep_idx] = sv.mean(axis=0)
            mi_surr_std[ep_idx] = sv.std(axis=0)
        del ph, am

    n_chunks = (n_ep + CHUNK_EP - 1) // CHUNK_EP
    chunks = {}

    def get_chunk(kk):
        if kk not in chunks:
            chunks[kk] = clean_chunk(kk * CHUNK_EP)
        return chunks[kk]

    for k0 in range(0, n_chunks, GROUP_CHUNKS):
        k_end = min(k0 + GROUP_CHUNKS, n_chunks)
        for kk in range(max(0, k0 - 1), min(n_chunks, k_end + 1)):
            get_chunk(kk)
        prev = chunks[k0 - 1] if k0 - 1 >= 0 else None
        cur = np.concatenate([chunks[kk] for kk in range(k0, k_end)], axis=1)
        nxt = chunks[k_end] if k_end < n_chunks else None
        process_central(prev, cur, nxt, k0 * CHUNK_EP)
        for kk in list(chunks.keys()):
            if kk < k_end:
                del chunks[kk]
        if k0 % 100 == 0:
            log(f"    {night} ep {k0 * CHUNK_EP}/{n_ep} ({time.time()-t0:.0f}s)")

    out_path = os.path.join(OUT_DIR, night + "_pac_ep.npz")
    np.savez_compressed(out_path, mi_epoch=mi_epoch, mi_surr_epoch=mi_surr_epoch,
                        mi_surr_std=mi_surr_std, stage=stage,
                        ch_names=np.array(KEEP_NAMES), n_ep=np.int32(n_ep))
    log(f"{night}: saved {mi_epoch.shape} ({time.time()-t0:.0f}s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", default="0/1")
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    global OUT_DIR
    if args.out:
        OUT_DIR = args.out
        os.makedirs(OUT_DIR, exist_ok=True)
    wi, wn = [int(x) for x in args.worker.split("/")]
    files = list_nights()
    todo = [f for i, f in enumerate(files) if i % wn == wi]
    if args.only:
        todo = [f for f in todo if args.only in f]
    os.makedirs(LOG_DIR, exist_ok=True)
    log_path = os.path.join(LOG_DIR, f"pac_nrem_worker_{wi}.log")

    def log(msg):
        line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
        print(line, flush=True)
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    log(f"worker {wi}/{wn}: {len(todo)} nights")
    for f in todo:
        night = f.replace("_eeg.fif", "")
        out = os.path.join(OUT_DIR, night + "_pac_ep.npz")
        if os.path.exists(out):
            log(f"{night}: exists, skip")
            continue
        try:
            process_night(os.path.join(HET_IN, "preprocessed", f), night, log)
        except Exception:
            import traceback
            traceback.print_exc()
    log("done")


if __name__ == "__main__":
    main()
