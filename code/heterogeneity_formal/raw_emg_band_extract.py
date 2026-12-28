# -*- coding: utf-8 -*-
"""Direct high-frequency EMG-band extraction from raw 250-Hz EGI recordings.

Motivation
----------
Part II EEG analyses use data resampled to 100 Hz and low-pass filtered at 40 Hz,
so 30-45 Hz power is unavailable there. The raw .mff recordings are sampled at
250 Hz (Nyquist 125 Hz) and stored with full band. Here signal1.bin is parsed
directly (no per-chunk MNE block rescans) and the 30-45 Hz EMG band power is
computed per 30-s epoch at the 32 lateral temporal-facial electrodes used for the
EMG correction (LEFT_REF + RIGHT_REF, §2.12). This is the band dominated by scalp
muscle activity above the beta range (Whitham et al. 2007; Goncharova et al.
2003; Brunner et al. 1996).

MFF binary structure (from MNE's reader):
  meta record: int32 flag=1, header_size, block_size, nc, sigoffset[nc],
               sigfreq[nc], padding to header_size; data of block_size bytes follows
  continuation record: int32 flag=0 followed by block_size bytes of data
  data block: (nc channels x nsamples) float32 in C order (channel-major)
Blocks are typically 4000 samples (16 s at 250 Hz; some recordings begin with a
short block); only the two lateral channel clusters are read from each block.

Outputs (compute-e, not in Git):
  E:\\...\\heterogeneity_reg_epi_4hz\\raw_emg\\{night}_raw_emg.npz
    emg30_45_ref   (n_ep,) float32  median across 32 lateral refs of 30-45 Hz power (uV^2)
    emg30_40_ref   (n_ep,) float32
    emg40_45_ref   (n_ep,) float32
    beta16_30_ref  (n_ep,) float32  raw (uncleaned) beta-band power at the same 32 refs
    n_ep           int32
Usage:
  python code/heterogeneity_formal/raw_emg_band_extract.py --worker 0/2
  python code/heterogeneity_formal/raw_emg_band_extract.py --only Nathalie-100_
"""
import os, re, time, glob, argparse
import numpy as np
from scipy.signal import welch

RAW_DIR = r"D:\101Night"
HET_FORMAL = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_formal"
PSD_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\psd"
OUT_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\raw_emg"
LOG_DIR = r"E:\zhaochenhao\101night_analy\101night-master\heterogeneity_reg_epi_4hz\logs"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

LEFT_REF = ["E48", "E49", "E50", "E51", "E56", "E57", "E58", "E63", "E64", "E65",
            "E66", "E69", "E70", "E71", "E72", "E74", "E75"]
RIGHT_REF = ["E177", "E178", "E179", "E180", "E182", "E183", "E189", "E190", "E192",
             "E193", "E195", "E202", "E205", "E211", "E212"]
REF = LEFT_REF + RIGHT_REF
LEFT_IDX = np.array([int(c[1:]) - 1 for c in LEFT_REF], dtype=int)   # ascending
RIGHT_IDX = np.array([int(c[1:]) - 1 for c in RIGHT_REF], dtype=int)  # ascending
REF_IDX = np.concatenate([LEFT_IDX, RIGHT_IDX])
SPAN_L = (int(LEFT_IDX.min()), int(LEFT_IDX.max()) + 1)
SPAN_R = (int(RIGHT_IDX.min()), int(RIGHT_IDX.max()) + 1)

BANDS = {
    "beta16_30": (16.0, 30.0),
    "emg30_40": (30.0, 40.0),
    "emg40_45": (40.0, 45.0),
    "emg30_45": (30.0, 45.0),
}
EP_RAW = 7500     # 30 s at 250 Hz
NPERSEG_S = 4.0
OVERLAP = 0.5
SF = 250.0
SEGMENTS = {
    "Nathalie-27": ["Nathalie-27a", "Nathalie-27b", "Nathalie-27c"],
    "Nathalie-34": ["Nathalie-34a", "Nathalie-34b"],
    "Nathalie-95": ["Nathalie-95a", "Nathalie-95b"],
}


def list_nights():
    files = sorted(glob.glob(os.path.join(PSD_DIR, "*_psd.npz")))
    return [os.path.basename(f).replace("_psd.npz", "") for f in files]


def read_mff_ref_channels(bin_path, log=None):
    """Parse MFF signal1.bin directly; return (32, n_samples) float32 of REF channels.

    Blocks are channel-major; a single contiguous read of the channel span
    [SPAN_A, SPAN_B) is issued per block (one large read instead of 13 tiny
    random seeks per block), which is ~3x faster on the spinning disk.
    """
    fsize = os.path.getsize(bin_path)
    out = []
    pos = 0
    hs = bs = nc = ns = None
    nblocks = 0
    with open(bin_path, "rb", buffering=4 * 1024 * 1024) as f:
        while pos < fsize:
            f.seek(pos)
            fb = f.read(4)
            if len(fb) < 4:
                break
            flag = int(np.frombuffer(fb, dtype="<i4")[0])
            if flag == 1:
                vals = np.frombuffer(f.read(12), dtype="<i4")
                hs, bs, nc = int(vals[0]), int(vals[1]), int(vals[2])
                ns = int((bs / 4) / nc)
                data_start = pos + hs
            elif flag == 0:
                data_start = pos + 4
            else:
                raise RuntimeError(f"unknown MFF flag {flag} at {pos} in {bin_path}")
            # read the two lateral clusters as two contiguous large reads per block
            f.seek(data_start + SPAN_L[0] * ns * 4)
            buf = f.read((SPAN_L[1] - SPAN_L[0]) * ns * 4)
            arr_l = np.frombuffer(buf, dtype="<f4").reshape(SPAN_L[1] - SPAN_L[0], ns)
            f.seek(data_start + SPAN_R[0] * ns * 4)
            buf = f.read((SPAN_R[1] - SPAN_R[0]) * ns * 4)
            arr_r = np.frombuffer(buf, dtype="<f4").reshape(SPAN_R[1] - SPAN_R[0], ns)
            out.append(np.concatenate([arr_l[LEFT_IDX - SPAN_L[0]], arr_r[RIGHT_IDX - SPAN_R[0]]], axis=0))
            pos = data_start + bs
            nblocks += 1
    data = np.concatenate(out, axis=1) if len(out) > 1 else out[0]
    return data


def raw_files_for_night(night):
    if night in SEGMENTS:
        files = []
        for seg in SEGMENTS[night]:
            hits = glob.glob(os.path.join(RAW_DIR, seg + "_*.mff"))
            if len(hits) != 1:
                raise RuntimeError(f"{night}: raw mff not found for {seg}: {hits}")
            files.append(hits[0])
        return files
    p = os.path.join(RAW_DIR, night + ".mff")
    if not os.path.isdir(p):
        raise RuntimeError(f"{night}: raw mff not found: {p}")
    return [p]


def process_night(night, log):
    t0 = time.time()
    out_path = os.path.join(OUT_DIR, night + "_raw_emg.npz")
    if os.path.exists(out_path):
        log(f"{night}: exists, skip")
        return
    n_ep = int(np.load(os.path.join(PSD_DIR, night + "_psd.npz"))["power"].shape[0])
    mffs = raw_files_for_night(night)
    segs = []
    for mff in mffs:
        binp = os.path.join(mff, "signal1.bin")
        d = read_mff_ref_channels(binp)
        segs.append(d)
    data = np.concatenate(segs, axis=1) if len(segs) > 1 else segs[0]
    del segs
    n_total = data.shape[1]
    log(f"{night}: n_ep={n_ep}, segments={[os.path.basename(m) for m in mffs]}, raw_samples={n_total}, "
        f"read {time.time()-t0:.0f}s")

    nper = int(NPERSEG_S * SF)
    bnames = list(BANDS.keys())
    arrs = {f"{k}_ref": np.zeros(n_ep, dtype=np.float32) for k in bnames}
    for e in range(n_ep):
        s0 = e * EP_RAW
        s1 = s0 + EP_RAW
        if s0 >= n_total:
            break
        x = data[:, s0:min(s1, n_total)]
        if x.shape[1] < EP_RAW:
            x = np.pad(x, ((0, 0), (0, EP_RAW - x.shape[1])), mode="edge")
        f, P = welch(x, fs=SF, nperseg=nper, noverlap=int(nper * OVERLAP),
                     window="hann", detrend="linear", scaling="density", axis=-1)
        df = f[1] - f[0]
        for k, (lo, hi) in BANDS.items():
            m = (f >= lo) & (f <= hi)
            bp = P[:, m].sum(axis=1) * df
            arrs[f"{k}_ref"][e] = float(np.median(bp))
        if e % 200 == 0:
            log(f"    {night} ep {e}/{n_ep} ({time.time()-t0:.0f}s) emg30_45_ref={arrs['emg30_45_ref'][e]:.3g} uV2")
    del data
    np.savez_compressed(out_path, n_ep=np.int32(n_ep), **arrs)
    log(f"{night}: saved ({n_ep} epochs, {time.time()-t0:.0f}s)")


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
    nights = list_nights()
    todo = [n for i, n in enumerate(nights) if i % wn == wi]
    if args.only:
        todo = [n for n in todo if args.only in n]
    log_path = os.path.join(LOG_DIR, f"raw_emg_worker_{wi}.log")

    def log(msg):
        line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
        print(line, flush=True)
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    log(f"worker {wi}/{wn}: {len(todo)} nights")
    for n in todo:
        try:
            process_night(n, log)
        except Exception:
            import traceback
            traceback.print_exc()
    log("done")


if __name__ == "__main__":
    main()
