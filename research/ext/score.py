"""Label-blind scoring. Input: sets/<set>.pkl (no labels). Output: scores/<model>__<set>/part_*.npz (resumable).
  python research/ext/score.py <model> <set> [--worker W N] [--ref] [--desc]
--ref stores per-atom descriptors (latent reference). --desc adds u_lat against that model's own reference.
u_lat: mean Euclidean distance to the k=5 nearest same-element reference atoms; max and mean over atoms (as frozen for MACE medium).
"""
import argparse, pickle, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; EXT = ROOT / "research/ext"; K = 5; CHUNK = 250
MACE = {"mace_small": "2023-12-10-mace-128-L0_energy_epoch-249.model", "mace_medium": "20231203mace128L1_epoch199model", "mace_large": "MACE_MPtrj_2022.9.model", "mace_omat": "mace-omat-0-medium.model"}
REF = {"mace_omat": "omat_ref"}                     # every other model uses the MPtrj reference
def model(name, desc):
    import torch
    if name == "chgnet":
        from chgnet.model import CHGNet
        from pymatgen.core import Structure, Lattice
        m = CHGNet.load(use_device="cpu", verbose=False)
        def f(r):
            s = Structure(Lattice(r["cell"]), r["numbers"], r["positions"], coords_are_cartesian=True)
            o = m.predict_structure(s, return_atom_feas=desc)
            return float(o["e"]) * len(s), np.asarray(o["f"], float), np.asarray(o["s"], float), np.asarray(o["atom_fea"]) if desc else None
        return f
    from mace.calculators import MACECalculator
    from ase import Atoms
    c = MACECalculator(model_paths=str(Path.home() / ".cache/mace" / MACE[name]), device="cpu", default_dtype="float32")
    def f(r):
        a = Atoms(numbers=r["numbers"], positions=r["positions"], cell=r["cell"], pbc=True); a.calc = c
        E = a.get_potential_energy(); F = a.get_forces(); S = a.get_stress(voigt=False) * 160.21766208
        return float(E), F, S, c.get_descriptors(a, invariants_only=True) if desc else None
    return f
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("model"); ap.add_argument("set"); ap.add_argument("--worker", nargs=2, type=int, default=[0, 1]); ap.add_argument("--ref", action="store_true"); ap.add_argument("--desc", action="store_true"); ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args(); import torch; torch.set_num_threads(a.threads)
    rows = pickle.load(open(EXT / f"sets/{a.set}.pkl", "rb")); out = EXT / f"scores/{a.model}__{a.set}"; out.mkdir(parents=True, exist_ok=True)
    f = model(a.model, a.ref or a.desc); nn = None
    if a.desc:
        from sklearn.neighbors import NearestNeighbors
        ps = sorted((EXT / f"scores/{a.model}__{REF.get(a.model, 'mptrj_ref')}").glob("part_*.npz")); Z = np.concatenate([np.load(p)["Z"] for p in ps]); D = np.concatenate([np.load(p)["desc"] for p in ps])
        nn = {z: NearestNeighbors(n_neighbors=K).fit(D[Z == z]) for z in np.unique(Z) if (Z == z).sum() >= K}
    t0 = time.time(); w, n = a.worker
    for c0 in range(0, len(rows), CHUNK):
        if (c0 // CHUNK) % n != w or (out / f"part_{c0//CHUNK:04d}.npz").exists(): continue
        uid, E, S, Fs, u1, u2, err, DD, ZZ, na = [], [], [], [], [], [], [], [], [], []
        for r in rows[c0:c0 + CHUNK]:
            N = len(r["numbers"]); e, s, F, ua, er, d = np.nan, np.full((3, 3), np.nan), np.full((N, 3), np.nan), np.full(N, np.nan), "", None
            try:
                e, F, s, d = f(r)
                if nn is not None:
                    ua = np.full(N, np.inf)
                    for z in np.unique(r["numbers"]):
                        if z in nn: m = r["numbers"] == z; ua[m] = nn[z].kneighbors(d[m])[0].mean(1)
            except Exception as ex: er = f"{type(ex).__name__}: {ex}"[:200]      # recorded, never dropped
            uid.append(r["uid"]); E.append(e); S.append(s); Fs.append(F); u1.append(ua.max()); u2.append(ua[np.isfinite(ua)].mean() if np.isfinite(ua).any() else np.inf); err.append(er); na.append(N)
            if a.ref and d is not None: DD.append(d.astype(np.float32)); ZZ.append(r["numbers"])
        kw = dict(desc=np.concatenate(DD), Z=np.concatenate(ZZ)) if a.ref else {}
        tmp = out / f"tmp_{w}.npz"; np.savez_compressed(tmp, uid=np.array(uid), E=E, S=S, F=np.concatenate(Fs).astype(np.float32), n=na, u_max=u1, u_mean=u2, err=np.array(err), **kw); tmp.rename(out / f"part_{c0//CHUNK:04d}.npz")
        print(a.model, a.set, c0 + CHUNK, "/", len(rows), f"{time.time()-t0:.0f}s", "failed", sum(bool(x) for x in err), flush=True)
    print("DONE", a.model, a.set, w, flush=True)
if __name__ == "__main__": main()
