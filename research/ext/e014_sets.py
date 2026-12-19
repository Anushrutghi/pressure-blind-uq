"""Sample E014 (offset/dev/test) and E018 sets. Writes label-free structure sets and a manifest with DFT labels kept apart."""
import tarfile, io, glob, pickle, json, numpy as np, pandas as pd, pyarrow.parquet as pq
from ase.data import chemical_symbols as CS
from research.ext.common import *
SEED = 20261233; BINS = [0, 20, 40, 60, 80, 100]
def mptrj_systems():
    s = set()
    for f in sorted(glob.glob(str(ROOT / "data/raw/mptrj/*.parquet"))):
        for b in pq.ParquetFile(f).iter_batches(columns=["numbers"], batch_size=50000):
            c = b.column(0); v, o = c.flatten().to_numpy(zero_copy_only=False).astype(int), c.offsets.to_numpy(zero_copy_only=False); o = o - o[0]
            s |= {"-".join(sorted(CS[z] for z in np.unique(v[i:j]))) for i, j in zip(o[:-1], o[1:])}
    return s
df = pd.read_parquet(EXT / "sets/ocsp_index.parquet"); N0 = len(df)
mp = mptrj_systems(); ax = set(json.load(open(ROOT / "configs/splits_v6.json"))["assignment"])
src = df.dir.str.contains("mptrj|pay|single"); seen_mp, seen_ax = df.chemsys.isin(mp), df.chemsys.isin(ax)
st = dict(total=N0, chemsys_total=int(df.chemsys.nunique()), mptrj_chemsys=len(mp), excluded_source=int(src.sum()), ocsp_chemsys_in_mptrj=int(df[seen_mp].chemsys.nunique()), ocsp_chemsys_in_alexandria=int(df[seen_ax].chemsys.nunique()))
df = df[~src & ~seen_mp & ~seen_ax]; st["eligible"] = len(df); st["eligible_chemsys"] = int(df.chemsys.nunique())
rng = np.random.default_rng(SEED); df = df.sort_values(["dir", "i"]).reset_index(drop=True); df = df.iloc[rng.permutation(len(df))]; df["L"] = df.chemsys.map(is_lan); used = set(); picks = []
def take(sub, k, name):
    x = sub[~sub.chemsys.isin(used)].drop_duplicates("chemsys").head(k); assert len(x) == k, (name, len(x)); used.update(x.chemsys); picks.append(x.assign(set=name))
for b in range(5):
    for L in (False, True):
        s = df[(df.P >= BINS[b]) & (df.P < BINS[b + 1]) & (df.L == L)]
        take(s, 500, "test"); take(s, 200, "dev")
take(df[df.P.abs() <= 10], 2500, "offset")
M = pd.concat(picks).reset_index(drop=True); M["uid"] = [f"ocsp{i}" for i in range(len(M))]; M["bin"] = np.clip(np.searchsorted(BINS, M.P, side="right") - 1, 0, 4)
assert not (set(M.chemsys) & (mp | ax)) and M.chemsys.is_unique
st["sets"] = M.set.value_counts().to_dict(); st["natoms"] = M.n.describe().to_dict(); json.dump(st, open(EXT / "results/E014_population.json", "w"), indent=1, default=float); print(json.dumps(st, indent=1, default=float))
want = {d: g for d, g in M.groupby("dir")}; need = set(want); A = {}; T = tarfile.open(ROOT / "data/raw/opencsp/opencsp.tar")
for m in T:
    if not m.isfile(): continue
    d, f = m.name.rsplit("/", 1)
    if f in ("coord.npy", "box.npy", "force.npy", "real_atom_types.npy") and d in need: A.setdefault(d, {})[f] = np.load(io.BytesIO(T.extractfile(m).read()))[want[d].i.to_numpy()]
    elif f == "type_map.raw" and (d + "/set.000" in need or any(k.startswith(d + "/") for k in need)): A.setdefault(d, {})["tm"] = np.array([CS.index(e) for e in T.extractfile(m).read().decode().split()])
rows, F = {"offset": [], "dev": [], "test": []}, {}
for d, g in want.items():
    tm = A[d.rsplit("/", 1)[0]]["tm"]; a = A[d]
    for k, (_, r) in enumerate(g.iterrows()):
        z = tm[a["real_atom_types.npy"][k]]; assert "-".join(sorted({CS[q] for q in z})) == r.chemsys
        rows[r.set].append(dict(uid=r.uid, numbers=z, positions=a["coord.npy"][k].reshape(-1, 3).astype(float), cell=a["box.npy"][k].reshape(3, 3).astype(float))); F[r.uid] = a["force.npy"][k].reshape(-1, 3).astype(float)
pickle.dump(rows["offset"] + rows["dev"] + rows["test"], open(EXT / "sets/ocsp.pkl", "wb")); pickle.dump(rows["test"] + rows["dev"], open(EXT / "sets/ocsp_iso.pkl", "wb"))
pickle.dump(F, open(EXT / "sets/ocsp_labels_forces.pkl", "wb")); M.to_csv(EXT / "results/E014_manifest.csv", index=False)
# E018
from pbu.data import load_records
from pbu.splits import select
R = [r for r in select(load_records(), "test") if r.p_target_gpa in (50, 100, 150)]; m = sorted({(r.mat_id, r.chemsys) for r in R}); o = np.random.default_rng(20261235).permutation(len(m)); pick, seen = set(), set()
for i in o:
    if m[i][1] not in seen: seen.add(m[i][1]); pick.add(m[i][0])
pickle.dump([dict(uid=r.uid, numbers=np.asarray(r.numbers), positions=r.positions, cell=r.cell) for r in R if r.mat_id in pick], open(EXT / "sets/alex_e018.pkl", "wb")); print("E018 materials", len(pick))
f = EXT / "scores/mace_medium__mptrj_ref"; f.mkdir(parents=True, exist_ok=True); z = np.load(ROOT / "results/latent/mace_ref.npz"); np.savez(f / "part_0000.npz", desc=z["desc"], Z=z["Z"])   # frozen v9 reference
