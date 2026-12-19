"""MACE-MP-0 uncertainty: element-conditioned latent distance (u^lat) and head-seed variance (V^seed).

Settings are pre-registered in limitations_log.md (2026-12-16); do not change them here.

Step 1  reference : python -m pbu.latent reference      -> results/latent/mace_ref.npz
Step 2  score     : python -m pbu.latent score --split calibration
                    -> results/latent/mace_mp_0_medium__<split>__uncertainty.parquet
"""
import argparse, glob, time
import numpy as np
import pandas as pd

from . import ROOT, registry

SEED = 20261216
N_REF = 5000
K_NN = 5
K_HEADS = 5
OUT = ROOT / "results" / "latent"


def _calc():
    from mace.calculators import mace_mp
    return mace_mp(model="medium", device="cpu", default_dtype="float64")


def _sample_mptrj(n=N_REF, seed=SEED):
    import pyarrow.parquet as pq
    paths = sorted(glob.glob(str(ROOT / "data/raw/mptrj/*.parquet")))
    sizes = [pq.ParquetFile(p).metadata.num_rows for p in paths]
    offsets = np.cumsum([0] + sizes)
    pick = np.sort(np.random.default_rng(seed).choice(offsets[-1], size=n, replace=False))
    frames = []
    for k, p in enumerate(paths):
        sel = pick[(pick >= offsets[k]) & (pick < offsets[k + 1])] - offsets[k]
        if len(sel) == 0:
            continue
        t = pq.read_table(p, columns=["numbers", "positions", "cell", "energy", "num_atoms", "mp_id"]).take(sel)
        frames.extend(t.to_pylist())
    return frames


def build_reference():
    from ase import Atoms
    calc = _calc()
    frames = _sample_mptrj()
    t0 = time.time()
    desc, Z, struct_desc, e_pa, ids = [], [], [], [], []
    for k, f in enumerate(frames, 1):
        a = Atoms(numbers=f["numbers"], positions=np.array(f["positions"]), cell=np.array(f["cell"]).reshape(3, 3), pbc=True)
        d = calc.get_descriptors(a, invariants_only=True)
        desc.append(d); Z.append(np.asarray(f["numbers"]))
        struct_desc.append(d.mean(axis=0)); e_pa.append(f["energy"] / f["num_atoms"]); ids.append(f["mp_id"])
        if k % 250 == 0:
            print(f"reference {k}/{len(frames)} {time.time()-t0:.0f}s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "mace_ref.npz"
    np.savez_compressed(out, desc=np.concatenate(desc), Z=np.concatenate(Z),
                        struct_desc=np.array(struct_desc), e_pa=np.array(e_pa), mp_id=np.array(ids))
    registry.log("run", stage=1, task="mace_latent_reference", model="mace_mp_0_medium", dataset_source="mptrj",
                 n_frames=len(frames), seed=SEED, output=str(out.relative_to(ROOT)), runtime_s=time.time() - t0, status="ok")


def _fit_heads(X, y):
    import torch
    X = torch.tensor(X, dtype=torch.float32); y = torch.tensor(y, dtype=torch.float32)[:, None]
    heads = []
    for s in range(K_HEADS):
        torch.manual_seed(s)
        h = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 64), torch.nn.SiLU(), torch.nn.Linear(64, 1))
        opt = torch.optim.Adam(h.parameters(), 1e-3)
        for _ in range(2000):
            opt.zero_grad(); loss = ((h(X) - y) ** 2).mean(); loss.backward(); opt.step()
        heads.append(h.eval())
    return heads


def score(split):
    import torch
    from sklearn.neighbors import NearestNeighbors
    from .data import load_records
    from .splits import select
    ref = np.load(OUT / "mace_ref.npz")
    nn_by_Z = {z: NearestNeighbors(n_neighbors=K_NN).fit(ref["desc"][ref["Z"] == z])
               for z in np.unique(ref["Z"]) if (ref["Z"] == z).sum() >= K_NN}
    heads = _fit_heads(ref["struct_desc"], ref["e_pa"])
    calc = _calc()
    recs = select(load_records(), split)
    rows, t0 = [], time.time()
    for k, r in enumerate(recs, 1):
        row = dict(uid=r.uid, status="ok", error=None)
        try:
            d = calc.get_descriptors(r.to_atoms(), invariants_only=True)
            ua = np.full(len(d), np.inf); missing = []
            for z in np.unique(r.numbers):
                m = r.numbers == z
                if z in nn_by_Z:
                    ua[m] = nn_by_Z[z].kneighbors(d[m])[0].mean(axis=1)
                else:
                    missing.append(int(z))
            with torch.no_grad():
                preds = np.array([h(torch.tensor(d.mean(0)[None], dtype=torch.float32)).item() for h in heads])
            row.update(u_lat_max=float(ua.max()), u_lat_mean=float(ua[np.isfinite(ua)].mean()) if np.isfinite(ua).any() else np.inf,
                       u_lat_missing_elements=",".join(map(str, missing)) or None,
                       v_seed=float(preds.var()), head_mean_e_pa=float(preds.mean()))
        except Exception as ex:   # never drop silently
            row.update(status="failed", error=f"{type(ex).__name__}: {ex}"[:300], u_lat_max=np.nan, u_lat_mean=np.nan,
                       u_lat_missing_elements=None, v_seed=np.nan, head_mean_e_pa=np.nan)
        rows.append(row)
        if k % 2000 == 0:
            print(f"score {k}/{len(recs)} {time.time()-t0:.0f}s", flush=True)
    df = pd.DataFrame(rows)
    out = OUT / f"mace_mp_0_medium__{split}__uncertainty.parquet"
    df.to_parquet(out, index=False)
    registry.log("run", stage=1, task="mace_uncertainty_scores", model="mace_mp_0_medium", split_id=split,
                 n_structures=len(df), n_failed=int((df.status == "failed").sum()),
                 n_missing_element=int(df.u_lat_missing_elements.notna().sum()),
                 output=str(out.relative_to(ROOT)), runtime_s=time.time() - t0, status="ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["reference", "score"])
    ap.add_argument("--split", default="calibration")
    a = ap.parse_args()
    build_reference() if a.step == "reference" else score(a.split)
