"""Sample E019 and the enriched latent reference (E020). Writes label-free sets; labels stay in the manifest. Run: python -m research.ext.e019_sets"""
import ast, glob, io, json, pickle, tarfile, numpy as np, pandas as pd, pyarrow.parquet as pq
from ase.data import chemical_symbols as CS
from research.ext.common import *
ns = dict(glob=glob, ROOT=ROOT, pq=pq, np=np, CS=CS); exec(ast.unparse(next(n for n in ast.parse((EXT / "e014_sets.py").read_text()).body if isinstance(n, ast.FunctionDef) and n.name == "mptrj_systems")), ns)
BINS = [0, 20, 40, 60, 80, 100]; mp = ns["mptrj_systems"](); ax = set(json.load(open(ROOT / "configs/splits_v6.json"))["assignment"]); old = set(pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False).chemsys)
df = pd.read_parquet(EXT / "sets/ocsp_index.parquet"); df = df[~df.dir.str.contains("mptrj|pay|single") & ~df.chemsys.isin(ax) & ~df.chemsys.isin(old)].sort_values(["dir", "i"]).reset_index(drop=True)
df = df.iloc[np.random.default_rng(20261250).permutation(len(df))]; df["known"] = df.chemsys.isin(mp); used, picks = set(), []
for b in range(5):
    for k in (False, True):
        x = df[(df.P >= BINS[b]) & (df.P < BINS[b + 1]) & (df.known == k)]; x = x[~x.chemsys.isin(used)].drop_duplicates("chemsys").head(500); assert len(x) == 500; used |= set(x.chemsys); picks.append(x.assign(bin=b))
M = pd.concat(picks).reset_index(drop=True); M["uid"] = [f"e19_{i}" for i in range(len(M))]; M["L"] = M.chemsys.map(is_lan); assert M.chemsys.is_unique and not set(M.chemsys) & (ax | old)
want = {d: g for d, g in M.groupby("dir")}; A = {}; T = tarfile.open(ROOT / "data/raw/opencsp/opencsp.tar")
for m in T:
    if not m.isfile(): continue
    d, f = m.name.rsplit("/", 1)
    if f in ("coord.npy", "box.npy", "force.npy", "real_atom_types.npy") and d in want: A.setdefault(d, {})[f] = np.load(io.BytesIO(T.extractfile(m).read()))[want[d].i.to_numpy()]
    elif f == "type_map.raw": A.setdefault(d, {})["tm"] = np.array([CS.index(e) for e in T.extractfile(m).read().decode().split()])
rows, F = {}, {}
for d, g in want.items():
    a, tm = A[d], A[d.rsplit("/", 1)[0]]["tm"]
    for k, (_, r) in enumerate(g.iterrows()):
        z = tm[a["real_atom_types.npy"][k]]; assert "-".join(sorted({CS[q] for q in z})) == r.chemsys
        rows[r.uid] = dict(uid=r.uid, numbers=z, positions=a["coord.npy"][k].reshape(-1, 3).astype(float), cell=a["box.npy"][k].reshape(3, 3).astype(float)); F[r.uid] = a["force.npy"][k].reshape(-1, 3).astype(float)
order = np.random.default_rng(1).permutation(len(M)); pickle.dump([rows[M.uid[i]] for i in order], open(EXT / "sets/ocsp2.pkl", "wb")); pickle.dump(F, open(EXT / "sets/ocsp2_labels_forces.pkl", "wb")); M.to_csv(EXT / "results/E019_manifest.csv", index=False)
cnt = np.bincount(np.concatenate([r["numbers"] for r in pickle.load(open(EXT / "sets/mptrj_ref.pkl", "rb"))]), minlength=119); rare = [z for z in range(1, 119) if cnt[z] < 5]; extra = []
for f in sorted(glob.glob(str(ROOT / "data/raw/mptrj/*.parquet"))):
    t = pq.ParquetFile(f)
    for b in t.iter_batches(columns=["numbers", "positions", "cell"], batch_size=20000):
        c = b.column(0); z = c.flatten().to_numpy(zero_copy_only=False).astype(int); n = np.diff(c.offsets.to_numpy(zero_copy_only=False)); hit = np.unique(np.repeat(np.arange(len(n)), n)[np.isin(z, rare)])
        for i in hit: q = b.slice(int(i), 1).to_pylist()[0]; extra.append(dict(uid=f"enr{len(extra)}", numbers=np.array(q["numbers"]), positions=np.array(q["positions"], float).reshape(-1, 3), cell=np.array(q["cell"], float).reshape(3, 3)))
pickle.dump(extra, open(EXT / "sets/mptrj_enrich.pkl", "wb")); st = dict(n=len(M), eligible_systems=int(df.chemsys.nunique()), under_covered=[CS[z] for z in rare], flagged_share={str(k): float(np.mean([any(cnt[z] < 5 for z in rows[u]["numbers"]) for u in g.uid])) for k, g in M.groupby("known")}, lanthanide_share=float(M.L.mean()), enrich_frames=len(extra), enrich_atoms={CS[z]: int(sum((r["numbers"] == z).sum() for r in extra)) for z in rare if any((r["numbers"] == z).any() for r in extra)}); json.dump(st, open(EXT / "results/E019_population.json", "w"), indent=1); print(json.dumps(st, indent=1))
