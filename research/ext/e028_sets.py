"""Sample for E028 (Amendment 3). Label-free set; labels in the manifest. Run once: python -m research.ext.e028_sets"""
import io, json, pickle, tarfile, numpy as np, pandas as pd
from ase.data import chemical_symbols as CS
from research.ext.common import *
rd = lambda n: pd.read_csv(EXT / f"results/{n}_manifest.csv", keep_default_na=False)
used = set(json.load(open(ROOT / "configs/splits_v6.json"))["assignment"])
for n in ("E014", "E019", "E021", "E025"): used |= set(rd(n).chemsys)
o = pd.read_parquet(EXT / "sets/ocsp_index.parquet"); o = o[~o.dir.str.contains("mptrj|pay|single") & (o.P >= 0) & (o.P < 100) & ~o.chemsys.isin(used)].sort_values(["dir", "i"]).reset_index(drop=True)
M = o.iloc[np.random.default_rng(20261280).permutation(len(o))].drop_duplicates("chemsys").head(4000).reset_index(drop=True)
M["bin"] = np.minimum(M.P // 20, 4).astype(int); M["set"] = ["cal"] * 1000 + ["test"] * 3000; M["uid"] = [f"e28_{i}" for i in range(len(M))]; assert M.chemsys.is_unique and not set(M.chemsys) & used
want = {d: g for d, g in M.groupby("dir")}; A = {}; T = tarfile.open(ROOT / "data/raw/opencsp/opencsp.tar")
for m in T:
    if not m.isfile(): continue
    d, q = m.name.rsplit("/", 1)
    if q in ("coord.npy", "box.npy", "real_atom_types.npy") and d in want: A.setdefault(d, {})[q] = np.load(io.BytesIO(T.extractfile(m).read()))[want[d].i.to_numpy()]
    elif q == "type_map.raw": A.setdefault(d, {})["tm"] = np.array([CS.index(e) for e in T.extractfile(m).read().decode().split()])
R = {}
for d, g in want.items():
    a, tm = A[d], A[d.rsplit("/", 1)[0]]["tm"]
    for k, (_, r) in enumerate(g.iterrows()):
        z = tm[a["real_atom_types.npy"][k]]; assert "-".join(sorted({CS[q] for q in z})) == r.chemsys; R[r.uid] = dict(uid=r.uid, numbers=z, positions=a["coord.npy"][k].reshape(-1, 3).astype(float), cell=a["box.npy"][k].reshape(3, 3).astype(float))
pickle.dump([R[u] for u in M.uid.sample(frac=1, random_state=1)], open(EXT / "sets/e28.pkl", "wb")); M.to_csv(EXT / "results/E028_manifest.csv", index=False); print(len(M), M.groupby(["set", "bin"]).size().to_dict(), "atoms", M.n.mean())
