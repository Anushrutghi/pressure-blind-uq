"""Write label-free structure sets (uid, numbers, positions, cell) for scoring. No DFT label is written.
  python -m research.ext.make_sets alex_test | alex_cal_sub | mptrj_ref
"""
import sys, pickle, numpy as np
from pbu import ROOT
OUT = ROOT / "research/ext/sets"; OUT.mkdir(parents=True, exist_ok=True)
def dump(name, rows):
    pickle.dump(rows, open(OUT / f"{name}.pkl", "wb")); print(name, len(rows), "structures", round(np.mean([len(r["numbers"]) for r in rows]), 1), "atoms mean")
def alex(split, n_mats=None, seed=20261230):
    from pbu.data import load_records
    from pbu.splits import select
    recs = select(load_records(), split)
    if n_mats:
        mats = sorted({r.mat_id for r in recs}); keep = set(np.random.default_rng(seed).choice(mats, n_mats, replace=False)); recs = [r for r in recs if r.mat_id in keep]
    return [dict(uid=r.uid, numbers=np.asarray(r.numbers), positions=r.positions, cell=r.cell) for r in recs]
def main(which):
    if which == "alex_test": dump(which, alex("test"))
    elif which == "alex_cal": dump(which, alex("calibration"))
    elif which == "mptrj_ref":
        from pbu.latent import _sample_mptrj        # same 5,000 frames and seed as the frozen MACE reference
        dump(which, [dict(uid=f"ref{i}", numbers=np.array(f["numbers"]), positions=np.array(f["positions"]), cell=np.array(f["cell"]).reshape(3, 3)) for i, f in enumerate(_sample_mptrj())])
if __name__ == "__main__": main(sys.argv[1])
