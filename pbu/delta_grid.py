"""Fast S5 sensitivity grid for δ (full factorial, 108 cells): identical values to pbu.delta --grid, computed with one
neighbour search per (structure, radius) instead of one per (structure, cell).

Usage: python -m pbu.delta_grid --split calibration --reference mptrj [--workers 4] [--verify 300]
Output: results/delta/delta_grid__<reference>__<split>.parquet (same columns as pbu.delta --grid)
"""
import argparse, itertools, time
from multiprocessing import Pool
import numpy as np
import pandas as pd

from . import ROOT, registry
from .data import load_records
from .splits import select
from .delta import GRID, OUT, compute
from .reference import load_q_reference
from .signal import _covalent_radius

_Q = {}   # (radius, q_percentile, min_samples) -> q_ref dict; built per worker


def _init(ref):
    for r, qp, ms in itertools.product(GRID["radius_A"], GRID["q_percentile"], GRID["min_pair_samples"]):
        _Q[(r, qp, ms)] = load_q_reference(ref, qp, r, ms)


def _one(rec):
    from ase.neighborlist import neighbor_list
    out = []
    try:
        atoms = rec.to_atoms(); Z = atoms.numbers; nat = len(atoms)
        for r in GRID["radius_A"]:
            i, j, d = neighbor_list("ijd", atoms, r)
            a, b = np.minimum(Z[i], Z[j]), np.maximum(Z[i], Z[j])
            pairs = sorted(set(zip(a.tolist(), b.tolist())))
            inv = {p: n for n, p in enumerate(pairs)}
            pid = np.array([inv[p] for p in zip(a.tolist(), b.tolist())], dtype=int)
            cov = np.array([_covalent_radius(p[0]) + _covalent_radius(p[1]) for p in pairs])
            for qp, ms, ff in itertools.product(GRID["q_percentile"], GRID["min_pair_samples"], GRID["fallback_factor"]):
                qref = _Q[(r, qp, ms)]
                fb = np.array([p not in qref for p in pairs], dtype=bool)
                q = np.array([qref[p][0] if p in qref else ff * c for p, c in zip(pairs, cov)])
                s = np.maximum(0.0, 1.0 - d / q[pid]) if len(d) else np.zeros(0)
                di = np.zeros(nat); np.maximum.at(di, i, s)
                out.append(dict(uid=rec.uid, delta_max=float(di.max() if nat else 0.0), delta_mean=float(di.mean() if nat else 0.0),
                                used_fallback=bool(fb[np.unique(pid)].any()) if len(pid) else False, status="ok", error=None,
                                q_percentile=qp, radius_A=r, min_pair_samples=ms, fallback_factor=ff))
    except Exception as ex:   # never drop silently: one failed row per cell
        out = [dict(uid=rec.uid, delta_max=np.nan, delta_mean=np.nan, used_fallback=None, status="failed",
                    error=f"{type(ex).__name__}: {ex}"[:300], q_percentile=qp, radius_A=r, min_pair_samples=ms, fallback_factor=ff)
               for qp, r, ms, ff in itertools.product(*GRID.values())]
    return out


def run(recs, ref, workers):
    with Pool(workers, initializer=_init, initargs=(ref,)) as pool:
        rows = [row for part in pool.imap(_one, recs, chunksize=50) for row in part]
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="calibration"); ap.add_argument("--reference", default="mptrj")
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--verify", type=int, default=0)
    a = ap.parse_args()
    recs = select(load_records(), a.split)
    if a.verify:   # exactness check against the slow reference implementation, on random structures and all 108 cells
        rng = np.random.default_rng(0); sub = [recs[k] for k in rng.choice(len(recs), a.verify, replace=False)]
        fast = run(sub, a.reference, a.workers); worst = 0.0
        for vals in itertools.product(*GRID.values()):
            st = dict(zip(GRID.keys(), vals))
            slow = compute(sub, a.reference, st).set_index("uid")
            f = fast[(fast.q_percentile == st["q_percentile"]) & (fast.radius_A == st["radius_A"])
                     & (fast.min_pair_samples == st["min_pair_samples"]) & (fast.fallback_factor == st["fallback_factor"])].set_index("uid")
            for c in ("delta_max", "delta_mean"):
                worst = max(worst, float(np.nanmax(np.abs(f.loc[slow.index, c].to_numpy() - slow[c].to_numpy()))))
            assert (f.loc[slow.index, "used_fallback"].to_numpy() == slow.used_fallback.to_numpy()).all(), st
        print(f"VERIFY {a.verify} structures x 108 cells: max |fast - slow| = {worst:.3e}")
        assert worst < 1e-12, "fast grid disagrees with reference implementation"
        return
    t0 = time.time()
    g = run(recs, a.reference, a.workers)
    gout = OUT / f"delta_grid__{a.reference}__{a.split}.parquet"
    g.to_parquet(gout, index=False)
    registry.log("run", stage=3, task="delta_sensitivity_grid", reference=a.reference, split_id=a.split, n_cells=108,
                 n_rows=len(g), n_failed=int((g.status == "failed").sum()), implementation="pbu.delta_grid (verified equal to pbu.delta --grid)",
                 output=str(gout.relative_to(ROOT)), runtime_s=time.time() - t0, status="ok")
    print("wrote", gout, len(g), "rows", f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
