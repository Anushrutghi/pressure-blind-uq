"""E023 (exploratory, data already seen): uncertainty benchmark, chemical stress test, fixed-budget decisions on E014 and E019.
Run: python -m research.ext.e023_benchmark"""
import glob, json, pickle, warnings, numpy as np, pandas as pd
from scipy.linalg import cho_factor, cho_solve
from sklearn.covariance import LedoitWolf
from sklearn.metrics import roc_auc_score, average_precision_score
from research.ext.common import *
from research.ext.features import comp
from research.ext.e014_analyse import fit_offsets
from research.ext.guard_dev import A, B
from ase.data import chemical_symbols as CS
warnings.filterwarnings("ignore"); res = {"label": "exploratory"}
def desc(d):
    D, Z, U = [], [], []
    for p in sorted(glob.glob(str(EXT / f"scores/{d}/part_*.npz"))): z = np.load(p); D.append(z["desc"]); Z.append(z["Z"]); U.append(np.repeat(z["uid"], z["n"]) if "n" in z else [])
    return np.concatenate(D).astype(np.float64), np.concatenate(Z), np.concatenate(U)
Dr, Zr, _ = desc("mace_medium__mptrj_ref"); Dq, Zq, Uq = desc("mace_medium__ocsp2"); m = np.full(len(Zq), np.inf)
for z in np.unique(Zq):
    R = Dr[Zr == z]
    if len(R) < 5: continue
    lw = LedoitWolf().fit(R[np.random.default_rng(0).permutation(len(R))[:20000]]); q = Dq[Zq == z] - lw.location_; m[Zq == z] = np.sqrt((q * cho_solve(cho_factor(lw.covariance_ + 1e-10 * np.eye(R.shape[1])), q.T).T).sum(1))
B["maha"] = B.uid.map(pd.Series(m).groupby(Uq).max()); del Dr, Dq
M = pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False); num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / "sets/ocsp.pkl", "rb"))}; c, g = load_scores("chgnet", "ocsp").set_index("uid"), load_scores("mace_medium", "ocsp").set_index("uid"); dif = (c.E / c.n - g.E / g.n).dropna(); o = [u for u in M.uid[M.set == "offset"] if u in dif.index]; C = comp([num[u] for u in o]); ok = (C > 0).sum(0) >= 5; k = (C[:, ~ok] == 0).all(1); w = np.zeros(119); w[ok] = fit_offsets((C / C.sum(1, keepdims=True))[k][:, ok], dif[o].to_numpy()[k], "huber"); C = comp([num[u] for u in A.uid]); A["het"] = np.abs(A.uid.map(dif).to_numpy() - C @ w / C.sum(1)); A["het_raw"] = np.abs(A.uid.map(dif).to_numpy())
W = lambda d, s: float(np.mean([rho(x[s], x.e) for _, x in d.groupby("bin")])); inf = lambda v: np.nan_to_num(np.asarray(v, float), posinf=1e300); rng = np.random.default_rng(11)
def rec(d, s, t, b): v = inf(d[s]); i = np.lexsort((rng.random(len(v)), -v))[:round(b * len(v))]; y = (d.e > t).to_numpy(); return float(y[i].sum() / y.sum())
NM = dict(u="latent distance, max", umean="latent distance, mean", maha="Mahalanobis, max", ens="ensemble energy spread", het="MACE-CHGNet disagreement, aligned", het_raw="MACE-CHGNet disagreement, raw", fmax="largest atomic force disagreement", fmean="mean atomic force disagreement", psd="pressure spread", fm="model force size", Pm="model pressure"); BM = {}
for nm, d in (("E014", A), ("E019", B)):
    q = d[~d.flag]; BM[nm] = {NM[s]: dict(B_all=W(d, s), B_covered=W(q, s), ci_covered=ci([W(q.iloc[i], s) for i in boot_idx(np.arange(len(q)), 300, 1)]), AUROC_1eV=float(roc_auc_score(d.e > 1, rk(d[s]))), AUPRC_1eV=float(average_precision_score(d.e > 1, rk(d[s]))), recall10=rec(d, s, 1, .1), recall10_covered=rec(q, s, 1, .1)) for s in NM if s in d and d[s].notna().all()}
res["benchmark"] = BM; A["src"], B["src"] = "E014", "E019"
cs14 = M.set_index("uid").chemsys; cs19 = pd.read_csv(EXT / "results/E019_manifest.csv", keep_default_na=False).set_index("uid").chemsys; A["chemsys"], B["chemsys"] = A.uid.map(cs14), B.uid.map(cs19); D = pd.concat([A, B], ignore_index=True); S = D.chemsys.map(lambda x: set(x.split("-"))); ne = S.map(len); TM = {CS[z] for r in (range(21, 31), range(39, 49), range(72, 81)) for z in r}; NG = set("He Ne Ar Kr Xe".split()); AC = {CS[z] for z in range(89, 104)}; HAL = set("F Cl Br I".split()); G = {"all": ne > 0, "elemental": ne == 1, "binary": ne == 2, "ternary": ne == 3, "four or more elements": ne >= 4, "transition metal": S.map(lambda x: bool(x & TM)), "lanthanide": S.map(lambda x: bool(x & LAN)), "noble gas": S.map(lambda x: bool(x & NG)), "actinide": S.map(lambda x: bool(x & AC)), "oxide or halide": S.map(lambda x: bool(x & (HAL | {"O"}))), "missing element": D.flag, "no missing element": ~D.flag}
res["chemistry"] = {k: dict(n=int(v.sum()), median_e=float(D.e[v].median()), severe=float((D.e[v] > 1).mean()), **({s: W(D[v], s) for s in ("u", "ens", "fmax", "Pm")} if v.sum() >= 200 else {})) for k, v in G.items()}
q = D[~D.flag].copy(); EL = sorted(set().union(*q.chemsys.map(lambda x: x.split("-")))); L = np.array([[e in s for e in EL] for s in q.chemsys.map(lambda x: set(x.split("-")))], float); lr = lambda v: np.log(np.maximum(v, 1e-6)); f = np.random.default_rng(2).integers(0, 5, len(q))
def r2(y):
    p = np.zeros(len(y)); X = np.c_[np.ones(len(L)), L]
    for i in range(5): t = f != i; p[~t] = X[~t] @ np.linalg.solve(X[t].T @ X[t] + np.eye(X.shape[1]), X[t].T @ y[t])
    return float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())
res["variance_explained_by_elements (covered)"] = {n: r2(lr(q[s].to_numpy(float))) for n, s in (("latent distance", "u"), ("ensemble spread", "ens"), ("force disagreement", "fmax"), ("energy error", "e"))}
R = {}                                                            # choose 100 of 1,000 (E019); 200 pools
B["rule"] = B.ens + 1e6 * B.flag; B["random"] = 0.
for s, n in (("random", "random"), ("Pm", "model pressure"), ("u", "latent distance"), ("ens", "ensemble spread"), ("fmax", "largest atomic force disagreement"), ("rule", "flag, then ensemble")):
    v = []
    for r in range(200): x = B.sample(1000, random_state=r); a = np.random.default_rng(r).random(1000); i = np.lexsort((a, -inf(x[s]))); t, l = x.e.to_numpy()[i[:100]], x.e.to_numpy()[i[100:]]; v.append(((t > 1).sum(), (x.e > 1).sum(), l.mean(), (l > .5).mean(), (l > 1).mean()))
    v = np.array(v, float); R[n] = dict(severe_found=float(v[:, 0].mean()), severe_in_pool=float(v[:, 1].mean()), MAE_left=float(v[:, 2].mean()), large_left=float(v[:, 3].mean()), severe_left=float(v[:, 4].mean()))
res["100 of 1000"] = R; json.dump(res, open(EXT / "results/E023.json", "w"), indent=1, default=float)
for k in ("E014", "E019"): print("\n##", k); print(pd.DataFrame(BM[k]).T.map(lambda x: np.round(x, 2)).to_string())
for k in ("chemistry", "100 of 1000"): print("\n##", k); print(pd.DataFrame(res[k]).T.round(3).to_string())
print(res["variance_explained_by_elements (covered)"])
