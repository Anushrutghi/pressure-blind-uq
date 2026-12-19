"""Training-set pair-distance reference for signal δ (definitions.md §6).

Streams a model's training frames and accumulates, per unordered element pair, a histogram
of interatomic distances < 7 Å (the largest radius in the S5 grid) with 0.005 Å bins.
Percentiles for every pre-registered setting (0.5/1/2/5) are read off the histogram.

Usage: python -m pbu.reference --name mptrj --parquet data/raw/mptrj/*.parquet
Output: results/reference/<name>_pairhist.npz  (+ registry line)
"""
import argparse, glob, time
import numpy as np
from multiprocessing import Pool

from . import ROOT, registry

RMAX, BIN = 7.0, 0.005
NB = int(RMAX / BIN)
ZMAX = 100          # covers Z <= 99 (MPtrj/OMat max Z = 94)
OUT = ROOT / "results" / "reference"


def _pid(z1, z2):
    a, b = (z1, z2) if z1 <= z2 else (z2, z1)
    return a * ZMAX + b


def _frame_keys(args):
    """Return flat histogram keys pair_id * NB + bin for one frame (unordered pairs, each once)."""
    numbers, positions, cell = args
    from ase import Atoms
    from ase.neighborlist import neighbor_list
    at = Atoms(numbers=numbers, positions=positions, cell=cell, pbc=True)
    i, j, d, S = neighbor_list("ijdS", at, RMAX)
    keep = (i < j) | ((i == j) & ((S[:, 0] > 0) | ((S[:, 0] == 0) & ((S[:, 1] > 0) | ((S[:, 1] == 0) & (S[:, 2] > 0))))))
    i, j, d = i[keep], j[keep], d[keep]
    Z = np.asarray(numbers)
    z1, z2 = Z[i], Z[j]
    pid = np.minimum(z1, z2) * ZMAX + np.maximum(z1, z2)
    b = np.minimum((d / BIN).astype(np.int64), NB - 1)
    return (pid * NB + b).astype(np.int64)


def _batches(paths, chunk, n_frames=None, seed=20261216):
    """Yield column dicts. With n_frames, a uniform random sample without replacement over all shards."""
    import pyarrow.parquet as pq
    cols = ["numbers", "positions", "cell"]
    if n_frames is None:
        for path in paths:
            for batch in pq.ParquetFile(path).iter_batches(batch_size=chunk, columns=cols):
                yield batch.to_pydict()
        return
    sizes = [pq.ParquetFile(p).metadata.num_rows for p in paths]
    off = np.cumsum([0] + sizes)
    pick = np.sort(np.random.default_rng(seed).choice(off[-1], size=n_frames, replace=False))
    for k, p in enumerate(paths):
        sel = pick[(pick >= off[k]) & (pick < off[k + 1])] - off[k]
        if len(sel) == 0:
            continue
        t = pq.read_table(p, columns=cols)
        for a in range(0, len(sel), chunk):
            yield t.take(sel[a:a + chunk]).to_pydict()


def _batches_aselmdb(paths, chunk, n_frames=None, seed=20261216):
    """OMat24-style ASE-LMDB files (zlib-compressed JSON rows, numeric keys). Uniform sample over all files."""
    import lmdb, zlib, json
    envs = [lmdb.open(p, readonly=True, lock=False, subdir=False) for p in paths]
    keys = []
    for k, env in enumerate(envs):
        with env.begin() as tx:
            keys += [(k, key) for key, _ in tx.cursor() if key.isdigit()]
    idx = np.arange(len(keys))
    if n_frames is not None:
        idx = np.sort(np.random.default_rng(seed).choice(len(keys), size=n_frames, replace=False))
    for a in range(0, len(idx), chunk):
        cols = {"numbers": [], "positions": [], "cell": []}
        for i in idx[a:a + chunk]:
            k, key = keys[i]
            with envs[k].begin() as tx:
                d = json.loads(zlib.decompress(tx.get(key)))
            cols["numbers"].append(d["numbers"]); cols["positions"].append(d["positions"]); cols["cell"].append(d["cell"])
        yield cols


def build(paths, name, workers=4, chunk=20000, n_frames=None, seed=20261216, halves=False):
    size = ZMAX * ZMAX * NB
    H = np.zeros(size, dtype=np.int64)          # dense histogram, ~110 MB
    H2 = np.zeros(size, dtype=np.int64) if halves else None   # second half, for the stability check
    nframes, t0 = 0, time.time()
    half_rng = np.random.default_rng(seed + 1)
    with Pool(workers) as pool:
        src = _batches_aselmdb if paths[0].endswith(".aselmdb") else _batches
        for cols in src(paths, chunk, n_frames, seed):
            if True:  # (kept indentation)
                jobs = [(np.array(n), np.array(p, dtype=float), np.array(c, dtype=float).reshape(3, 3))
                        for n, p, c in zip(cols["numbers"], cols["positions"], cols["cell"])]
                res = list(pool.imap(_frame_keys, jobs, chunksize=64))
                if halves:   # random per-frame assignment to two halves (seed+1); frames of one trajectory may fall in both
                    m = half_rng.random(len(res)) < 0.5
                    H += np.bincount(np.concatenate([r for r, a in zip(res, m) if a] or [np.zeros(0, np.int64)]), minlength=size)
                    H2 += np.bincount(np.concatenate([r for r, a in zip(res, m) if not a] or [np.zeros(0, np.int64)]), minlength=size)
                else:
                    H += np.bincount(np.concatenate(res), minlength=size)
                nframes += len(jobs)
                print(f"{name}: {nframes} frames, {time.time()-t0:.0f}s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    stab = None
    if halves:
        for tag, h in (("halfA", H), ("halfB", H2)):
            h = h.reshape(ZMAX * ZMAX, NB); k = np.flatnonzero(h.sum(axis=1))
            np.savez_compressed(OUT / f"{name}_{tag}_pairhist.npz", pair_ids=k, hist=h[k], bin=BIN, rmax=RMAX, zmax=ZMAX)
        qa, qb = load_q_reference(f"{name}_halfA"), load_q_reference(f"{name}_halfB")
        common = sorted(set(qa) & set(qb))
        dq = np.array([abs(qa[c][0] - qb[c][0]) for c in common])
        stab = dict(n_common_pairs=len(common), max_abs_dq_A=float(dq.max()) if len(dq) else None,
                    p95_abs_dq_A=float(np.percentile(dq, 95)) if len(dq) else None,
                    frac_dq_gt_0p05A=float((dq > 0.05).mean()) if len(dq) else None)
        print("stability (two halves):", stab, flush=True)
        H = H + H2
    H = H.reshape(ZMAX * ZMAX, NB)
    keys = np.flatnonzero(H.sum(axis=1))
    out = OUT / f"{name}_pairhist.npz"
    np.savez_compressed(out, pair_ids=keys, hist=H[keys], bin=BIN, rmax=RMAX, zmax=ZMAX, nframes=nframes)
    registry.log("run", stage=1, task="reference_pair_histogram", dataset_source=name,
                 inputs=[str(p) for p in paths], n_frames=nframes, n_frames_requested=n_frames, sample_seed=seed,
                 n_pairs=len(keys), stability_two_halves=stab,
                 output=str(out.relative_to(ROOT)), runtime_s=time.time() - t0, status="ok")
    return out


def load_q_reference(name, q_percentile=1.0, radius_A=6.0, min_pair_samples=50):
    """Return {pair_key: (q_ab, n)} in the format pbu.signal expects."""
    f = np.load(OUT / f"{name}_pairhist.npz")
    keys, H, binw = f["pair_ids"], f["hist"], float(f["bin"])
    nb = int(radius_A / binw)
    out = {}
    for k, h in zip(keys, H):
        h = h[:nb]
        n = int(h.sum())
        if n < min_pair_samples:
            continue
        c = np.cumsum(h)
        idx = int(np.searchsorted(c, q_percentile / 100.0 * n))
        out[(int(k // ZMAX), int(k % ZMAX))] = ((idx + 0.5) * binw, n)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--parquet", nargs="+", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--n-frames", type=int, default=None)
    ap.add_argument("--chunk", type=int, default=20000)
    ap.add_argument("--halves", action="store_true")
    a = ap.parse_args()
    paths = sorted(p for g in a.parquet for p in glob.glob(g))
    build(paths, a.name, workers=a.workers, chunk=a.chunk, n_frames=a.n_frames, halves=a.halves)
