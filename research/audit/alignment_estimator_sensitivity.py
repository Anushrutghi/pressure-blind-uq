"""Independent re-audit check (v9): median-based out-of-sample R2 and estimator sensitivity of the reference offset alignment. Copied from the re-auditor; output research/results/alignment_estimator_sensitivity.json"""
"""Read-only re-audit of reference_offset_alignment_v2: reproduce, robust R2, estimator sensitivity, refit-in-bootstrap."""
import json, pickle, sys, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression, HuberRegressor, QuantileRegressor
from pbu import ROOT
from pbu.stage2 import load
LAN = set(range(57, 72))
recs = {r.mat_id: np.asarray(r.numbers) for r in pickle.load(open(ROOT / "data/processed/alex_pressure_records.pkl", "rb")) if r.p_target_gpa == 0}
def prep(path, split):
    w = pd.read_parquet(ROOT / path); w = w[w.status == "ok"].copy(); w["eM"] = (w.H_pred - w.H_dft) / w.natoms
    a = load("mace_mp_0_medium", split); a = a[a.dE_pa.notna()][["mat_id", "p", "dE_pa"]]
    m = w.merge(a, on=["mat_id", "p"]); m["eA"] = m.dE_pa; m["d"] = m.eM - m.eA
    m["lan"] = m.mat_id.map(lambda k: bool(LAN & set(recs[k].tolist()))); return m.reset_index(drop=True)
fit, ev = prep("research/results/wbm/wbm_test_mace.parquet", "test"), prep("research/results/e010/e010_mace.parquet", "calibration")
Z = sorted({int(z) for k in set(fit.mat_id) | set(ev.mat_id) for z in recs[k]}); zi = {z: i for i, z in enumerate(Z)}
def X(df):
    M = np.zeros((len(df), len(Z)))
    for r, k in enumerate(df.mat_id):
        n = recs[k]
        for z in n: M[r, zi[int(z)]] += 1 / len(n)
    return M
Xf, Xe = X(fit), X(ev)
B = lambda u, y: spearmanr(np.nan_to_num(u, posinf=1e300), y)[0]
P = sorted(fit.p.unique())
def wins(mk):
    class W:
        def fit(self, X, y):
            lo, hi = np.quantile(y, [.05, .95]); self.m = LinearRegression(fit_intercept=False).fit(X, np.clip(y, lo, hi)); return self
        def predict(self, X): return self.m.predict(X)
    return W()
methods = {
 "ols": lambda: LinearRegression(fit_intercept=False),
 "huber1.35": lambda: HuberRegressor(fit_intercept=False, alpha=1e-4, max_iter=2000),
 "huber2": lambda: HuberRegressor(fit_intercept=False, epsilon=2.0, alpha=1e-4, max_iter=2000),
 "huber3": lambda: HuberRegressor(fit_intercept=False, epsilon=3.0, alpha=1e-4, max_iter=2000),
 "lad": lambda: QuantileRegressor(quantile=.5, alpha=0, fit_intercept=False, solver="highs"),
 "winsor5": lambda: wins(None),
}
def h1(x, col):
    return B(x[x.p == 150].u_lat_max, x[x.p == 150][col].abs()) - B(x[x.p == 25].u_lat_max, x[x.p == 25][col].abs())
out = {}
for name, mk in methods.items():
    col = f"a_{name}"; ev[col] = np.nan; diag = {}
    for p in P:
        fm, em = (fit.p == p).to_numpy(), (ev.p == p).to_numpy()
        mdl = mk().fit(Xf[fm], fit.d[fm].to_numpy()); pred = mdl.predict(Xe[em]); ev.loc[em, col] = ev.eM[em] - pred
        for nm, lv in (("N", False), ("L", True)):
            sel = em & (ev.lan == lv).to_numpy(); dd = ev.d[sel].to_numpy(); pp = mdl.predict(Xe[sel])
            r2 = 1 - ((dd - pp) ** 2).sum() / ((dd - dd.mean()) ** 2).sum()
            # robust: median abs residual vs median abs deviation from median
            rr2 = 1 - np.median(np.abs(dd - pp)) / np.median(np.abs(dd - np.median(dd)))
            s = ev[sel]
            diag[f"{nm}_{p:.0f}"] = dict(r2=round(r2, 3), robust_r2=round(rr2, 3), agree=round(spearmanr(s[col], s.eA)[0], 3),
                                        B_al=round(B(s.u_lat_max, s[col].abs()), 3), medabs_d=round(float(np.median(np.abs(dd))), 3))
    res = dict(diag=diag)
    for nm, lv in (("N", False), ("L", True)):
        res[f"H1_{nm}"] = round(h1(ev[ev.lan == lv], col), 3)
    out[name] = res
    print(name, {k: v for k, v in res.items() if k.startswith("H1")}); sys.stdout.flush()
    for k, v in res["diag"].items(): print("   ", k, v)
# pressure-independent offsets: fit at 25 GPa (huber) applied to all pressures
mdl = HuberRegressor(fit_intercept=False, alpha=1e-4, max_iter=2000).fit(Xf[(fit.p == 25).to_numpy()], fit.d[fit.p == 25])
ev["a_p25"] = ev.eM - mdl.predict(Xe)
out["huber_fit25_all_P"] = {f"H1_{nm}": round(h1(ev[ev.lan == lv], "a_p25"), 3) for nm, lv in (("N", False), ("L", True))}
print("huber fit@25 applied to all P", out["huber_fit25_all_P"])
# refit-in-bootstrap for huber1.35 (resample E005 chemsys for fit AND E010 chemsys for eval)
rng = np.random.default_rng(1); nb = int(sys.argv[1]) if len(sys.argv) > 1 else 150
fcs = fit.chemsys.unique(); fg = {c: np.flatnonzero((fit.chemsys == c).to_numpy()) for c in fcs}
ecs = {lv: ev[ev.lan == lv].chemsys.unique() for lv in (False, True)}
eg = {c: np.flatnonzero((ev.chemsys == c).to_numpy()) for c in ev.chemsys.unique()}
bs = {"N": [], "L": []}
for b in range(nb):
    fi = np.concatenate([fg[c] for c in rng.choice(fcs, len(fcs))])
    al = ev.eM.to_numpy().copy()
    for p in P:
        fm = fi[(fit.p.to_numpy()[fi] == p)]
        mdl = HuberRegressor(fit_intercept=False, alpha=1e-4, max_iter=2000).fit(Xf[fm], fit.d.to_numpy()[fm])
        em = (ev.p == p).to_numpy(); al[em] = ev.eM.to_numpy()[em] - mdl.predict(Xe[em])
    e2 = ev.assign(rb=al)
    for nm, lv in (("N", False), ("L", True)):
        ii = np.concatenate([eg[c] for c in rng.choice(ecs[lv], len(ecs[lv]))])
        bs[nm].append(h1(e2.iloc[ii], "rb"))
out["huber_refit_bootstrap"] = {nm: [round(float(np.quantile(v, .025)), 3), round(float(np.quantile(v, .975)), 3), len(v)] for nm, v in bs.items()}
print("refit bootstrap", out["huber_refit_bootstrap"])
json.dump(out, open(ROOT / "research/results/alignment_estimator_sensitivity.json", "w"), indent=1, default=float)
