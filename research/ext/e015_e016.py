"""E015 selective DFT at fixed budgets; E016 force and pressure errors as targets. EXPLORATORY: stored predictions, reused test split.
Fitted scores use the calibration split only. All selection is done within each pressure (a user spends the budget at the pressure of interest)."""
import json, pickle, sys, numpy as np, pandas as pd
from sklearn.metrics import average_precision_score
from research.ext.common import *
from research.ext.features import S_comp
NB, SEED = 1000, 20261232; BUD = [.01, .02, .05, .1, .2, .3, .5]; P6 = [25., 50., 75., 100., 125., 150.]
sets = {s: {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / f"sets/alex_{k}.pkl", "rb"))} for s, k in (("calibration", "cal"), ("test", "test"))}
def get(model, split):
    c = ["uid", "mat_id", "chemsys", "p", "natoms", "E_dft", "E_pred", "vol_pa", "F_rmse", "F_maxerr", "P_pred", "P_dft"]
    if model.startswith("orb"): c += ["confidence_per_atom", "confidence_predicted_bins"]
    d = pd.read_parquet(ROOT / f"results/singlepoints/{model}__{split}.parquet", columns=c)
    if model.startswith("mace"): d = d.merge(pd.read_parquet(ROOT / f"results/latent_kaggle/{model}__{split}__uncertainty.parquet")[["uid", "u_lat_max", "u_lat_mean", "v_seed"]], on="uid").rename(columns={"u_lat_max": "u"})
    else:
        from pbu.stage2 import _orb_scores
        o = _orb_scores(d); d["u"] = (o["u_orbconf_mean"] if isinstance(o, (pd.DataFrame, dict)) else d["u_orbconf_mean"]); d = d.drop(columns=["confidence_per_atom", "confidence_predicted_bins"])
    d["e"] = (d.E_pred - d.E_dft).abs() / d.natoms; d["dP"] = (d.P_pred - d.P_dft).abs(); d["L"] = d.chemsys.map(is_lan)
    d["S"] = 1 - d.vol_pa / d.mat_id.map(d[d.p == 0].set_index("mat_id").vol_pa); d["Sc"] = S_comp([sets[split][u] for u in d.uid], d.vol_pa); d["natoms_"] = -d.natoms
    return d[d.p > 0].reset_index(drop=True)
def lookup(cal, te, tgt):
    out = np.zeros(len(te))
    for p in P6:
        c = cal[cal.p == p]; t = (te.p == p).to_numpy(); g = c[tgt].mean(); acc = {}
        for cs, v in zip(c.chemsys, c[tgt]):
            for el in cs.split("-"): acc.setdefault(el, []).append(v)
        m = {k: np.mean(v) for k, v in acc.items()}; out[t] = [np.mean([m.get(x, g) for x in cs.split("-")]) for cs in te.chemsys[t]]
    return out
def fitted(cal, te, cols, tgt):
    out = np.zeros(len(te))
    for p in P6:
        c, t = cal[cal.p == p], (te.p == p).to_numpy(); X = np.c_[np.ones(len(c)), np.column_stack([rk(c[k]) / len(c) for k in cols])]; w = np.linalg.lstsq(X, rk(c[tgt]) / len(c), rcond=None)[0]
        ref = {k: np.sort(np.nan_to_num(c[k].to_numpy(float), posinf=1e300)) for k in cols}
        out[t] = np.c_[np.ones(t.sum()), np.column_stack([np.searchsorted(ref[k], np.nan_to_num(te.loc[t, k].to_numpy(float), posinf=1e300)) / len(c) for k in cols])] @ w
    return out
def select_metrics(y, s, p, e):
    """Mean over pressures having events. recall/precision/FPR per budget, AP, budget to reach 80%/95% recall, share of summed error removed."""
    R = {}
    for q in P6:
        m = p == q; yy, ee = y[m], e[m]
        if yy.sum() < 5: continue
        o = np.argsort(-rk(s[m]) + 1e-9 * np.arange(m.sum())); c = np.cumsum(yy[o]); n = m.sum(); r = {}
        for b in BUD:
            k = max(1, int(round(b * n))); tp = c[k - 1]; r[f"recall@{b}"] = tp / yy.sum(); r[f"precision@{b}"] = tp / k; r[f"fpr@{b}"] = (k - tp) / max(1, n - yy.sum()); r[f"err_removed@{b}"] = ee[o][:k].sum() / ee.sum()
        for t in (.5, .8, .95): r[f"budget_for_{t}"] = (np.searchsorted(c, t * yy.sum() - 1e-9) + 1) / n
        r["AP"] = average_precision_score(yy, rk(s[m])); r["prevalence"] = yy.mean(); R[q] = r
    return R
def agg(R): return {k: float(np.mean([r[k] for r in R.values()])) for k in next(iter(R.values()))} if R else {}
res = dict(analysis_label="exploratory", E015={}, E016={})
for model in ("mace_mp_0_medium", "orb_v3_conservative_inf_omat"):
    cal, te = get(model, "calibration"), get(model, "test"); g, p = te.chemsys.to_numpy(), te.p.to_numpy(); sc = {}
    for tgt in ("e", "F_rmse", "dP"):
        sc[tgt] = dict(u=te.u.to_numpy(float), strain_DFT=te.S.to_numpy(), strain_comp=te.Sc.to_numpy(), lookup=lookup(cal, te, tgt), u_strain=fitted(cal, te, ["u", "S"], tgt), u_strain_comp=fitted(cal, te, ["u", "Sc"], tgt))
    # E015
    defs = {"gt25meV": te.e > .025, "gt100meV": te.e > .1, "gt1eV": te.e > 1, "gt10eV": te.e > 10}; w = te.groupby("p").e.transform(lambda x: x.quantile(.95)); defs["worst5pct"] = te.e >= w
    R5 = {}; idx = list(boot_idx(g, NB, SEED)); ev = te.e.to_numpy()
    for nm, y in defs.items():
        y = y.to_numpy(); base = {k: select_metrics(y, s, p, ev) for k, s in sc["e"].items()}
        if not base["u"]: continue
        q = dict(n_events=int(y.sum()), pressures_used=[float(x) for x in base["u"]], by_score={k: agg(v) for k, v in base.items()}, by_pressure={k: {str(a): {c: b[c] for c in ("recall@0.1", "precision@0.1", "AP", "prevalence", "budget_for_0.8")} for a, b in v.items()} for k, v in base.items()})
        keep = ("recall@0.05", "recall@0.1", "recall@0.2", "AP", "budget_for_0.8", "precision@0.1"); bs = {k: {c: [] for c in keep} for k in base}
        for i in idx[:300]:
            for k, s in sc["e"].items():
                a = agg(select_metrics(y[i], s[i], p[i], ev[i])); [bs[k][c].append(a.get(c, np.nan)) for c in keep]
        q["ci95"] = {k: {c: ci(v) for c, v in d.items()} for k, d in bs.items()}
        q["paired_vs_strain_DFT_ci95"] = {k: {c: ci(np.array(bs[k][c]) - np.array(bs["strain_DFT"][c])) for c in keep} for k in bs if k != "strain_DFT"}
        for L, lab in ((False, "N"), (True, "L")):
            m = (te.L == L).to_numpy(); q[f"class_{lab}"] = {k: {c: v for c, v in agg(select_metrics(y[m], s[m], p[m], ev[m])).items() if c in keep + ("prevalence",)} for k, s in sc["e"].items()}
        R5[nm] = q
        print(model, nm, q["n_events"], {k: {c: round(v[c], 2) for c in ("recall@0.1", "precision@0.1", "budget_for_0.8", "AP")} for k, v in q["by_score"].items()}, "prev", round(q["by_score"]["u"]["prevalence"], 3), flush=True)
    res["E015"][model] = R5
    # E016
    R6 = {}
    for tgt, nm in (("e", "energy"), ("F_rmse", "force_rmse"), ("dP", "pressure")):
        # force errors vanish by symmetry when DFT and model forces are both zero: report with and without those structures
        for sub, m in (("all", np.ones(len(te), bool)), ("N", ~te.L.to_numpy()), ("L", te.L.to_numpy()), *((("nonzero_force", (te.F_rmse > 1e-3).to_numpy()),) if tgt == "F_rmse" else ())):
            y = te.loc[m, tgt].to_numpy(); b = p[m]; gg = g[m]; X = {k: s[m] for k, s in sc[tgt].items()}; f1, f2 = fitted(cal, te, ["S"], tgt)[m], X["u_strain"]
            pt = {k: meanB(s, y, b) for k, s in X.items()}; BB = {k: [] for k in X}; inc = []
            for i in boot_idx(gg, 400, SEED): [BB[k].append(meanB(s[i], y[i], b[i])) for k, s in X.items()]; inc.append(meanB(f2[i], y[i], b[i]) - meanB(f1[i], y[i], b[i]))
            R6[f"{nm}|{sub}"] = dict(n=int(m.sum()), B=pt, ci95={k: ci(v) for k, v in BB.items()}, u_beyond_strain=meanB(f2, y, b) - meanB(f1, y, b), u_beyond_strain_ci95=ci(inc), B_u_by_p={str(q): rho(X["u"][b == q], y[b == q]) for q in P6}, frac_zero=float((y < 1e-3).mean()))
            print(model, nm, sub, {k: round(v, 3) for k, v in pt.items()}, "u beyond S", round(R6[f"{nm}|{sub}"]["u_beyond_strain"], 3), np.round(R6[f"{nm}|{sub}"]["u_beyond_strain_ci95"], 3), flush=True)
    res["E016"][model] = R6
json.dump(res, open(EXT / "results/E015_E016.json", "w"), indent=1, default=float)
