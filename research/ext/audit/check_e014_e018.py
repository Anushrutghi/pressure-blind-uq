"""Independent check of E014 and E018 point estimates. Imports no project code; own file readers, own offset solver (IRLS Huber), scipy Spearman.
Run: .venv/bin/python research/ext/audit/check_e014_e018.py"""
import glob, json, pickle, numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr
X = Path(__file__).resolve().parents[1]; R = X.parents[1]; LAN = {"La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu"}; out = {}
sp = lambda a, b: spearmanr(np.where(np.isposinf(a), 1e300, a), b)[0]
def read(d, keys): return pd.concat([pd.DataFrame({k: z[k] for k in keys}) for p in sorted(glob.glob(str(X / "scores" / d / "part_*.npz"))) for z in [np.load(p)]])
def e014():
    M = pd.read_csv(X / "results/E014_manifest.csv", keep_default_na=False); rec = {r["uid"]: np.asarray(r["numbers"]) for r in pickle.load(open(X / "sets/ocsp.pkl", "rb"))}
    for m in ("mace_small", "mace_medium", "mace_large"): M = M.merge(read(f"{m}__ocsp", ["uid", "E", "u_max"]).rename(columns={"E": "E" + m, "u_max": "u" + m}), on="uid")
    M = M.merge(read("iso_mace_medium__ocsp_iso", ["uid", "S_iso", "flag"]), on="uid", how="left"); A = np.array([np.bincount(rec[u], minlength=119) / len(rec[u]) for u in M.uid]); o = (M.set == "offset").to_numpy(); keep = (A[o] > 0).sum(0) >= 5; ok = (A[:, ~keep] == 0).all(1)
    e = ((M["Emace_medium"] - M.E.astype(float)) / M.n).to_numpy(); A = A[:, keep]; a, y = A[o & ok], e[o & ok]; c = np.linalg.lstsq(a, y, rcond=None)[0]
    for _ in range(500):                                                    # Huber (k=1.35) with Huber's proposal-2-like scale from MAD
        r = y - a @ c; s = np.median(np.abs(r)) / .6745; w = np.minimum(1, 1.35 * s / np.maximum(np.abs(r), 1e-12)); c = np.linalg.lstsq(a * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
    M["e"] = np.abs(e - A @ c); M["S"] = M.S_iso.fillna(M.S_iso.median()); M["sd"] = np.std([M["E" + m] / M.n for m in ("mace_small", "mace_medium", "mace_large")], axis=0); T = M[(M.set == "test") & ok]
    B = lambda d, s: float(np.mean([sp(g[s].to_numpy(float), g.e) for _, g in d.groupby("bin")])); L = T.chemsys.map(lambda c: bool(LAN & set(c.split("-"))))
    out["E014"] = dict(n=len(T), V1=B(T[~L], "umace_medium"), V2=B(T[~L], "S") - B(T[~L], "umace_medium"), V3=B(T[L], "S") - B(T[L], "umace_medium"), V7=B(T, "sd") - B(T, "umace_medium"))
    rc = {"umace_medium": [], "S": []}
    for _, g in T.groupby("bin"):
        bad = g.e >= g.e.quantile(.99)
        for s in rc: rc[s] += list((g[s].rank(method="average") > .9 * len(g))[bad])
    out["E014"]["V6"] = float(np.mean(rc["umace_medium"]) - np.mean(rc["S"])); out["E014"]["recall_u"], out["E014"]["recall_S"] = float(np.mean(rc["umace_medium"])), float(np.mean(rc["S"]))
def e018():
    d = pd.read_parquet(R / "results/singlepoints/mace_mp_0_medium__test.parquet").merge(pd.read_parquet(R / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid").merge(read("iso_mace_medium__alex_e018", ["uid", "S_iso", "flag"]), on="uid"); d["e"] = (d.E_pred - d.E_dft).abs() / d.natoms; L = d.chemsys.map(lambda c: bool(LAN & set(c.split("-"))))
    out["E018"] = {k: float(np.mean([sp(g.S_iso.to_numpy(float), g.e) - sp(g.u_lat_max.to_numpy(float), g.e) for _, g in q.groupby("p")])) for k, q in (("N", d[~L]), ("L", d[L]))} | {"rows": len(d)}
for k, f in (("E014", e014), ("E018", e018)):
    if not (X / f"results/{k}.json").exists(): print(k, "not analysed yet; skipped"); continue
    f(); j = json.load(open(X / f"results/{k}.json")); ref = {v: j["decisions"][v]["estimate"] for v in ("V1", "V2", "V3", "V6", "V7")} if k == "E014" else {c: j[c]["G"] for c in "NL"}
    for v, r in ref.items(): print(k, v, f"frozen {r:+.4f} independent {out[k][v]:+.4f}", "OK" if abs(r - out[k][v]) < .01 else "DIFFERENT")
json.dump(out, open(X / "audit/check_e014_e018.json", "w"), indent=1)
