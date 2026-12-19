"""E017. Protocol: research/ext/protocols/E017_reference_robustness.md"""
import json, pickle, warnings, numpy as np, pandas as pd
from sklearn.linear_model import HuberRegressor, QuantileRegressor
from research.ext.common import *
from research.ext.features import comp
warnings.filterwarnings("ignore"); GP = 1 / 160.21766208
nums = {r["uid"].split("@")[0]: r["numbers"] for k in ("cal", "test") for r in pickle.load(open(EXT / f"sets/alex_{k}.pkl", "rb"))}
def prep(f, split):
    w = pd.read_parquet(ROOT / f); a = pd.read_parquet(ROOT / f"results/singlepoints/mace_mp_0_medium__{split}.parquet", columns=["mat_id", "p", "E_dft", "E_pred", "vol_pa"]); m = w.merge(a, on=["mat_id", "p"], suffixes=("", "_a"), validate="1:1")
    m["HA"] = m.E_dft / m.natoms + m.p * GP * m.vol_pa; m["h"] = m.HA - m.H_dft / m.natoms; m["eM"] = (m.H_pred - m.H_dft) / m.natoms; m["eA"] = (m.E_pred_a - m.E_dft) / m.natoms; m["L"] = m.chemsys.map(is_lan); m["dV"] = m.vol / m.natoms / m.vol_pa - 1; return m.reset_index(drop=True)
D = dict(E005=prep("research/results/wbm/wbm_test_mace.parquet", "test"), E010=prep("research/results/e010/e010_mace.parquet", "calibration"))
def X(m): C = comp([nums[i] for i in m.mat_id]); return C / C.sum(1, keepdims=True)
def fit(A, y, how):
    c = np.linalg.lstsq(A, y, rcond=None)[0]; r = y - A @ c
    if how == "ols": return c
    if how == "lad": return c + QuantileRegressor(quantile=.5, alpha=0, fit_intercept=False, solver="highs").fit(A, r).coef_
    return c + HuberRegressor(epsilon=3.0 if how == "huber3" else 1.35, fit_intercept=False, alpha=1e-6, max_iter=5000).fit(A, r).coef_
def H1(d, col, i=None):
    d = d if i is None else d.iloc[i]; g = {p: x for p, x in d.groupby("p")}; return rho(g[150.].u_lat_max, g[150.][col].abs()) - rho(g[25.].u_lat_max, g[25.][col].abs())
out = dict(label="post hoc sensitivity", primary_estimator="huber", directions={})
for f, e in (("E005", "E010"), ("E010", "E005")):
    tr, te = D[f], D[e].copy(); Xt, Xe = X(tr), X(te); R = dict(n=len(te), median_abs_volume_difference=te.dV.abs().median())
    for how in ("huber", "ols", "lad", "huber3", "huber_25only"):
        te["c"] = np.nan
        for p in sorted(te.p.unique()):
            a = (tr.p == (25. if how == "huber_25only" else p)).to_numpy(); b = (te.p == p).to_numpy(); te.loc[b, "c"] = Xe[b] @ fit(Xt[a], tr.h[a].to_numpy(), "huber" if how == "huber_25only" else how)
        te[f"al_{how}"] = te.eM - te.c; te[f"res_{how}"] = te.h - te.c; te[f"c_{how}"] = te.c
    for nm, d in (("N", te[~te.L].reset_index(drop=True)), ("L", te[te.L].reset_index(drop=True))):
        q = dict(raw_spread={str(p): float((x.h - x.h.median()).abs().median() * 1000) for p, x in d.groupby("p")}, agree_raw={str(p): rho(x.eM, x.eA) for p, x in d.groupby("p")}, est={}); sub = d[d.p.isin([25., 150.])].reset_index(drop=True); I = list(boot_idx(sub.chemsys, 1000, 20261237))
        for col in ("eA", "eM"): q[f"H1_{col}"] = dict(estimate=H1(sub, col), ci95=ci([H1(sub, col, i) for i in I]))
        for how in ("huber", "ols", "lad", "huber3", "huber_25only"):
            q["est"][how] = dict(residual_median_meV={str(p): float(x[f"res_{how}"].abs().median() * 1000) for p, x in d.groupby("p")}, within25meV={str(p): float((x[f"res_{how}"].abs() < .025).mean()) for p, x in d.groupby("p")}, agree={str(p): rho(x[f"al_{how}"], x.eA) for p, x in d.groupby("p")}, B_u={str(p): rho(x.u_lat_max, x[f"al_{how}"].abs()) for p, x in d.groupby("p")},
                                 H1=dict(estimate=H1(sub, f"al_{how}"), ci95=ci([H1(sub, f"al_{how}", i) for i in I])), offset_vs_model_error={str(p): rho(x[f"c_{how}"], x.eA) for p, x in d.groupby("p")})
        R[nm] = q; r2 = lambda v: {k: round(x, 2) for k, x in v.items()}
        print(f"fit {f} -> eval {e}", nm, "raw spread", r2(q["raw_spread"]), "H1 Alex", np.round([q["H1_eA"]["estimate"], *q["H1_eA"]["ci95"]], 2), "raw MatPES", np.round([q["H1_eM"]["estimate"], *q["H1_eM"]["ci95"]], 2))
        for how, v in q["est"].items(): print("   ", how, "H1", np.round([v["H1"]["estimate"], *v["H1"]["ci95"]], 2), "resid meV", r2(v["residual_median_meV"]), "agree", r2(v["agree"]), "off~err", r2(v["offset_vs_model_error"]))
    out["directions"][f"{f}->{e}"] = R
json.dump(out, open(EXT / "results/E017.json", "w"), indent=1, default=float)
