"""Exploratory (post hoc; corrects reference_offset_alignment.py after the v9 audit, item V1).
The first version gave each structure the UNWEIGHTED mean of per-element offsets, ignoring stoichiometry.
Here, per pressure, the per-atom reference difference d = e_MatPES - e_Alexandria is regressed on element atom fractions
(fit on E005 materials, test chemsys), by ordinary least squares and by Huber regression, and applied out of sample to E010
materials (calibration chemsys). Reported: R2 of the fit out of sample, agreement, MAE ratio, B(u) on aligned labels, and the
E010 H1 statistic B(150) - B(25) on aligned labels with a chemsys-grouped bootstrap (1,000; seed 20261223).
The auditor's independent post-hoc numbers motivated this check, so it is not blind. Output: research/results/reference_offset_alignment_v2.json"""
import json, pickle, numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression, HuberRegressor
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
Z = sorted({int(z) for k in set(fit.mat_id) | set(ev.mat_id) for z in recs[k]})
zi = {z: i for i, z in enumerate(Z)}
def X(df):
    M = np.zeros((len(df), len(Z)))
    for r, k in enumerate(df.mat_id):
        n = recs[k]
        for z in n: M[r, zi[int(z)]] += 1 / len(n)
    return M
Xf, Xe = X(fit), X(ev)
B = lambda u, y: spearmanr(np.nan_to_num(u, posinf=1e300), y)[0]
out = {}
for meth, mk in (("ols", lambda: LinearRegression(fit_intercept=False)), ("huber", lambda: HuberRegressor(fit_intercept=False, alpha=1e-4, max_iter=2000))):
    ev[f"eM_{meth}"] = np.nan
    r2 = {}
    for p in sorted(fit.p.unique()):
        fm, em = (fit.p == p).to_numpy(), (ev.p == p).to_numpy()
        mdl = mk().fit(Xf[fm], fit.d[fm]); pred = mdl.predict(Xe[em])
        ev.loc[em, f"eM_{meth}"] = ev.eM[em] - pred
        for nm, lv in (("N", False), ("L", True)):
            sel = em & (ev.lan == lv).to_numpy(); dd = ev.d[sel]; pp = mdl.predict(Xe[sel])
            r2[f"{nm}_{p:.0f}"] = float(1 - ((dd - pp) ** 2).sum() / ((dd - dd.mean()) ** 2).sum())
    res = dict(r2_out_of_sample=r2)
    for nm, lv in (("N", False), ("L", True)):
        d = ev[ev.lan == lv]; per = {}
        for p in sorted(d.p.unique()):
            s = d[d.p == p]
            per[f"{p:.0f}"] = dict(n=len(s), agree_raw=spearmanr(s.eM, s.eA)[0], agree_aligned=spearmanr(s[f"eM_{meth}"], s.eA)[0],
                                  mae_ratio_raw=float(s.eM.abs().mean() / s.eA.abs().mean()), mae_ratio_aligned=float(s[f"eM_{meth}"].abs().mean() / s.eA.abs().mean()),
                                  B_u_alex=B(s.u_lat_max, s.eA.abs()), B_u_matpes=B(s.u_lat_max, s.eM.abs()), B_u_aligned=B(s.u_lat_max, s[f"eM_{meth}"].abs()))
        def h1(x, col):
            return B(x[x.p == 150].u_lat_max, x[x.p == 150][col].abs()) - B(x[x.p == 25].u_lat_max, x[x.p == 25][col].abs())
        rng = np.random.default_rng(20261223); cs = d.chemsys.unique(); g = {c: x for c, x in d.groupby("chemsys")}
        bs = {c: [] for c in ("eM", f"eM_{meth}", "eA")}
        for _ in range(1000):
            x = pd.concat([g[c] for c in rng.choice(cs, len(cs))])
            for c in bs: bs[c].append(h1(x, c))
        res[nm] = dict(per_pressure=per, H1={c: dict(point=h1(d, c), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))]) for c, v in bs.items()})
    out[meth] = res
json.dump(dict(analysis_label="exploratory (post hoc, not blind; corrects v1)", result=out), open(ROOT / "research/results/reference_offset_alignment_v2.json", "w"), indent=1, default=float)
for meth, r in out.items():
    print("==", meth, {k: round(v, 2) for k, v in r["r2_out_of_sample"].items()})
    for nm in ("N", "L"):
        print(nm, "H1", {k: (round(v["point"], 3), [round(x, 3) for x in v["ci95"]]) for k, v in r[nm]["H1"].items()})
        for p, v in r[nm]["per_pressure"].items(): print("  ", p, {k: round(x, 2) for k, x in v.items()})
