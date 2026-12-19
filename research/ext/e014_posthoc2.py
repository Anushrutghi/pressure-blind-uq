"""POST HOC 2 (committed before running). (a) Noble gases in MPtrj and its 5,000 latent-reference frames. (b) Element-coverage flag first, then ensemble spread,
on both datasets. (c) Alexandria force errors against the model's own force size (DFT forces are ~0 at relaxed geometries). Run: python -m research.ext.e014_posthoc2"""
import glob, json, pickle, numpy as np, pandas as pd, pyarrow.parquet as pq
from research.ext.common import *
from research.ext.features import comp
from ase.data import chemical_symbols as CS
NB = 1000; res = {"label": "post hoc"}; NG = [2, 10, 18, 36, 54]
ref = pickle.load(open(EXT / "sets/mptrj_ref.pkl", "rb")); cnt = np.bincount(np.concatenate([r["numbers"] for r in ref]), minlength=119); full = np.zeros(119, int); frames = np.zeros(119, int); nf = 0
for f in sorted(glob.glob(str(ROOT / "data/raw/mptrj/*.parquet"))):
    for b in pq.ParquetFile(f).iter_batches(columns=["numbers"], batch_size=50000):
        c = b.column(0); z = c.flatten().to_numpy(zero_copy_only=False).astype(int); n = np.diff(c.offsets.to_numpy(zero_copy_only=False)); nf += len(n); k = np.unique(np.repeat(np.arange(len(n)), n) * 119 + z); frames += np.bincount(k % 119, minlength=119)
res["a"] = dict(mptrj_frames=nf, frames_with={CS[z]: int(frames[z]) for z in NG}, atoms_in_reference={CS[z]: int(cnt[z]) for z in NG}, elements_in_mptrj_but_under5_in_reference=[CS[z] for z in range(1, 119) if frames[z] > 0 and cnt[z] < 5], elements_absent_from_mptrj_upto94=[CS[z] for z in range(1, 95) if frames[z] == 0])
def Bd(d, a, y, g): return float(np.mean([rho(x[a], x[y]) for _, x in d.groupby(g)]))
def bt(d, fn): d = d.reset_index(drop=True); return dict(estimate=fn(d), ci95=ci([fn(d.iloc[i]) for i in boot_idx(d.chemsys, NB, 20261243)]), n=len(d))
o = pd.read_parquet(EXT / "results/E014_test_rows.parquet"); o["P"] = o.P.astype(float)
a = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__test.parquet"); a = a.merge(pd.read_parquet(ROOT / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid").rename(columns={"u_lat_max": "u"})
for m in ("mace_small", "mace_large"): a = a.merge(load_scores(m, "alex_test")[["uid", "E"]].rename(columns={"E": "E_" + m}), on="uid")
a["u_ens"] = np.std([a.E_pred / a.natoms, a.E_mace_small / a.natoms, a.E_mace_large / a.natoms], axis=0); a["e"] = (a.E_pred - a.E_dft).abs() / a.natoms; a["Sf"] = 1 - a.vol_pa / a.mat_id.map(a[a.p == 0].set_index("mat_id").vol_pa); a = a[a.p > 0]; a["L"] = a.chemsys.map(is_lan); a["bin"] = a.p
res["b"] = {}
for nm, d in (("OpenCSP", o), ("Alexandria", a)):
    d["inf"] = np.isinf(d.u); d["flag_ens"] = d.u_ens + np.where(d.inf, 1e6, 0)
    for k, x in (("all", d), ("N", d[~d.L]), ("L", d[d.L]), ("finite", d[~d.inf])):
        res["b"][f"{nm}|{k}"] = dict(inf_share=float(x.inf.mean()), B={s: Bd(x, s, "e", "bin") for s in ("u", "Sf", "u_ens", "flag_ens")}, flag_ens_minus_u=bt(x, lambda z: Bd(z, "flag_ens", "e", "bin") - Bd(z, "u", "e", "bin")), flag_ens_minus_S=bt(x, lambda z: Bd(z, "flag_ens", "e", "bin") - Bd(z, "Sf", "e", "bin")), ens_minus_u=bt(x, lambda z: Bd(z, "u_ens", "e", "bin") - Bd(z, "u", "e", "bin")))
    q = {}
    for s in ("u", "Sf", "u_ens", "flag_ens"):
        hit = []; pct = []
        for _, g in d.groupby("bin"): y = (g.e >= g.e.quantile(.95)).to_numpy(); r = rk(g[s]) / len(g); hit += list(r[y] > .9); pct += list(1 - r[y])
        q[s] = dict(recall_top10pct_worst5=float(np.mean(hit)), budget80=float(np.quantile(pct, .8)))
    res["b"][f"{nm}|worst5pct"] = q
res["c"] = {"columns": list(pd.read_parquet(ROOT / "results/singlepoints/orb_v3_conservative_inf_omat__test.parquet").columns)}
from pbu.data import load_records
F = {r.uid: np.asarray(r.F_dft, float) for r in load_records() if r.F_dft is not None}; x = load_scores("mace_medium", "ocsp").head(0); s = load_scores("mace_small", "alex_test"); s = s[s.uid.isin(F)]
fd = np.array([np.sqrt((F[u] ** 2).mean()) for u in s.uid]); fm = np.array([np.sqrt((f ** 2).mean()) for f in s.F]); fe = np.array([np.sqrt(((f - F[u]) ** 2).mean()) for u, f in zip(s.uid, s.F)]); res["c"].update(median_rms_dft_force=float(np.median(fd)), p95_rms_dft_force=float(np.quantile(fd, .95)), rho_model_force_vs_force_error_mace_small=rho(fm, fe), n=len(s))
json.dump(res, open(EXT / "results/E014_posthoc2.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
