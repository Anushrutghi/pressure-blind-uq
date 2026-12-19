"""Independent check of the V11 point estimates (E021, E024, E025, E026). Imports no project code. Written before any V11 analysis was run.
Run: .venv/bin/python research/ext/audit/check_v11.py"""
import glob, json, pickle, joblib, numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr, beta
from sklearn.linear_model import HuberRegressor
from sklearn.metrics import roc_auc_score
X = Path(__file__).resolve().parents[1]; R = X.parents[1]; OUT = {}
pk = lambda n: {r["uid"]: np.asarray(r["numbers"], int) for r in pickle.load(open(X / f"sets/{n}.pkl", "rb"))}
man = lambda n: pd.read_csv(X / f"results/{n}_manifest.csv", keep_default_na=False)
fr = lambda z: np.bincount(z, minlength=119) / len(z)
def scores(d, forces=False):
    rows, F = [], {}
    for p in sorted(glob.glob(str(X / "scores" / d / "part_*.npz"))):
        z = np.load(p); pr = -(z["S"][:, 0, 0] + z["S"][:, 1, 1] + z["S"][:, 2, 2]) / 3; rows += list(zip(map(str, z["uid"]), z["E"], z["n"], z["u_max"], pr))
        if forces:
            k = 0
            for u, n in zip(z["uid"], z["n"]): F[str(u)] = z["F"][k:k + n]; k += n
    d = pd.DataFrame(rows, columns=["uid", "Ep", "na", "u", "Pm"]).set_index("uid"); return (d, F) if forces else d
def iso(d): return pd.concat([pd.Series(np.load(p)["S_iso"], index=np.load(p)["uid"].astype(str)) for p in sorted(glob.glob(str(X / "scores" / d / "part*.npz")))])
def fit(Z, y):
    A = np.array([fr(z) for z in Z]); ok = (A > 0).sum(0) >= 5; g = (A[:, ~ok] == 0).all(1); c = np.zeros(119); c[ok] = HuberRegressor(fit_intercept=False, alpha=1e-6, max_iter=20000, tol=1e-8).fit(A[g][:, ok], np.asarray(y, float)[g]).coef_; return c, ok
def resid(Z, y, co): A = np.array([fr(z) for z in Z]); r = np.abs(np.asarray(y, float) - A @ co[0]); r[(A[:, ~co[1]] > 0).any(1)] = np.nan; return r
B = lambda d, s, e="e": np.mean([spearmanr(g[s].replace(np.inf, 1e30), g[e])[0] for _, g in d.groupby("bin")])
ref = np.bincount(np.concatenate(list(pk("mptrj_ref").values())), minlength=119); n0 = pk("ocsp"); o14 = man("E014"); o14 = o14[o14.set == "offset"]; m14 = scores("mace_medium__ocsp"); co14 = fit([n0[u] for u in o14.uid], (o14.E.astype(float).to_numpy() - m14.loc[o14.uid].Ep.to_numpy()) / o14.n.to_numpy())
def diag(s):
    (a, Fa), (b, Fb), (c, Fc) = (scores(f"mace_{m}__{s}", True) for m in ("small", "medium", "large")); Z = pk(s); d = b.copy(); e = np.c_[a.loc[d.index].Ep, b.Ep, c.loc[d.index].Ep] / d.na.to_numpy()[:, None]; d["ens"] = e.std(1, ddof=1); d["psd"] = np.c_[a.loc[d.index].Pm, b.Pm, c.loc[d.index].Pm].std(1, ddof=1)
    d["fmax"] = [np.sqrt(sum(np.var([Fa[u][:, k], Fb[u][:, k], Fc[u][:, k]], axis=0, ddof=1) for k in range(3))).max() for u in d.index]; d["flag"] = [bool((ref[np.unique(Z[u])] < 5).any()) for u in d.index]; return d, Z
def apply_guard(d):
    L = lambda v: np.log(np.maximum(np.asarray(v, float), 1e-6)); u = d.u.to_numpy(float); u = np.where(np.isinf(u), u[np.isfinite(u)].max(), u); c = dict(flag=d.flag.to_numpy(float), ens=L(d.ens), fmax=np.log(np.maximum(d.fmax.to_numpy(np.float32), np.float32(1e-6))), psd=L(d.psd), P=d.Pm.to_numpy(float) / 100, n=L(d.na), u=L(u)); c["fxe"] = c["flag"] * c["ens"]
    for k in ("simple", "learned"):
        for t in ("1", "0.5"): m = joblib.load(X / f"results/guard_{k}_{t}.joblib"); d[f"{k}{t}"] = m["model"].predict_proba(np.column_stack([c[q] for q in m["cols"]]))[:, 1]
    return d
def rec(d, s, th, b): v = d[s].replace(np.inf, 1e30) if hasattr(d[s], "replace") else d[s]; top = v.sort_values(ascending=False, kind="stable").index[:int(round(b * len(d)))]; return (d.e[top] > th).sum() / (d.e > th).sum()
def prosp(tag, s):
    d, Z = diag(s); M = man(tag).set_index("uid"); d = d.join(M[["E", "bin", "set"]]); y = (d.E.astype(float) - d.Ep) / d.na; o = d.set == "offset"; co = fit([Z[u] for u in d.index[o]], y[o]) if tag == "E024" else co14; d["e"] = resid([Z[u] for u in d.index], y, co); d = apply_guard(d[~o & d.e.notna()].copy()); cal, te = d[d.set == "cal"], d[d.set == "test"].copy(); th = 1.0 if (te.e > 1).sum() >= 30 else te.e.quantile(.95); G = {}
    if tag == "E025": G["G1"] = rec(te, "learned1", th, .1) - rec(te, "ens", th, .1); G["G3"] = rec(te, "simple1", th, .2) - rec(te, "ens", th, .2)
    else: te["S"] = iso("iso_mace_medium__e24_iso").reindex(te.index); te["S"] = te.S.fillna(te.S.median()); G["G2"] = rec(te, "learned1", th, .1) - rec(te, "ens", th, .1); y = te.e > th; G["G4"] = roc_auc_score(y, te.learned1) - roc_auc_score(y, te.u.replace(np.inf, 1e30)); q = te[~te.flag]; G["G7"] = B(q, "ens") - B(q, "u"); G["G8"] = B(te, "S") - B(te, "u")
    t = None; v = np.sort(cal["learned0.5"])
    for i in range(1, 21):
        x = v[int(np.ceil(round(i * .05, 10) * len(v))) - 1]; a = cal[cal["learned0.5"] <= x]; k = (a.e > .5).sum()
        if k == len(a) or beta.ppf(.9, k + 1, len(a) - k) > .1: break
        t = x
    G["G6" if tag == "E024" else "G5"] = None if t is None else float((te.e[te["learned0.5"] <= t] > .5).mean()); return G
def e021():
    d, Z = diag("e21m"); M = man("E021").set_index("uid"); d = d.join(M[["E", "bin", "chemsys"]]); d["e"] = resid([Z[u] for u in d.index], (d.E.astype(float) - d.Ep) / d.na, co14); d["S"] = iso("iso_mace_medium__e21m").reindex(d.index); a = pd.read_parquet(R / "results/singlepoints/mace_mp_0_medium__test.parquet").merge(pd.read_parquet(R / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid"); a["S"] = a.uid.map(iso("iso_mace_medium__alex_e018")); a["e"] = ((a.E_pred - a.E_dft) / a.natoms).abs(); a["bin"] = a.p.map({50.: 2, 100.: 4}); a["chemsys"] = ["-".join(sorted(c.split("-"))) for c in a.chemsys]; a["u"] = a.u_lat_max
    w = a.dropna(subset=["bin", "S"])[["chemsys", "bin", "e", "S", "u"]].merge(d[["chemsys", "bin", "e", "S", "u"]].dropna(), on=["chemsys", "bin"], suffixes=("A", "O")); return {"M1": B(w, "SA", "eA") - B(w, "SO", "eO"), "M2": B(w, "uA", "eA") - B(w, "uO", "eO")}
def e026():
    S = scores("mace_omat__ocsp_ot"); Z = pk("ocsp_ot"); M = man("E014").set_index("uid").loc[S.index]; o = (M.set == "offset").to_numpy(); Ez = [Z[u] for u in S.index]; Oz = [z for z, f in zip(Ez, o) if f]; y = (M.E.astype(float) - S.Ep) / S.na; D = (S.Ep - m14.loc[S.index].Ep) / S.na; S["eo"] = resid(Ez, y, fit(Oz, y[o])); S["dis"] = resid(Ez, D, fit(Oz, D[o])); S["bin"] = M.bin; S["e"] = resid(Ez, (M.E.astype(float) - m14.loc[S.index].Ep) / S.na, co14); e = np.c_[[scores(f"mace_{m}__ocsp").loc[S.index].Ep for m in ("small", "medium", "large")]]; S["ens"] = (e / S.na.to_numpy()).std(0, ddof=1); S["Sf"] = pd.read_parquet(X / "results/E014_test_rows.parquet").set_index("uid").Sf.reindex(S.index); c = np.bincount(np.concatenate(list(pk("omat_ref").values())), minlength=119); t = S[~o].dropna(subset=["eo", "dis", "e"]).copy(); cov = t[[(c[np.unique(Z[u])] >= 5).all() for u in t.index]]; return {"T1": B(cov, "u", "eo"), "T2": B(t, "Sf", "eo"), "T3": B(t, "dis") - B(t, "ens")}
for tag, f in (("E021", e021), ("E024", lambda: prosp("E024", "e24")), ("E025", lambda: prosp("E025", "e25")), ("E026", e026)):
    p = X / f"results/{tag}.json"
    if not p.exists(): print(tag, "frozen result not present; skipped"); continue
    J = json.load(open(p))["decisions"]
    for k, v in f().items():
        j = J[k]["estimate"]; same = (v is None and j is None) or (v is not None and j is not None and abs(v - j) < .01); OUT[k] = dict(frozen=j, independent=v, agree=bool(same)); print(tag, k, j, v, "OK" if same else "DIFFERENT")
json.dump(OUT, open(X / "audit/check_v11.json", "w"), indent=1, default=float)
