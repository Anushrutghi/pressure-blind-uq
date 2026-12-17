"""Compute the compression-novelty shortfall δ (definitions §6) for every structure in a split.

Usage: python -m pbu.delta --split calibration --reference mptrj [--grid]
Output: results/delta/delta__<reference>__<split>.parquet
--grid also computes the pre-registered S5 sensitivity grid (written separately).
"""
import argparse, itertools, time
import numpy as np
import pandas as pd

from . import ROOT, registry
from .data import load_records
from .splits import select
from .signal import PRIMARY, delta
from .reference import load_q_reference

OUT = ROOT / "results" / "delta"
GRID = {"q_percentile": [0.5, 1.0, 2.0, 5.0], "radius_A": [5.0, 6.0, 7.0],
        "min_pair_samples": [30, 50, 100], "fallback_factor": [0.85, 0.9, 0.95]}


def compute(recs, ref_name, settings):
    q = load_q_reference(ref_name, settings["q_percentile"], settings["radius_A"], settings["min_pair_samples"])
    rows = []
    for r in recs:
        try:
            _, dmax, dmean, fb = delta(r.to_atoms(), q, settings)
            rows.append(dict(uid=r.uid, delta_max=dmax, delta_mean=dmean, used_fallback=fb, status="ok", error=None))
        except Exception as ex:
            rows.append(dict(uid=r.uid, delta_max=np.nan, delta_mean=np.nan, used_fallback=None,
                             status="failed", error=f"{type(ex).__name__}: {ex}"[:300]))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="calibration")
    ap.add_argument("--reference", default="mptrj")
    ap.add_argument("--grid", action="store_true")
    a = ap.parse_args()
    recs = select(load_records(), a.split)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    df = compute(recs, a.reference, PRIMARY)
    out = OUT / f"delta__{a.reference}__{a.split}.parquet"
    df.to_parquet(out, index=False)
    registry.log("run", stage=1, task="delta_primary", reference=a.reference, split_id=a.split, settings=PRIMARY,
                 n_structures=len(df), n_failed=int((df.status == "failed").sum()),
                 frac_fallback=float(df.used_fallback.mean()), output=str(out.relative_to(ROOT)),
                 runtime_s=time.time() - t0, status="ok")
    print(df.describe())
    if a.grid:
        parts = []
        for vals in itertools.product(*GRID.values()):
            st = dict(zip(GRID.keys(), vals))
            d = compute(recs, a.reference, st)
            for k, v in st.items():
                d[k] = v
            parts.append(d)
        g = pd.concat(parts, ignore_index=True)
        gout = OUT / f"delta_grid__{a.reference}__{a.split}.parquet"
        g.to_parquet(gout, index=False)
        registry.log("run", stage=1, task="delta_sensitivity_grid", reference=a.reference, split_id=a.split,
                     n_cells=len(parts), output=str(gout.relative_to(ROOT)), runtime_s=time.time() - t0, status="ok")


if __name__ == "__main__":
    main()
