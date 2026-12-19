"""POST HOC diagnostics for E014, written after its primary results were seen (V1, V2, V5, V7 contradicted) and committed before running.
Q1 Is u's success only its infinite values (elements with < 5 reference atoms)?      Q2 Is S_iso a valid compression measure on OpenCSP?
Q3 Chemistry or structure type: does strain also fail on Alexandria systems absent from MPtrj? On near-relaxed OpenCSP structures?
Q4 Does u add to a composition lookup and to the model's own force size (label-free)?  Run: python -m research.ext.e014_posthoc"""
import json, pickle, numpy as np, pandas as pd
from research.ext.common import *
from research.ext.features import comp
NB = 1000; res = {"label": "post hoc"}
t = pd.read_parquet(EXT / "results/E014_test_rows.parquet"); t["P"] = t.P.astype(float); t["inf"] = np.isinf(t.u)
s = load_scores("mace_medium", "ocsp"); t = t.merge(pd.DataFrame(dict(uid=s.uid, fm=[float(np.sqrt((f ** 2).mean())) for f in s.F], umean=s.u_mean)), on="uid"); F = pickle.load(open(EXT / "sets/ocsp_labels_forces.pkl", "rb")); t["fdft"] = [float(np.sqrt((F[u] ** 2).mean())) for u in t.uid]
def Bd(d, a, y, g="bin"): return float(np.mean([rho(x[a], x[y]) for _, x in d.groupby(g)]))
def bt(d, fn, grp="chemsys"): d = d.reset_index(drop=True); v = [fn(d.iloc[i]) for i in boot_idx(d[grp], NB, 20261240)]; return dict(estimate=fn(d), ci95=ci(v), n=len(d))
sub = {"all": t, "N": t[~t.L], "L": t[t.L]}
res["Q1"] = {k: dict(inf_share=float(d.inf.mean()), med_e_inf=float(d.e[d.inf].median()), med_e_finite=float(d.e[~d.inf].median()), B_flag_only=Bd(d.assign(f=d.inf.astype(float)), "f", "e"), B_u_finite=bt(d[~d.inf], lambda x: Bd(x, "u", "e")), B_S_finite=Bd(d[~d.inf], "Sf", "e"), S_minus_u_finite=bt(d[~d.inf], lambda x: Bd(x, "Sf", "e") - Bd(x, "u", "e")), ens_minus_u_finite=bt(d[~d.inf], lambda x: Bd(x, "u_ens", "e") - Bd(x, "u", "e")), B_u_finite_force=Bd(d[~d.inf], "u", "F"), B_umean=Bd(d, "umean", "e")) for k, d in sub.items()}
ga = comp([r["numbers"] for r in pickle.load(open(EXT / "sets/ocsp.pkl", "rb"))]); els = [r["numbers"] for r in pickle.load(open(EXT / "sets/mptrj_ref.pkl", "rb"))]; cnt = np.bincount(np.concatenate(els), minlength=119); from ase.data import chemical_symbols as CS
sy = {CS[z]: int(cnt[z]) for z in range(1, 119)}; tt = t[t.inf]; rare = {}; [rare.__setitem__(e, rare.get(e, 0) + 1) for c in tt.chemsys for e in c.split("-") if sy[e] < 5]; res["Q1"]["elements_causing_inf"] = rare
res["Q2"] = dict(rho_S_P_pooled=rho(t.Sf, t.P), rho_S_P_within=Bd(t, "Sf", "P"), S_median_by_bin={str(b): float(x.Sf.median()) for b, x in t.groupby("bin")}, rho_S_e_pooled=rho(t.Sf, t.e), rho_u_e_pooled=rho(t.u, t.e), rho_P_e_pooled=rho(t.P, t.e), rho_P_e_within=Bd(t, "P", "e"), S_iqr_by_bin={str(b): float(x.Sf.quantile(.75) - x.Sf.quantile(.25)) for b, x in t.groupby("bin")}, B_S_unflagged=Bd(t[t.flag == 0], "Sf", "e"))
q = t.groupby("bin").fdft.transform(lambda x: pd.qcut(x, 4, labels=False)); res["Q3_force_quartile"] = {str(k): dict(median_rms_force=float(t.fdft[q == k].median()), median_e=float(t.e[q == k].median()), u=Bd(t[q == k], "u", "e"), S=Bd(t[q == k], "Sf", "e")) for k in range(4)}
d = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__test.parquet", columns=["uid", "mat_id", "chemsys", "p", "natoms", "E_dft", "E_pred", "vol_pa"]).merge(pd.read_parquet(ROOT / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid"); d["e"] = (d.E_pred - d.E_dft).abs() / d.natoms; d["S"] = 1 - d.vol_pa / d.mat_id.map(d[d.p == 0].set_index("mat_id").vol_pa); d["u"] = d.u_lat_max; d = d[d.p > 0]; d["L"] = d.chemsys.map(is_lan)
import ast, glob, pyarrow.parquet as pq
norm_cs = lambda c: "-".join(sorted(c.split("-")))
src = (EXT / "e014_sets.py").read_text(); ns = dict(glob=glob, ROOT=ROOT, pq=pq, np=np, CS=CS); exec(ast.unparse(next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "mptrj_systems")), ns); mptrj_systems = ns["mptrj_systems"]   # reuse the function without running that module
S = mptrj_systems(); d["seen"] = d.chemsys.map(norm_cs).isin(S); res["Q3_alexandria"] = {f"{'seen' if k else 'unseen'}_{c}": dict(materials=int(x.mat_id.nunique()), u=bt(x, lambda z: Bd(z, "u", "e", "p")), S=bt(x, lambda z: Bd(z, "S", "e", "p"))) for (k, l), x in d.groupby(["seen", "L"]) for c in ["L" if l else "N"]}
M = pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False); dv = M[M.set == "dev"]; num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / "sets/ocsp.pkl", "rb"))}
# composition lookup by 5-fold cross-fitting inside the test set (labelled, upper-bound style); chemical systems are unique so folds are disjoint
f = np.random.default_rng(20261241).integers(0, 5, len(t)); X = comp([num[u] for u in t.uid]); X = (X > 0).astype(float); t["look"] = np.nan
for b in range(5):
    for k in range(5):
        a, o = ((t.bin == b) & (f != k)).to_numpy(), ((t.bin == b) & (f == k)).to_numpy(); g = np.median(t.e[a]); r = t.e[a].rank().to_numpy() / a.sum(); m = ((X[a] * r[:, None]).sum(0) + 2 * .5) / (X[a].sum(0) + 2); t.loc[o, "look"] = (X[o] * m).sum(1) / X[o].sum(1)
def inc(x, cols, add): b, e, g = x.bin.to_numpy(), x.e.to_numpy(), x.chemsys.to_numpy(); c = lambda k: crossfit([np.nan_to_num(x[j].to_numpy(float), posinf=1e300) for j in k], e, b, g, 20261242); return meanB(c(cols + [add]), e, b) - meanB(c(cols), e, b)
res["Q4"] = {k: dict(B={s: Bd(x, s, "e") for s in ("u", "Sf", "look", "fm", "u_ens", "n")}, B_force={s: Bd(x, s, "F") for s in ("u", "Sf", "fm", "u_ens")}, u_beyond_lookup=inc(x, ["look"], "u"), u_beyond_fm=inc(x, ["fm"], "u"), u_beyond_all=inc(x, ["look", "fm", "Sf"], "u"), lookup_beyond_u=inc(x, ["u"], "look"), S_beyond_u=inc(x, ["u"], "Sf")) for k, x in (("all", t), ("N", t[~t.L]), ("L", t[t.L]), ("finite u", t[~t.inf]))}
json.dump(res, open(EXT / "results/E014_posthoc.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
