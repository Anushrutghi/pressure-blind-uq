"""Independent check of E014 V4 and V5 (written after the results). No project code imported. Offsets: scikit-learn Huber in raw parametrisation."""
import glob, json, pickle, numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr, rankdata
from sklearn.linear_model import HuberRegressor
X = Path(__file__).resolve().parents[1]; M = pd.read_csv(X / "results/E014_manifest.csv", keep_default_na=False); rec = {r["uid"]: r["numbers"] for r in pickle.load(open(X / "sets/ocsp.pkl", "rb"))}; FD = pickle.load(open(X / "sets/ocsp_labels_forces.pkl", "rb"))
R = []
for p in sorted(glob.glob(str(X / "scores/mace_medium__ocsp/part_*.npz"))):
    z = np.load(p); k = np.r_[0, np.cumsum(z["n"])]
    for i, u in enumerate(z["uid"]): R.append((str(u), float(z["E"][i]), float(z["u_max"][i]), float(np.sqrt(np.mean((z["F"][k[i]:k[i + 1]] - FD[str(u)]) ** 2))) if str(u) in FD else np.nan))
I = pd.concat([pd.DataFrame({k: np.load(p)[k] for k in ("uid", "S_iso")}) for p in glob.glob(str(X / "scores/iso_mace_medium__ocsp_iso/part_*.npz"))])
M = M.merge(pd.DataFrame(R, columns=["uid", "Em", "u", "F"]), on="uid").merge(I, on="uid", how="left"); M["S"] = M.S_iso.fillna(M.S_iso.median()); M["u"] = M.u.replace(np.inf, 1e9)
A = np.array([np.bincount(rec[u], minlength=119) / len(rec[u]) for u in M.uid]); y = ((M.Em - M.E.astype(float)) / M.n).to_numpy(); o = (M.set == "offset").to_numpy(); A = A[:, A[o].any(0)]; M["e"] = np.abs(y - A @ HuberRegressor(fit_intercept=False, alpha=1e-6, max_iter=20000, tol=1e-8).fit(A[o], y[o]).coef_)
t, d = M[M.set == "test"], M[M.set == "dev"]; B = lambda s, e: np.mean([spearmanr(g[s], g[e])[0] for _, g in t.groupby("bin")]); v5 = B("S", "F") - B("u", "F"); g1, g2 = [], []
for b in range(5):
    D, T = d[d.bin == b], t[t.bin == b]; q = lambda c: (rankdata(D[c]) / len(D), np.array([(D[c] < v).mean() for v in T[c]])); (s, S), (u, U) = q("S"), q("u"); r = rankdata(D.e) / len(D)
    a = np.polyfit(s, r, 1); c = np.linalg.lstsq(np.c_[s, u, np.ones(len(s))], r, rcond=None)[0]; g1.append(spearmanr(np.polyval(a, S), T.e)[0]); g2.append(spearmanr(c[0] * S + c[1] * U, T.e)[0])
v4 = np.mean(g2) - np.mean(g1); j = json.load(open(X / "results/E014.json"))["decisions"]; out = {k: dict(frozen=j[k]["estimate"], independent=float(v)) for k, v in (("V4", v4), ("V5", v5))}; print(out); json.dump(out, open(X / "audit/check_v4_v5.json", "w"), indent=1)
