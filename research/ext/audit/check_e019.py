"""Independent check of E019 R1-R5 point estimates. Imports no project code. Written before E019.json was read. Run: .venv/bin/python research/ext/audit/check_e019.py"""
import glob, json, pickle, numpy as np, pandas as pd
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
from sklearn.linear_model import HuberRegressor
X = Path(__file__).resolve().parents[1]; pk = lambda n: pickle.load(open(X / f"sets/{n}.pkl", "rb")); fr = lambda z: np.bincount(z, minlength=119) / len(z)
def scores(d, desc=False):
    r, D, Z, U = [], [], [], []
    for p in sorted(glob.glob(str(X / "scores" / d / "part_*.npz"))):
        z = np.load(p)
        if "E" in z: r += list(zip(map(str, z["uid"]), z["E"], z["u_max"]))
        if desc: D.append(z["desc"]); Z.append(z["Z"]); U += [] if "n" not in z else list(np.repeat(z["uid"], z["n"]))
    return pd.DataFrame(r, columns=["uid", "E", "u"]), *( (np.concatenate(D), np.concatenate(Z), np.array(U)) if desc else ())
old = pd.read_csv(X / "results/E014_manifest.csv", keep_default_na=False); old = old[old.set == "offset"].merge(scores("mace_medium__ocsp")[0], on="uid", suffixes=("", "m")); n0 = {r["uid"]: np.asarray(r["numbers"]) for r in pk("ocsp")}; A = np.array([fr(n0[u]) for u in old.uid]); y = ((old.Em - old.E.astype(float)) / old.n).to_numpy(); ok = (A > 0).sum(0) >= 5; g = (A[:, ~ok] == 0).all(1)
c = np.zeros(119); c[ok] = HuberRegressor(fit_intercept=False, alpha=1e-6, max_iter=20000, tol=1e-8).fit(A[g][:, ok], y[g]).coef_
M = pd.read_csv(X / "results/E019_manifest.csv", keep_default_na=False); num = {r["uid"]: np.asarray(r["numbers"]) for r in pk("ocsp2")}; med, Dq, Zq, Uq = scores("mace_medium__ocsp2", True); M = M.merge(med, on="uid", suffixes=("", "m"))
for m in ("small", "large"): M = M.merge(scores(f"mace_{m}__ocsp2")[0][["uid", "E"]].rename(columns={"E": "E" + m}), on="uid")
F = np.array([fr(num[u]) for u in M.uid]); M["e"] = np.abs((M.Em - M.E.astype(float)) / M.n - F @ c); ref = np.bincount(np.concatenate([r["numbers"] for r in pk("mptrj_ref")]), minlength=119); M["flag"] = [(ref[num[u]] < 5).any() for u in M.uid]; M["ens"] = np.std([M.Em / M.n, M.Esmall / M.n, M.Elarge / M.n], axis=0); M["rule"] = M.flag * 1e6 + M.ens
_, D0, Z0, _ = scores("mace_medium__mptrj_ref", True); _, D1, Z1, _ = scores("mace_medium__mptrj_enrich", True); D, Z = np.vstack([D0, D1]), np.r_[Z0, Z1]; d = np.full(len(Dq), np.inf)
for z in np.unique(Zq):
    R = D[Z == z].astype(np.float32)
    if len(R) >= 5:
        for i in np.array_split(np.flatnonzero(Zq == z), max(1, (Zq == z).sum() // 300)): d[i] = np.sort(np.partition(cdist(Dq[i], R), 4, axis=1)[:, :5], axis=1).mean(1)
M["ue"] = M.uid.map(pd.Series(d).groupby(Uq).max()); M = M[(F[:, ~ok] == 0).all(1)]; B = lambda q, s: np.mean([spearmanr(g[s].replace(np.inf, 1e30), g.e)[0] for _, g in q.groupby("bin")]); U, K, N = M[~M.known], M[M.known], M[~M.flag]
r4 = np.concatenate([(g.rule.rank(ascending=False, method="first") / len(g))[g.e >= g.e.quantile(.95)] for _, g in M.groupby("bin")]); out = dict(R1=B(U, "rule") - B(U, "u"), R2=B(K, "rule") - B(K, "u"), R3=B(N, "ens") - B(N, "u"), R4=np.quantile(r4, .8), R5=B(U, "u") - B(U, "ue")); j = json.load(open(X / "results/E019.json"))["decisions"]
for k, v in out.items(): print(k, f"frozen {j[k]['estimate']:+.4f} independent {v:+.4f}", "OK" if abs(j[k]["estimate"] - v) < .01 else "DIFFERENT")
json.dump({k: float(v) for k, v in out.items()}, open(X / "audit/check_e019.json", "w"), indent=1)
