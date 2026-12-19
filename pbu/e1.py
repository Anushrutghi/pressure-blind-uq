"""E1 topology-preserving filter (pre-registered in limitations_log.md, 2026-12-16).

Usage: python -m pbu.e1 --split calibration --workers 3
Output: results/e1/e1_flags__<split>.parquet  (uid, e1_member, sm_match, cn_equal, status, error)
"""
import argparse, time
from multiprocessing import Pool
import numpy as np
import pandas as pd

from . import ROOT, registry
from .data import load_records
from .splits import select

OUT = ROOT / "results" / "e1"


def _structure(r):
    from pymatgen.core import Structure, Lattice
    return Structure(Lattice(r.cell), r.numbers.tolist(), r.positions, coords_are_cartesian=True)


def _cn(s):
    from pymatgen.analysis.local_env import CrystalNN
    cnn = CrystalNN()
    return sorted(cnn.get_cn(s, i) for i in range(len(s)))


def _check(args):
    ref, frames = args  # ref: Record at 0 GPa; frames: Records at P > 0
    from pymatgen.analysis.structure_matcher import StructureMatcher
    sm = StructureMatcher(ltol=0.2, stol=0.3, angle_tol=5, scale=True, primitive_cell=False)
    out = [dict(uid=ref.uid, e1_member=True, sm_match=True, cn_equal=True, status="ok", error=None)]
    try:
        s0 = _structure(ref); cn0 = _cn(s0)
    except Exception as ex:
        out[0].update(status="failed", error=f"ref: {type(ex).__name__}: {ex}"[:300])
        return out + [dict(uid=f.uid, e1_member=False, sm_match=None, cn_equal=None, status="failed",
                           error="reference structure failed") for f in frames]
    for f in frames:
        try:
            s = _structure(f)
            m = bool(sm.fit(s0, s))
            c = bool(_cn(s) == cn0) if m else False
            out.append(dict(uid=f.uid, e1_member=m and c, sm_match=m, cn_equal=c, status="ok", error=None))
        except Exception as ex:
            out.append(dict(uid=f.uid, e1_member=False, sm_match=None, cn_equal=None, status="failed",
                            error=f"{type(ex).__name__}: {ex}"[:300]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="calibration")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    recs = select(load_records(), a.split)
    by_mat = {}
    for r in recs:
        by_mat.setdefault(r.mat_id, []).append(r)
    jobs = []
    for m, rs in by_mat.items():
        ref = [r for r in rs if r.p_target_gpa == 0]
        if not ref:
            continue
        jobs.append((ref[0], [r for r in rs if r.p_target_gpa > 0]))
    t0 = time.time(); rows = []
    with Pool(a.workers) as pool:
        for k, res in enumerate(pool.imap_unordered(_check, jobs, chunksize=8), 1):
            rows.extend(res)
            if k % 500 == 0:
                print(f"e1 {k}/{len(jobs)} materials {time.time()-t0:.0f}s", flush=True)
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"e1_flags__{a.split}.parquet"
    df.to_parquet(out, index=False)
    registry.log("run", stage=1, task="e1_topology_filter", split_id=a.split, n_structures=len(df),
                 n_e1=int(df.e1_member.sum()), n_failed=int((df.status == "failed").sum()),
                 output=str(out.relative_to(ROOT)), runtime_s=time.time() - t0, status="ok")
    print(df.groupby(df.uid.str[-3:]).e1_member.mean())


if __name__ == "__main__":
    main()
