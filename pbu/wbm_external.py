"""E005: external DFT reference. MACE-MP-0 energy, u_lat, V_seed and δ on WBM-MatPES pressure sets (MatPES PBE
settings, DFT-relaxed at 25–150 GPa), restricted to chemical systems in the v6 TEST split. Same materials as
Alexandria-HP, but different DFT settings and independently re-relaxed geometries: a label-robustness check, not
independent materials.

Label: enthalpy per atom. H_pred = E_MACE + P·V on the DFT-relaxed structure; H_dft = entry energy (enthalpy).
Checkpointed every 1,000 structures to research/results/wbm/part_*.parquet.

Usage: PYTHONPATH=. python -m pbu.wbm_external run [--limit N]
"""
import argparse, bz2, json, time
from pathlib import Path
import numpy as np
import pandas as pd

from . import ROOT, registry
from .splits import load_assignment
from .latent import OUT as LAT, K_NN, _fit_heads, _calc
from .signal import delta, PRIMARY
from .reference import load_q_reference

WBM = ROOT / "data/raw/wbm_matpes"
OUTD = ROOT / "research/results/wbm"
GPA_TO_EV_A3 = 1 / 160.21766208


def entries():
    from pymatgen.core import Structure
    assign = load_assignment(); rows = []
    for f in sorted(WBM.glob("matpes_P*_test_00000.json.bz2")):
        with bz2.open(f, "rt") as fh:
            for e in json.load(fh)["entries"]:
                d = e["data"]; cs = "-".join(sorted(d["elements"]))
                rows.append(dict(mat_id=d["mat_id"], chemsys=cs, split=assign.get(cs, "absent"), p=float(d["pressure_GPa"]),
                                 H_dft=float(e["energy"]), nsites=int(d["nsites"]), struct=e["structure"]))
    return rows


def run(limit=None):
    import torch
    from sklearn.neighbors import NearestNeighbors
    from pymatgen.core import Structure
    from pymatgen.io.ase import AseAtomsAdaptor
    OUTD.mkdir(parents=True, exist_ok=True)
    allrows = entries()
    split_counts = pd.Series([r["split"] for r in allrows]).value_counts().to_dict()
    rows = [r for r in allrows if r["split"] == "test"]
    if limit:
        rows = rows[:limit]
    print("WBM entries by split:", split_counts, "→ scoring", len(rows), flush=True)
    done = set()
    for p in OUTD.glob("part_*.parquet"):
        done |= set(pd.read_parquet(p, columns=["key"]).key)
    ref = np.load(LAT / "mace_ref.npz")
    nn_by_Z = {z: NearestNeighbors(n_neighbors=K_NN).fit(ref["desc"][ref["Z"] == z])
               for z in np.unique(ref["Z"]) if (ref["Z"] == z).sum() >= K_NN}
    heads = _fit_heads(ref["struct_desc"], ref["e_pa"])
    q = load_q_reference("mptrj", PRIMARY["q_percentile"], PRIMARY["radius_A"], PRIMARY["min_pair_samples"])
    calc = _calc(); buf = []; t0 = time.time(); k0 = len(done)
    part = len(list(OUTD.glob("part_*.parquet")))
    for k, r in enumerate(rows, 1):
        key = f"{r['mat_id']}@{int(r['p'])}"
        if key in done:
            continue
        out = dict(key=key, mat_id=r["mat_id"], chemsys=r["chemsys"], p=r["p"], natoms=r["nsites"], H_dft=r["H_dft"], status="ok", error=None)
        try:
            at = AseAtomsAdaptor.get_atoms(Structure.from_dict(r["struct"])); at.calc = calc
            E = at.get_potential_energy(); V = at.get_volume()
            out.update(E_pred=float(E), vol=float(V), H_pred=float(E + r["p"] * GPA_TO_EV_A3 * V))
            d = calc.get_descriptors(at, invariants_only=True); Z = at.numbers
            ua = np.full(len(d), np.inf)
            for z in np.unique(Z):
                if z in nn_by_Z:
                    ua[Z == z] = nn_by_Z[z].kneighbors(d[Z == z])[0].mean(axis=1)
            with torch.no_grad():
                pr = np.array([h(torch.tensor(d.mean(0)[None], dtype=torch.float32)).item() for h in heads])
            out.update(u_lat_max=float(ua.max()), v_seed=float(pr.var()))
            out["delta_max_mptrj"] = float(delta(at, q, PRIMARY)[1])
        except Exception as ex:   # never drop silently
            out.update(status="failed", error=f"{type(ex).__name__}: {ex}"[:300])
        buf.append(out)
        if len(buf) >= 1000:
            pd.DataFrame(buf).to_parquet(OUTD / f"part_{part:03d}.parquet", index=False); part += 1; buf = []
            print(f"{k}/{len(rows)} {time.time()-t0:.0f}s", flush=True)
    if buf:
        pd.DataFrame(buf).to_parquet(OUTD / f"part_{part:03d}.parquet", index=False)
    df = pd.concat([pd.read_parquet(p) for p in sorted(OUTD.glob("part_*.parquet"))])
    df.to_parquet(OUTD / "wbm_test_mace.parquet", index=False)
    registry.log("run", stage=4, task="v7_E005_wbm_mace", model="mace_mp_0_medium", split_id="test",
                 n_structures=len(df), n_failed=int((df.status == "failed").sum()),
                 output="research/results/wbm/wbm_test_mace.parquet", runtime_s=time.time() - t0, status="ok",
                 note=f"WBM-MatPES external reference; split counts {split_counts}")
    print("done", len(df), "failed", int((df.status == "failed").sum()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run"]); ap.add_argument("--limit", type=int)
    a = ap.parse_args(); run(a.limit)
