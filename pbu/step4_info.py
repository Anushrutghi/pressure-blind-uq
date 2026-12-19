"""Step 4 (exploratory): what existing uncertainty estimates capture, what they miss, and whether label-free physical
signals add value. Implements research/protocols/plan-step4-information-content.md (commit f7619c2).
No new uncertainty method: only existing scores (u_lat_max, V_seed, ORB head) and pre-listed physical quantities.

Implementation decisions (fixed before any step-4 output was seen; listed in research/STEP4_RESULTS.md):
  * Strain F1 = 1 - V(P)/V(0) is identically 0 at 0 GPa, so incremental summaries use 25-150 GPa; 0 GPa reported apart.
  * Incremental models are fitted within stratum (N/L/A) on the calibration split, evaluated on the test split.
  * The lookup used as a model input on calibration is cross-fitted (5 chemsys folds) to avoid in-sample leakage.
  * The plan's MatPES repeat of D-E is infeasible: E005/E010 stored no predicted stress (F2) and WBM has no 0 GPa
    geometry (F1). E010's pre-specified S2 (strain25 vs u on MatPES) stands in for it.
Run: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python -m pbu.step4_info
"""
import json
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge
from sklearn.model_selection import GroupKFold

from . import ROOT
from .stage2 import load, SP, _offset
from .research_v7 import chem_prior

MACE, ORB = "mace_mp_0_medium", "orb_v3_conservative_inf_omat"
P_ALL = [0.0, 25.0, 50.0, 75.0, 100.0, 125.0, 150.0]
P_INC = P_ALL[1:]
SEED, NB = 20261219, 1000
LAN = set(range(57, 72))
U = {MACE: "u_lat_max", ORB: "u_orbconf_mean"}


def fast_auc(y, s):
    y = np.asarray(y, bool); n1 = y.sum(); n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return np.nan
    r = rankdata(s); return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def sp(a, b):
    m = np.isfinite(b)
    return float(spearmanr(np.nan_to_num(a[m], posinf=1e300, nan=np.nanmedian(a[m])), b[m])[0]) if m.sum() > 3 else np.nan


def frame(model, split):
    from pymatgen.core import Element
    d = load(model, split); d = d[d.dE_pa.notna()].reset_index(drop=True)
    zs = {cs: {Element(x).Z for x in cs.split("-")} for cs in d.chemsys.unique()}
    d["lan"] = d.chemsys.map(lambda c: bool(zs[c] & LAN))
    v0 = d[d.p == 0].set_index("mat_id").vol_pa
    d["F1"] = 1 - d.vol_pa / d.mat_id.map(v0)
    d["F2"] = (d.P_pred - d.p).abs()
    d["F3"] = d.F_maxerr
    d["u"] = d[U[model]].astype(float)
    d["e"] = d.dE_pa.abs()
    return d


def lookup_cross(cal, k=5):
    out = np.full(len(cal), np.nan)
    for tr, te in GroupKFold(k).split(cal, groups=cal.chemsys):
        out[te] = chem_prior(cal.iloc[tr], cal.iloc[te])
    return out


def ecdf_rank(cal_v, x):
    c = np.sort(np.nan_to_num(cal_v, nan=np.nanmedian(cal_v), posinf=np.inf))
    return np.searchsorted(c, np.nan_to_num(x, nan=np.nanmedian(cal_v)), side="right") / len(c)


MODELS = {"M_u": ["u"], "M_LF": ["F1", "F2"], "M_LF+u": ["F1", "F2", "u"], "M_LK": ["LK"], "M_LF+u+LK": ["F1", "F2", "u", "LK"],
          "M_LF3": ["F1", "F2", "F3"], "M_LF3+u": ["F1", "F2", "F3", "u"]}


def fit_predict(ca, te):
    """Per pressure: rank-transform features with the cal ECDF, fit logistic (F-abs, catastrophic) and linear (rank e)."""
    pred = {m: {} for m in MODELS}
    for p in P_INC:
        c = ca[ca.p == p]; t = te[te.p == p]
        if len(c) < 50 or len(t) < 50:
            continue
        Xc = {f: ecdf_rank(c[f].to_numpy(float), c[f].to_numpy(float)) for f in ("u", "F1", "F2", "F3", "LK")}
        Xt = {f: ecdf_rank(c[f].to_numpy(float), t[f].to_numpy(float)) for f in ("u", "F1", "F2", "F3", "LK")}
        yr = rankdata(c.e) / len(c); yf = (c.e > 0.025).to_numpy(); yc = (c.e > 0.25).to_numpy()
        for m, fs in MODELS.items():
            A = np.column_stack([Xc[f] for f in fs]); B = np.column_stack([Xt[f] for f in fs])
            lin = LinearRegression().fit(A, yr).predict(B)
            lf = LogisticRegression(max_iter=1000).fit(A, yf).decision_function(B) if 0 < yf.sum() < len(yf) else lin
            lc = (LogisticRegression(max_iter=1000).fit(A, yc).decision_function(B)
                  if yc.sum() >= 50 and (t.e > 0.25).sum() >= 50 else None)
            pred[m][p] = dict(idx=t.index.to_numpy(), lin=lin, lf=lf, lc=lc)
    return pred


def evaluate(te, pred, ix=None):
    """Mean over pressures of Spearman(lin, e), AUROC(lf, F-abs), AUROC(lc, catastrophic) for each model."""
    res = {}
    e_all = te.e.to_numpy()
    sel = ix
    for m in MODELS:
        sps, afs, acs = [], [], []
        for p, r in pred[m].items():
            ii = r["idx"]
            if sel is not None:
                # bootstrap: multiplicity of each row
                mult = sel[ii]; keep = mult > 0
                rep = np.repeat(np.arange(len(ii))[keep], mult[keep])
            else:
                rep = np.arange(len(ii))
            e = e_all[ii][rep]
            sps.append(sp(r["lin"][rep], e)); afs.append(fast_auc(e > 0.025, r["lf"][rep]))
            if r["lc"] is not None:
                acs.append(fast_auc(e > 0.25, r["lc"][rep]))
        res[m] = dict(spearman=float(np.nanmean(sps)), auroc_fabs=float(np.nanmean(afs)),
                      auroc_cat=float(np.nanmean(acs)) if acs else np.nan, n_p_cat=len(acs))
    return res


INCS = {"u_beyond_LF": ("M_LF+u", "M_LF"), "LF_beyond_u": ("M_LF+u", "M_u"), "labels_beyond_LF+u": ("M_LF+u+LK", "M_LF+u"),
        "u_beyond_LF3": ("M_LF3+u", "M_LF3")}


def incremental(ca, te, tag):
    ca = ca.reset_index(drop=True); te = te.reset_index(drop=True)
    pred = fit_predict(ca, te)
    point = evaluate(te, pred)
    g = te.chemsys.to_numpy(); u_g = np.unique(g); gi = {k: np.flatnonzero(g == k) for k in u_g}
    rng = np.random.default_rng(SEED); boots = []
    for _ in range(NB):
        mult = np.zeros(len(te), int)
        for k in rng.choice(u_g, len(u_g)):
            mult[gi[k]] += 1
        boots.append(evaluate(te, pred, mult))
    out = dict(n_test=int(len(te)), n_chemsys=int(len(u_g)), models=point, increments={})
    for name, (a, b) in INCS.items():
        o = {}
        for met in ("spearman", "auroc_fabs", "auroc_cat"):
            v = np.array([bb[a][met] - bb[b][met] for bb in boots])
            o[met] = dict(value=point[a][met] - point[b][met],
                          ci95=[float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] if np.isfinite(v).any() else None)
        out["increments"][name] = o
    print(tag, {k: (round(v["spearman"]["value"], 3), v["spearman"]["ci95"] and [round(x, 3) for x in v["spearman"]["ci95"]],
                    round(v["auroc_fabs"]["value"], 3)) for k, v in out["increments"].items()}, flush=True)
    return out


def coherent(inc):
    """Plan rule: meaningful if dAUROC >= 0.02 or dSpearman >= 0.05 with 95% CI excluding 0."""
    s, a = inc["spearman"], inc["auroc_fabs"]
    ok_s = s["ci95"] is not None and s["ci95"][0] > 0 and s["value"] >= 0.05
    ok_a = a["ci95"] is not None and a["ci95"][0] > 0 and a["value"] >= 0.02
    return bool(ok_s or ok_a)


def part_A(ca):
    """Out-of-fold R^2 of rank(u) on element indicators, strain, both (within pressure, calibration)."""
    els = sorted({x for cs in ca.chemsys for x in cs.split("-")})
    out = {}
    for p in P_INC:
        c = ca[ca.p == p].reset_index(drop=True)
        y = rankdata(np.nan_to_num(c.u.to_numpy(float), posinf=1e300)) / len(c)
        E = np.array([[x in cs.split("-") for x in els] for cs in c.chemsys], float); S = c[["F1"]].to_numpy(float)
        r = {}
        for nm, X in (("elements", E), ("strain", S), ("both", np.column_stack([E, S]))):
            pr = np.zeros(len(c))
            for tr, tt in GroupKFold(5).split(X, groups=c.chemsys):
                pr[tt] = Ridge(alpha=1.0).fit(X[tr], y[tr]).predict(X[tt])
            r[nm] = float(1 - ((y - pr) ** 2).sum() / ((y - y.mean()) ** 2).sum())
        out[str(p)] = r
    return out


def partial_sp(x, y, controls):
    rx = rankdata(np.nan_to_num(x, posinf=1e300)); ry = rankdata(y)
    C = np.column_stack([np.ones(len(x))] + [rankdata(np.nan_to_num(c, posinf=1e300)) for c in controls])
    res = lambda v: v - C @ np.linalg.lstsq(C, v, rcond=None)[0]
    return float(np.corrcoef(res(rx), res(ry))[0, 1])


def labels(te, model):
    from .stage1_gate import add_offset_corrected
    cols = ["uid", "chemsys", "p", "dE_pa", "status"]
    _, mu = add_offset_corrected(pd.read_parquet(SP / f"{model}__calibration.parquet", columns=cols))
    t = te.copy(); t["L2"] = (t.dE_pa - _offset(t, mu)).abs()
    bias = t.groupby("p").dE_pa.transform("mean"); t["off"] = (t.dE_pa - bias).groupby(t.mat_id).transform("mean")
    t["L3_offset"] = t.off.abs(); t["L3_resid"] = (t.dE_pa - bias - t.off).abs()
    e0 = t[t.p == 0].set_index("mat_id").dE_pa; t["L4"] = (t.dE_pa - t.mat_id.map(e0)).abs()
    t["L5"] = t.F_rmse; t["L6"] = (t.P_pred - t.P_dft).abs()
    return t


def part_BC(t):
    out = {"B": {}, "partial": {}, "reverse_partial": {}, "tail": {}}
    for L in ("e", "L2", "L3_offset", "L3_resid", "L4", "L5", "L6"):
        out["B"][L] = {str(p): sp(t.u[t.p == p].to_numpy(float), t[L][t.p == p].to_numpy(float)) for p in P_ALL if not (L == "L4" and p == 0)}
    for p in P_INC:
        s = t[t.p == p]; u, e = s.u.to_numpy(float), s.e.to_numpy(float)
        out["partial"][str(p)] = dict(raw=sp(u, e), given_LK=partial_sp(u, e, [s.LK]), given_LF=partial_sp(u, e, [s.F1, s.F2]),
                                      given_both=partial_sp(u, e, [s.LK, s.F1, s.F2]))
        out["reverse_partial"][str(p)] = {f: partial_sp(s[f].to_numpy(float), e, [s.u]) for f in ("F1", "F2", "F3")}
    for thr in (1.0, 10.0):
        r = {}
        for sc in ("u", "F1", "F2", "F3", "LK"):
            hit = ev = 0
            for p in P_INC:
                s = t[t.p == p]; k = max(1, int(0.1 * len(s)))
                top = np.argsort(-np.nan_to_num(s[sc].to_numpy(float), posinf=1e300))[:k]
                y = (s.e.to_numpy() > thr); hit += y[top].sum(); ev += y.sum()
            r[sc] = dict(events=int(ev), recall_top10=float(hit / ev) if ev >= 20 else None)
        out["tail"][f">{thr:g}eV"] = r
    return out


def e004_robust():
    """Median and 90th-percentile interval score for every E004 candidate, using the tagged E004 code unchanged."""
    from .e004_extrap import frame as eframe, fit_scales, scale, ALPHA
    from .revision import _fz
    from .revision2 import conformal_q
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        cal = eframe(model, "calibration", fz); val = eframe(model, "validation", fz); ev = eframe(model, "test", fz)
        cal_f = cal[cal.p <= 100]; val_f = val[val.p <= 100]; models, iso = fit_scales(cal_f); r = {}
        for k in ("const", "iso_u", "nearest_bin", "lin_P", "feat", "feat_noP", "dev", "dev_feat"):
            vv = val_f[val_f.p == 100] if k == "nearest_bin" else val_f
            q = conformal_q(vv.e.to_numpy() / scale(models, iso, vv, k))
            up = q * scale(models, iso, ev, k); e = ev.e.to_numpy(); IS = up + (1 / ALPHA) * np.clip(e - up, 0, None)
            un = ev.p.to_numpy() > 100
            r[k] = dict(coverage=float((e[un] <= up[un]).mean()), mean_IS_meV=1000 * float(IS[un].mean()),
                        median_IS_meV=1000 * float(np.median(IS[un])), p90_IS_meV=1000 * float(np.percentile(IS[un], 90)),
                        mean_IS_excl_gt10eV_meV=1000 * float(IS[un][e[un] <= 10].mean()))
        out[model] = r
    return out


def main():
    res = dict(plan="research/protocols/plan-step4-information-content.md", analysis_label="exploratory", seed=SEED, n_boot=NB)
    for model in (MACE, ORB):
        ca, te = frame(model, "calibration"), frame(model, "test")
        ca["LK"] = lookup_cross(ca); te["LK"] = chem_prior(ca, te)
        R = {}
        for s, f in (("A", lambda d: d), ("N", lambda d: d[~d.lan]), ("L", lambda d: d[d.lan])):
            c_s, t_s = f(ca).copy(), f(te).copy()
            R[s] = dict(n_cal=int(len(c_s)), n_test=int(len(t_s)), n_test_materials=int(t_s.mat_id.nunique()),
                        n_test_chemsys=int(t_s.chemsys.nunique()))
            R[s]["A_composition"] = part_A(c_s)
            R[s]["BC"] = part_BC(labels(t_s, model))
            R[s]["DE"] = incremental(c_s, t_s, f"{model[:4]} {s}")
            R[s]["DE_excl_gt10eV"] = incremental(c_s[c_s.e <= 10], t_s[t_s.e <= 10], f"{model[:4]} {s} <=10eV")
            R[s]["coherence"] = {k: coherent(v) for k, v in R[s]["DE"]["increments"].items()}
        res[model] = R
        json.dump(res, open(ROOT / "research/results/STEP4_information_content.json", "w"), indent=1, default=float)
    res["E004_robust_IS"] = e004_robust()
    json.dump(res, open(ROOT / "research/results/STEP4_information_content.json", "w"), indent=1, default=float)
    print("written research/results/STEP4_information_content.json")


if __name__ == "__main__":
    main()
