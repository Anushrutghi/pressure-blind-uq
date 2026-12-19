"""Samples for E021, E024, E025, E026. Label-free sets; labels in manifests. Run: python -m research.ext.v11_sets"""
import glob, io, json, pickle, tarfile, zlib, lmdb, numpy as np, pandas as pd
from ase.data import chemical_symbols as CS
from research.ext.common import *
ax = json.load(open(ROOT / "configs/splits_v6.json"))["assignment"]; rd = lambda n: pd.read_csv(EXT / f"results/{n}_manifest.csv", keep_default_na=False)
o = pd.read_parquet(EXT / "sets/ocsp_index.parquet"); o = o[~o.dir.str.contains("mptrj|pay|single")].sort_values(["dir", "i"]).reset_index(drop=True); o = o.iloc[np.random.default_rng(20261260).permutation(len(o))]; P = []
e18 = pickle.load(open(EXT / "sets/alex_e018.pkl", "rb")); sysm = {"-".join(sorted({CS[z] for z in r["numbers"]})) for r in e18}
for b, (lo, hi) in ((2, (40, 60)), (4, (80, 100))): P.append(o[(o.P >= lo) & (o.P < hi) & o.chemsys.isin(sysm)].drop_duplicates("chemsys").assign(bin=b, set="matched"))
used = set(rd("E014").chemsys) | set(rd("E019").chemsys) | set(ax) | set(P[0].chemsys) | set(P[1].chemsys)
f = o[(o.P >= 0) & (o.P < 100) & ~o.chemsys.isin(used)].drop_duplicates("chemsys").head(3500); P.append(f.assign(bin=np.minimum(f.P // 20, 4).astype(int), set=["cal"] * 500 + ["test"] * 3000)); M = pd.concat(P).reset_index(drop=True); M["uid"] = [f"v11o_{i}" for i in range(len(M))]
want = {d: g for d, g in M.groupby("dir")}; A = {}; T = tarfile.open(ROOT / "data/raw/opencsp/opencsp.tar")
for m in T:
    if not m.isfile(): continue
    d, q = m.name.rsplit("/", 1)
    if q in ("coord.npy", "box.npy", "force.npy", "real_atom_types.npy") and d in want: A.setdefault(d, {})[q] = np.load(io.BytesIO(T.extractfile(m).read()))[want[d].i.to_numpy()]
    elif q == "type_map.raw": A.setdefault(d, {})["tm"] = np.array([CS.index(e) for e in T.extractfile(m).read().decode().split()])
R, F = {}, {}
for d, g in want.items():
    a, tm = A[d], A[d.rsplit("/", 1)[0]]["tm"]
    for k, (_, r) in enumerate(g.iterrows()):
        z = tm[a["real_atom_types.npy"][k]]; assert "-".join(sorted({CS[q] for q in z})) == r.chemsys; R[r.uid] = dict(uid=r.uid, numbers=z, positions=a["coord.npy"][k].reshape(-1, 3).astype(float), cell=a["box.npy"][k].reshape(3, 3).astype(float)); F[r.uid] = a["force.npy"][k].reshape(-1, 3).astype(float)
for s, n in (("matched", "e21m"), ("fresh", "e25")):
    q = M[(M.set == "matched") == (s == "matched")]; pickle.dump([R[u] for u in q.uid.sample(frac=1, random_state=1)], open(EXT / f"sets/{n}.pkl", "wb")); pickle.dump({u: F[u] for u in q.uid}, open(EXT / f"sets/{n}_labels_forces.pkl", "wb")); q.to_csv(EXT / f"results/{'E021' if s == 'matched' else 'E025'}_manifest.csv", index=False); print(n, len(q), q.groupby(["set", "bin"]).size().to_dict())
d = pd.read_parquet(EXT / "sets/omat_index.parquet"); d = d[(d.n <= 40) & ~d.chemsys.isin(set(ax))].sort_values(["file", "key"]).reset_index(drop=True); d = d.iloc[np.random.default_rng(20261261).permutation(len(d))]; us, Q = set(), []
for b, (lo, hi) in reversed(list(enumerate([(0, 10), (10, 20), (20, 40), (40, 150)]))):
    x = d[(d.P >= lo) & (d.P < hi) & ~d.chemsys.isin(us)].drop_duplicates("chemsys").head(1125); us |= set(x.chemsys); Q.append(x.assign(bin=b, set=["cal"] * 125 + ["test"] * (len(x) - 125)))
x = d[(d.P.abs() <= 5) & ~d.chemsys.isin(us)].drop_duplicates("chemsys").head(2000); Q.append(x.assign(bin=-1, set="offset")); W = pd.concat(Q).reset_index(drop=True); W["uid"] = [f"omat_{i}" for i in range(len(W))]; rows, F = [], {}
def arr(x): return np.array(x["__ndarray__"][2], float).reshape(x["__ndarray__"][0]) if isinstance(x, dict) else np.array(x, float)
def get(env, k): return json.loads(zlib.decompress(env.get(k.encode())))
for fn, g in W.groupby("file"):
    with lmdb.open(str(ROOT / "data/raw/omat24_1M" / fn), readonly=True, lock=False, subdir=False).begin() as t:
        for _, r in g.iterrows(): j = get(t, r.key); rows.append(dict(uid=r.uid, numbers=np.array(j["numbers"]), positions=np.array(j["positions"], float), cell=np.array(j["cell"], float))); F[r.uid] = np.array(j["forces"], float)
by = {r["uid"]: r for r in rows}; pickle.dump([by[u] for u in W.uid.sample(frac=1, random_state=2)], open(EXT / "sets/e24.pkl", "wb")); pickle.dump([by[u] for u in W.uid[W.set == "test"].sample(frac=1, random_state=3)], open(EXT / "sets/e24_iso.pkl", "wb")); pickle.dump(F, open(EXT / "sets/e24_labels_forces.pkl", "wb")); W.to_csv(EXT / "results/E024_manifest.csv", index=False); print("e24", W.groupby(["set", "bin"]).size().to_dict(), "atoms", W.n.mean())
fs = sorted(glob.glob(str(ROOT / "data/raw/omat24_1M/train/*/*.aselmdb"))); envs = [lmdb.open(q, readonly=True, lock=False, subdir=False).begin() for q in fs]; ns = [e.stat()["entries"] for e in envs]; rng = np.random.default_rng(20261263); ref = []
while len(ref) < 5000:
    k = rng.choice(len(envs), p=np.array(ns) / sum(ns)); v = envs[k].get(str(rng.integers(1, ns[k])).encode())
    if v is not None:
        j = json.loads(zlib.decompress(v))
        if len(arr(j["numbers"])) <= 80: ref.append(dict(uid=f"or{len(ref)}", numbers=arr(j["numbers"]).astype(int), positions=arr(j["positions"]), cell=arr(j["cell"])))
pickle.dump(ref, open(EXT / "sets/omat_ref.pkl", "wb")); print("omat_ref atoms", np.mean([len(r["numbers"]) for r in ref])); c = pickle.load(open(EXT / "sets/ocsp.pkl", "rb")); s = rd("E014").set_index("uid").set; pickle.dump([r for r in c if s[r["uid"]] != "dev"], open(EXT / "sets/ocsp_ot.pkl", "wb"))
tt = rd("E014"); tt = tt[tt.set == "test"]; keep = set(tt.groupby(["bin", "L"]).uid.apply(lambda x: x.sample(250, random_state=20261264)).tolist()) | set(rd("E014").query("set == 'offset'").uid.sample(1250, random_state=20261264)); pickle.dump([r for r in c if r["uid"] in keep], open(EXT / "sets/ocsp_ot.pkl", "wb")); print("ocsp_ot", len(keep))
