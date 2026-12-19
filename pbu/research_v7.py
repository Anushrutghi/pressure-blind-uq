"""Research programme v7 (post-revision, exploratory). Frozen v6 confirmatory results are untouched.

E001 chemprior  — Is rising B(P) a property of the uncertainty score or of the error structure?
                  Naive label-free baselines evaluated exactly like the UQ scores:
                    chem_prior: mean over a structure's elements of the per-element, per-pressure mean |ΔE| learned
                                on the CALIBRATION split (test chemsys are disjoint; elements are shared);
                    natoms, vol_pa.
                  Plus incremental value: AUROC(F-abs) within pressure of logistic(chem_prior [+ u]) fitted on calibration.
E002 nc1b       — Stronger pressure-confound control for R2: permute δ within pressure bins only (NC1 permutes within
                  pressure × chemsys, but 78% of test structures sit in singleton groups, so NC1 leaves most δ unchanged).

Usage: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. python -m pbu.research_v7 <cmd>
"""
import argparse, json, pickle
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .stage2 import load, auroc, _c_score, OUT
from .revision import _fz, _scores, _ci, _boot_idx, MACE, ORB, MS
from . import registry

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "research" / "results"


def _save(name, obj, label, note):
    RES.mkdir(parents=True, exist_ok=True)
    (RES / f"{name}.json").write_text(json.dumps({"analysis_label": label, "note": note, **obj}, indent=2, default=float))
    registry.log("run", stage=4, task=f"v7_{name}", split_id="test", output=f"research/results/{name}.json",
                 note=f"{label}; research programme v7", status="ok")
    print("wrote", name)


_EL = None


def elements_by_uid():
    global _EL
    if _EL is None:
        recs = pickle.load(open(ROOT / "data/processed/alex_pressure_records.pkl", "rb"))
        _EL = {r.uid: tuple(sorted(set(int(z) for z in r.numbers))) for r in recs}
    return _EL


def chem_prior(cal, other):
    """Per-element, per-pressure mean |ΔE| on cal; score = mean over the structure's unique elements."""
    el = elements_by_uid()
    rows = [(p, z, e) for uid, p, e in zip(cal.uid, cal.p, cal.dE_pa.abs()) for z in el[uid]]
    t = pd.DataFrame(rows, columns=["p", "z", "e"]).groupby(["p", "z"]).e.mean()
    pmean = cal.groupby("p").dE_pa.apply(lambda x: x.abs().mean())
    look = t.to_dict()
    return np.array([np.mean([look.get((p, z), pmean[p]) for z in el[uid]]) for uid, p in zip(other.uid, other.p)])


def _within(y_fn, s, d, P):
    return {float(p): y_fn(d.p.to_numpy() == p, s) for p in P}


def chemprior():
    fz = _fz(); out = {}
    for model in (MACE, ORB, MS):
        cal = load(model, "calibration"); te = load(model, "test")
        cal = cal[cal.dE_pa.notna()].reset_index(drop=True); te = te[te.dE_pa.notna()].reset_index(drop=True)
        sc = {"chem_prior": chem_prior(cal, te), "natoms": te.natoms.to_numpy(float), "vol_pa": -te.vol_pa.to_numpy(float)}
        if model != MS:
            sc.update({k: v for k, v in _scores(model, te, fz).items()})
            for c in (["u_lat_max", "v_seed"] if model == MACE else ["u_orbconf", "u_orbconf_mean"]):
                sc[c] = te[c].to_numpy(float)
        else:
            sc["delta"] = te["delta_max_mptrj"].to_numpy(float)
        e = te.dE_pa.abs().to_numpy(); pv = te.p.to_numpy(); P = np.sort(np.unique(pv)); g = te.chemsys.to_numpy()

        def B(ix):
            r = {}
            for n, s in sc.items():
                b = []
                for p in P:
                    j = ix[pv[ix] == p]; ok = np.isfinite(s[j]) | np.isinf(s[j])
                    b.append(spearmanr(np.nan_to_num(s[j][ok], posinf=1e300), e[j][ok]).statistic)
                r[n] = b
            return r
        pt = B(np.arange(len(te))); bs = [B(ix) for ix in _boot_idx(g, n=300, seed=3)]
        res = {}
        for n in sc:
            res[n] = dict(B_by_pressure={float(p): float(v) for p, v in zip(P, pt[n])},
                          B150_minus_B0=dict(value=float(pt[n][-1] - pt[n][0]), CI95=_ci([b[n][-1] - b[n][0] for b in bs])),
                          B_mean=dict(value=float(np.mean(pt[n])), CI95=_ci([np.mean(b[n]) for b in bs])))
            print(model, n, [round(x, 2) for x in pt[n]], "Δ", round(pt[n][-1] - pt[n][0], 2))
        inc = None
        if model != MS:
            # incremental value over the chemistry prior (logistic fitted on calibration; within-pressure AUROC on test)
            from sklearn.linear_model import LogisticRegression
            # cross-fitted prior on calibration (5 folds by chemsys) so the logistic does not see in-sample priors
            calc = np.zeros(len(cal)); cs = cal.chemsys.unique(); fold = dict(zip(cs, np.random.default_rng(0).integers(0, 5, len(cs))))
            fk = cal.chemsys.map(fold).to_numpy()
            for k in range(5):
                calc[fk == k] = chem_prior(cal[fk != k], cal[fk == k])
            sc_cal = _scores(model, cal, fz)
            ycal = cal.fabs.to_numpy(); yte = te.fabs.to_numpy(); okc = np.isfinite(ycal)
            def feats(prior, u, pp):
                with np.errstate(divide="ignore", invalid="ignore"):
                    lu = np.log(np.clip(np.nan_to_num(u, nan=np.nanmedian(u), posinf=np.nanmax(u[np.isfinite(u)])), 1e-12, None))
                return np.column_stack([np.log(prior), lu, pp / 150.0])
            inc = {}
            for name, cols in (("prior", [0, 2]), ("prior+u", [0, 1, 2]), ("u", [1, 2])):
                Xc = feats(calc, sc_cal["baseline"], cal.p.to_numpy())[:, cols]
                Xt = feats(sc["chem_prior"], sc["baseline"], pv)[:, cols]
                lr = LogisticRegression(max_iter=2000).fit(Xc[okc], ycal[okc].astype(int))
                s = lr.predict_proba(Xt)[:, 1]
                inc[name] = {float(p): auroc(yte[pv == p], s[pv == p]) for p in P}
                print(model, "inc", name, [round(inc[name][float(p)], 3) for p in P])
        out[model] = dict(scores=res, incremental_auroc_within_pressure=inc)
    _save("E001_chemprior", out, "exploratory",
          "B(P) = within-pressure Spearman(score, |ΔE|) on test for UQ scores and naive label-free baselines. chem_prior "
          "learned on calibration (per element × pressure mean |ΔE|). vol_pa sign-flipped (denser = higher). Incremental: "
          "logistic on [log prior, log baseline-u, P] fitted on calibration (prior cross-fitted, 5 chemsys folds), within-pressure AUROC on test. "
          "Grouped bootstrap (chemsys, 300).")


def nc1b(n_perm=1000):
    fz = _fz(); r2 = json.loads((OUT / "r2_test.json").read_text()); out = {}
    for model in (MACE, ORB):
        cfz = fz["C_T1"][model]; best = fz["best_baseline"][model]
        d = load(model, "test"); d = d[d.fabs.notna()].reset_index(drop=True)
        y = d.fabs.to_numpy(); base = auroc(y, d[best].to_numpy(float)); obs = auroc(y, _c_score(d, cfz)) - base
        blocks = [np.flatnonzero(d.p.to_numpy() == p) for p in np.unique(d.p)]
        rng = np.random.default_rng(7); perm = []
        for _ in range(n_perm):
            dp = d.copy(); col = dp[cfz["delta_col"]].to_numpy(float).copy()
            for bl in blocks:
                col[bl] = col[rng.permutation(bl)]
            dp[cfz["delta_col"]] = col
            perm.append(auroc(y, _c_score(dp, cfz)) - base)
        perm = np.array(perm)
        out[model] = dict(delta_auroc_observed=float(obs), check_vs_r2=float(r2[model]["delta_auroc"]),
                          perm_mean=float(perm.mean()), perm_95=float(np.percentile(perm, 95)),
                          p=float((np.sum(perm >= obs) + 1) / (n_perm + 1)),
                          share_due_to_pressure=float(perm.mean() / obs) if obs else None, n_perm=n_perm)
        print(model, out[model])
    _save("E002_nc1b", out, "exploratory",
          "δ permuted within pressure bin only (keeps the δ–pressure association, destroys structure-specific information); "
          "frozen C coefficients; pooled ΔAUROC on test. share_due_to_pressure = mean permuted gain / observed gain.")


def hetero():
    """E003: heterogeneous-ensemble disagreement (cf. Liu et al. arXiv:2507.21297) from the three models' predictions.
    disagree_all = SD of predicted E/atom over MACE, ORB, MatterSim; disagree_others = |difference of the two OTHER models|
    (a judge that excludes the model being scored); deviation_from_others = |E_model − mean(others)|."""
    fz = _fz(); d = {}
    for m in (MACE, ORB, MS):
        x = load(m, "test"); x = x[x.dE_pa.notna()]
        d[m] = x.set_index("uid")
    uid = d[MACE].index.intersection(d[ORB].index).intersection(d[MS].index)
    epa = pd.DataFrame({m: d[m].loc[uid, "E_pred"] / d[m].loc[uid, "natoms"] for m in d})
    out = {}
    for m in (MACE, ORB):
        t = d[m].loc[uid].reset_index(); others = [o for o in d if o != m]
        sc = {"disagree_all": epa.std(axis=1).to_numpy(),
              "disagree_others": (epa[others[0]] - epa[others[1]]).abs().to_numpy(),
              "deviation_from_others": (epa[m] - epa[others].mean(axis=1)).abs().to_numpy(),
              "own_baseline": _scores(m, t, fz)["baseline"], "chem_prior": None}
        for o in others:   # single-judge variants: is one (possibly Alexandria-trained) judge doing all the work?
            sc[f"deviation_from_{o.split('_')[0]}"] = (epa[m] - epa[o]).abs().to_numpy()
        cal = load(m, "calibration"); cal = cal[cal.dE_pa.notna()].reset_index(drop=True)
        sc["chem_prior"] = chem_prior(cal, t)
        e = t.dE_pa.abs().to_numpy(); y = t.fabs.to_numpy(); pv = t.p.to_numpy(); P = np.sort(np.unique(pv)); g = t.chemsys.to_numpy()
        def stat(ix):
            r = {}
            for n, s in sc.items():
                r[n] = [spearmanr(s[ix[pv[ix] == p]], e[ix[pv[ix] == p]]).statistic for p in P]
                r[n + "|auroc"] = [auroc(y[ix[pv[ix] == p]], s[ix[pv[ix] == p]]) for p in P]
            return r
        pt = stat(np.arange(len(t))); bs = [stat(ix) for ix in _boot_idx(g, n=300, seed=4)]
        out[m] = {k: dict(by_pressure={float(p): float(v) for p, v in zip(P, pt[k])},
                          mean=dict(value=float(np.mean(pt[k])), CI95=_ci([np.mean(b[k]) for b in bs])))
                  for k in pt}
        for k in pt:
            print(m, k, [round(v, 2) for v in pt[k]])
    _save("E003_hetero_ensemble", out, "exploratory",
          "Cross-architecture disagreement scores on test. B = within-pressure Spearman with |ΔE|; |auroc = within-pressure "
          "AUROC for F-abs. 'disagree_others' and 'deviation_from_others' use other models' predictions only (no labels). "
          "Grouped bootstrap (chemsys, 300).")


def shift_strata():
    """E006 (H1): within each pressure, split test structures into δ terciles (shift degree measured by a variable that
    is not the score) and compute AUROC(F-abs) and Spearman(|ΔE|) of the baseline score, C, and chem_prior per tercile.
    Also: CI for incremental value of u over the chemistry prior (rank-average combination, no fitting on test)."""
    from scipy.stats import rankdata
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        cal = load(model, "calibration"); te = load(model, "test")
        cal = cal[cal.dE_pa.notna()].reset_index(drop=True); te = te[te.dE_pa.notna()].reset_index(drop=True)
        sc = _scores(model, te, fz); prior = chem_prior(cal, te)
        dl = np.nan_to_num(sc["delta"], nan=0.0); y = te.fabs.to_numpy(); e = te.dE_pa.abs().to_numpy()
        pv = te.p.to_numpy(); P = np.sort(np.unique(pv)); g = te.chemsys.to_numpy()
        terc = np.zeros(len(te), int)
        for p in P:
            m = pv == p; r = rankdata(dl[m], method="average") / m.sum(); terc[m] = np.minimum((r * 3).astype(int), 2)
        res = {}
        for name, s in (("baseline", sc["baseline"]), ("C", sc["C"]), ("chem_prior", prior)):
            rows = {}
            for p in P:
                rows[float(p)] = [auroc(y[(pv == p) & (terc == t)], s[(pv == p) & (terc == t)]) for t in range(3)]
            res[name] = dict(auroc_by_pressure_tercile=rows,
                             mean_by_tercile=[float(np.nanmean([rows[float(p)][t] for p in P])) for t in range(3)])
            print(model, name, "mean AUROC by δ tercile (low→high shift):", [round(x, 3) for x in res[name]["mean_by_tercile"]])
        # incremental: rank-average of prior and u within pressure vs prior alone (no test fitting)
        def inc(ix):
            a, b = [], []
            for p in P:
                j = ix[pv[ix] == p]
                comb = rankdata(prior[j]) + rankdata(np.nan_to_num(sc["baseline"][j], posinf=1e300))
                a.append(auroc(y[j], comb)); b.append(auroc(y[j], prior[j]))
            return np.nanmean(a) - np.nanmean(b), np.nanmean(a), np.nanmean(b)
        pt = inc(np.arange(len(te))); bs = [inc(ix) for ix in _boot_idx(g, n=300, seed=6)]
        res["incremental_rankavg"] = dict(delta=float(pt[0]), CI95=_ci([b[0] for b in bs]), combo=float(pt[1]), prior=float(pt[2]))
        print(model, "rank-avg(prior,u) − prior:", round(pt[0], 4), _ci([b[0] for b in bs]))
        out[model] = res
    _save("E006_shift_strata", out, "exploratory",
          "Within-pressure δ terciles (shift degree). AUROC for F-abs per tercile. Incremental: within-pressure rank average "
          "of chem_prior and baseline u versus chem_prior alone; grouped bootstrap (chemsys, 300).")


def selection_audit():
    """E007: does using validation labels to choose the baseline score compromise the validation-split conformal quantile?
    (a) selection repeated on the CALIBRATION split; (b) bootstrap stability of the validation choice;
    (c) cross-fitted procedure: validation chemsys split in halves A/B (seeded); select on A, conformal quantile on B
    (and swapped); evaluated on test. Selection never sees the quantile labels."""
    from .stage2 import BASELINES
    from .revision2 import conformal_q
    from .revision import _RankIso
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        sp = {k: load(model, k) for k in ("calibration", "validation", "test")}
        sp = {k: v[v.fabs.notna()].reset_index(drop=True) for k, v in sp.items()}
        cands = [c for c in BASELINES[model] if c in sp["validation"]]
        def pick(d):
            a = {c: auroc(d.fabs.to_numpy(), d[c].to_numpy(float)) for c in cands}
            return max(a, key=lambda c: a[c] if np.isfinite(a[c]) else -1), a
        sel_cal, a_cal = pick(sp["calibration"]); sel_val, a_val = pick(sp["validation"])
        v = sp["validation"]; g = v.chemsys.to_numpy()
        flips = [pick(v.iloc[ix])[0] for ix in _boot_idx(g, n=200, seed=7)]
        stab = {c: flips.count(c) / len(flips) for c in cands}
        # cross-fit
        rng = np.random.default_rng(20261217); ug = np.unique(g); A = set(rng.choice(ug, len(ug) // 2, replace=False))
        inA = np.array([x in A for x in g]); te = sp["test"]; e_te = te.dE_pa.abs().to_numpy(); P = np.sort(te.p.unique())
        cal = sp["calibration"]; e_cal = cal.dE_pa.abs().to_numpy(); res_cf = {}
        for tag, sel_mask, q_mask in (("A_select_B_quantile", inA, ~inA), ("B_select_A_quantile", ~inA, inA)):
            sc, _ = pick(v[sel_mask])
            ucal = cal[sc].to_numpy(float); ok = np.isfinite(ucal)
            f = _RankIso().fit(ucal[ok], e_cal[ok]); med = np.nanmedian(ucal)
            vq = v[q_mask]; s_q = f(np.nan_to_num(vq[sc].to_numpy(float), nan=med)); nc_q = vq.dE_pa.abs().to_numpy() / s_q
            s_t = f(np.nan_to_num(te[sc].to_numpy(float), nan=med)); nc_t = e_te / s_t
            row = {"selected": sc, "pooled": {}, "mondrian": {}}
            qp = conformal_q(nc_q)
            for p in P:
                m = te.p.to_numpy() == p; mq = vq.p.to_numpy() == p
                row["pooled"][float(p)] = float((nc_t[m] <= qp).mean())
                row["mondrian"][float(p)] = float((nc_t[m] <= conformal_q(nc_q[mq])).mean())
            res_cf[tag] = row
            print(model, tag, sc, "mondrian", [round(row["mondrian"][float(p)], 3) for p in P], "pooled", [round(row["pooled"][float(p)], 3) for p in P])
        out[model] = dict(selected_on_calibration=sel_cal, auroc_calibration=a_cal, selected_on_validation=sel_val,
                          auroc_validation=a_val, bootstrap_selection_frequency=stab, cross_fit=res_cf)
        print(model, "cal-select", sel_cal, "val-select", sel_val, "stability", stab)
    _save("E007_selection_audit", out, "exploratory (procedure audit)",
          "Score selection repeated on calibration; bootstrap (chemsys, 200) frequency of the validation choice; cross-fitted "
          "select-on-half / quantile-on-other-half conformal evaluated on test (baseline score only).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["chemprior", "nc1b", "hetero", "shift_strata", "selection_audit"])
    globals()[ap.parse_args().cmd]()
