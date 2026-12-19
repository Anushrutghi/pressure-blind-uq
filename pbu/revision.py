"""Revision analyses requested by external review (2026-12-16). NOT confirmatory: the frozen R1/R2 results stand unchanged.

Labels (reported in every output):
  secondary   = pre-listed in protocol v6 §S4 (coverage, ENCE, per-bin results, sweep curves)
  exploratory = post hoc

Frozen objects are only *used*: freeze.json baselines and C coefficients, calibration-split fits. Nothing is tuned on test.

Usage (PBU_LATENT_DIR=latent_kaggle PYTHONPATH=.):
  python -m pbu.revision r1norm     # R1 scale-free shared error (exploratory)
  python -m pbu.revision calib      # conformal coverage, ENCE, risk-coverage (secondary)
  python -m pbu.revision select     # DFT selection efficiency at fixed budgets (exploratory)
  python -m pbu.revision physics    # force/stress blindness index, δ physics, δ transfer to MatterSim (exploratory)
  python -m pbu.revision r3         # phase-ranking case study (descriptive)
"""
import argparse, json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr

from . import registry
from .stage2 import load, auroc, _c_score, OUT, FABS, N_BOOT, SP

MACE, ORB, MS = "mace_mp_0_medium", "orb_v3_conservative_inf_omat", "mattersim_v1_5m"
DELTA_REF = {MACE: "delta_max_mptrj", ORB: "delta_max_omat24", MS: "delta_max_mptrj"}
GPA_TO_EV_A3 = 1 / 160.21766208


def _fz():
    return json.loads((OUT / "freeze.json").read_text())


def _boot_idx(groups, n=N_BOOT, seed=0):
    """Yield index arrays of a grouped (chemsys) bootstrap."""
    g = np.asarray(groups); uq, inv = np.unique(g, return_inverse=True)
    members = [np.flatnonzero(inv == k) for k in range(len(uq))]
    rng = np.random.default_rng(seed)
    for _ in range(n):
        yield np.concatenate([members[k] for k in rng.choice(len(uq), len(uq))])


def _ci(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else [np.nan, np.nan]


def _save(name, obj, label, note=""):
    OUT.mkdir(parents=True, exist_ok=True)
    obj = {"analysis_label": label, "note": note, **obj}
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=2, default=float))
    registry.log("run", stage=3, task=f"revision_{name}", split_id="test", output=f"results/stage2/{name}.json",
                 note=f"{label}; external-review revision", status="ok")
    print("wrote", name)


# ---------------------------------------------------------------- R1 scale-free -----------------------------------
def shared_z(a, b):
    """Shared fraction on per-model standardised errors. Equals (1 + Pearson rho)/2 exactly."""
    za = (a - a.mean()) / a.std(); zb = (b - b.mean()) / b.std()
    c = (za + zb) / 2
    return float(c.var() / ((za.var() + zb.var()) / 2))


def _mad_scale(x):
    med = np.median(x); mad = np.median(np.abs(x - med)) * 1.4826
    return (x - med) / mad if mad > 0 else x * np.nan


def _pair_stats(a, b):
    ra, rb = _mad_scale(a), _mad_scale(b)
    ra, rb = np.clip(ra, -5, 5), np.clip(rb, -5, 5)          # winsorised at 5 robust SDs
    return dict(S_z=shared_z(a, b), pearson=float(pearsonr(a, b).statistic), spearman=float(spearmanr(a, b).statistic),
                S_robust=shared_z(ra, rb))


def r1norm():
    errs = {m: load(m, "test")[["uid", "chemsys", "p", "dE_pa"]] for m in (MACE, ORB, MS)}
    out = {}
    for a, b, kind in ((MACE, ORB, "disjoint"), (MACE, MS, "shared"), (ORB, MS, "partly shared (Alexandria)")):
        d = errs[a].merge(errs[b][["uid", "dE_pa"]], on="uid", suffixes=("_a", "_b")).dropna().reset_index(drop=True)
        P = np.sort(d.p.unique()); pidx = [np.flatnonzero(d.p.to_numpy() == p) for p in P]
        A, B = d.dE_pa_a.to_numpy(), d.dE_pa_b.to_numpy()

        def stats(ix):
            per = {}
            pv = d.p.to_numpy()[ix]
            for p in P:
                j = ix[pv == p]
                per[p] = _pair_stats(A[j], B[j])
            return per
        point = stats(np.arange(len(d)))
        keys = ["S_z", "pearson", "spearman", "S_robust"]
        boots = {k: [] for k in keys}; trends = {k: [] for k in keys}
        for ix in _boot_idx(d.chemsys.to_numpy()):
            s = stats(ix)
            for k in keys:
                vals = [s[p][k] for p in P]; boots[k].append(vals)
                trends[k].append(spearmanr(P, vals).statistic)
        res = {"kind": kind, "n_per_pressure": {float(p): int(len(i)) for p, i in zip(P, pidx)}}
        for k in keys:
            arr = np.array(boots[k])
            res[k] = {float(p): dict(value=point[p][k], ci=_ci(arr[:, i])) for i, p in enumerate(P)}
            res[k + "_trend"] = dict(value=float(spearmanr(P, [point[p][k] for p in P]).statistic), ci=_ci(trends[k]))
        out[f"{a}|{b}"] = res
        print(a, b, {k: [round(point[p][k], 3) for p in P] for k in keys})
    _save("r1_scalefree_test", out, "exploratory",
          "Pre-registered S_b unchanged (r1_test.json). Scale-free versions: S_z=(1+rho)/2 on per-model z-scored errors; "
          "S_robust on MAD-scaled errors winsorised at ±5. E2 only: E1 flags exist for calibration only.")


# ---------------------------------------------------------------- calibration -------------------------------------
def _scores(model, d, fz):
    best = fz["best_baseline"][model]; cfz = fz["C_T1"][model]
    return {"baseline": d[best].to_numpy(float), "C": _c_score(d, cfz), "delta": d[DELTA_REF[model]].to_numpy(float)}


class _RankIso:
    """s(u): isotonic regression of |ΔE| on the calibration-percentile of u (handles u = +inf as rank 1)."""
    def fit(self, u, err):
        from sklearn.isotonic import IsotonicRegression
        self.ref = np.sort(u[np.isfinite(u) | (u > 0)])
        r = self._rank(u)
        self.iso = IsotonicRegression(out_of_bounds="clip", y_min=1e-6).fit(r, err)
        return self

    def _rank(self, u):
        return np.searchsorted(self.ref, u, side="right") / len(self.ref)

    def __call__(self, u):
        return self.iso.predict(self._rank(u))


def calib():
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        cal = load(model, "calibration"); cal = cal[cal.fabs.notna()].reset_index(drop=True)
        te = load(model, "test"); te = te[te.fabs.notna()].reset_index(drop=True)
        sc_cal, sc_te = _scores(model, cal, fz), _scores(model, te, fz)
        ecal, ete = cal.dE_pa.abs().to_numpy(), te.dE_pa.abs().to_numpy()
        P = np.sort(te.p.unique()); res = {}
        for name in ("none", "baseline", "C"):
            if name == "none":
                s_cal, s_te = np.ones_like(ecal), np.ones_like(ete)
            else:
                ok = np.isfinite(sc_cal[name])
                f = _RankIso().fit(sc_cal[name][ok], ecal[ok])
                s_cal, s_te = f(np.nan_to_num(sc_cal[name], nan=np.nanmedian(sc_cal[name]))), \
                    f(np.nan_to_num(sc_te[name], nan=np.nanmedian(sc_te[name])))
            nc_cal, nc_te = ecal / s_cal, ete / s_te
            n = len(nc_cal); q_pool = np.quantile(nc_cal, min(1, np.ceil((n + 1) * 0.9) / n))
            r = {"pooled": {}, "mondrian": {}, "ence": {}, "s_vs_err": {}}
            for p in P:
                mt, mc = te.p.to_numpy() == p, cal.p.to_numpy() == p
                cov = float(np.mean(nc_te[mt] <= q_pool)); width = float(np.median(q_pool * s_te[mt]))
                nc = nc_cal[mc]; qm = np.quantile(nc, min(1, np.ceil((len(nc) + 1) * 0.9) / len(nc)))
                r["pooled"][float(p)] = dict(coverage=cov, median_halfwidth_meV=1000 * width)
                r["mondrian"][float(p)] = dict(coverage=float(np.mean(nc_te[mt] <= qm)),
                                               median_halfwidth_meV=1000 * float(np.median(qm * s_te[mt])))
                if name != "none":
                    sp, ep = s_te[mt], ete[mt]
                    bins = np.quantile(sp, np.linspace(0, 1, 11)); k = np.clip(np.searchsorted(bins, sp, side="right") - 1, 0, 9)
                    pairs = [(sp[k == j].mean(), ep[k == j].mean()) for j in range(10) if (k == j).sum() > 0]
                    r["ence"][float(p)] = float(np.mean([abs(o - s) / s for s, o in pairs]))
                    r["s_vs_err"][float(p)] = [[1000 * s, 1000 * o] for s, o in pairs]
            res[name] = r
            print(model, name, "pooled cov", {int(p): round(r["pooled"][p]["coverage"], 3) for p in r["pooled"]})
        # risk–coverage (within pressure): retained MAE and failure rate after rejecting top x% by score
        rc = {}
        fr = np.linspace(0, 0.9, 19)
        for name in ("baseline", "C", "delta", "oracle", "random"):
            curves = []
            for p in P:
                m = te.p.to_numpy() == p; e = ete[m]; y = te.fabs.to_numpy()[m]
                s = {"oracle": e, "random": np.random.default_rng(int(p)).random(m.sum())}.get(name)
                if s is None:
                    s = np.nan_to_num(sc_te[name][m], nan=-np.inf)
                order = np.argsort(-s, kind="stable")
                curves.append([(float(e[order[int(round(f * len(e))):]].mean()), float(y[order[int(round(f * len(e))):]].mean())) for f in fr])
            rc[name] = dict(reject_frac=fr.tolist(), mae_meV=[1000 * np.mean([c[i][0] for c in curves]) for i in range(len(fr))],
                            fail_rate=[float(np.mean([c[i][1] for c in curves])) for i in range(len(fr))])
        out[model] = dict(conformal=res, risk_coverage_within_pressure_mean=rc, n_cal=len(cal), n_test=len(te))
    _save("calibration_test", out, "secondary (coverage, ENCE pre-listed); risk-coverage exploratory",
          "s(u) = isotonic |ΔE| on calibration-percentile of score, fit on calibration. Split-conformal 90% on |ΔE|/s: "
          "'pooled' = one quantile over all calibration pressures; 'mondrian' = per pressure. Evaluated on test.")


# ---------------------------------------------------------------- DFT selection -----------------------------------
BUDGETS = [0.05, 0.10, 0.20, 0.30]


def _recall_at(y, s, k):
    n = max(1, int(round(k * len(y)))); top = np.argsort(-s, kind="stable")[:n]
    return y[top].sum() / max(1, y.sum())


def _calls_for(y, s, target):
    order = np.argsort(-s, kind="stable"); c = np.cumsum(y[order]) / max(1, y.sum())
    return float((np.searchsorted(c, target) + 1) / len(y))


def select():
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        te = load(model, "test"); te = te[te.fabs.notna()].reset_index(drop=True)
        sc = {k: np.nan_to_num(v, nan=-np.inf) for k, v in _scores(model, te, fz).items()}
        y = te.fabs.to_numpy(); pv = te.p.to_numpy(); P = np.sort(np.unique(pv))
        pidx = {p: np.flatnonzero(pv == p) for p in P}

        def metric(ix):
            r = {}
            for name, s in sc.items():
                rec = {k: [] for k in BUDGETS}; c50, c80 = [], []
                for p in P:
                    j = ix[pv[ix] == p] if ix is not None else pidx[p]
                    yy, ss = y[j], s[j]
                    if yy.sum() == 0:
                        continue
                    for k in BUDGETS:
                        rec[k].append(_recall_at(yy, ss, k))
                    c50.append(_calls_for(yy, ss, 0.5)); c80.append(_calls_for(yy, ss, 0.8))
                r[name] = dict(recall={k: float(np.mean(v)) for k, v in rec.items()},
                               calls_for_50pct=float(np.mean(c50)), calls_for_80pct=float(np.mean(c80)))
            return r
        point = metric(None)
        boots = [metric(ix) for ix in _boot_idx(te.chemsys.to_numpy(), n=1000)]
        diff = {}
        for k in BUDGETS:
            diff[f"recall@{k}"] = dict(value=point["C"]["recall"][k] - point["baseline"]["recall"][k],
                                      ci=_ci([b["C"]["recall"][k] - b["baseline"]["recall"][k] for b in boots]))
        for t in ("calls_for_50pct", "calls_for_80pct"):
            diff[t] = dict(value=point["C"][t] - point["baseline"][t], ci=_ci([b["C"][t] - b["baseline"][t] for b in boots]))
        fail_rate = {float(p): float(y[pidx[p]].mean()) for p in P}
        out[model] = dict(point=point, C_minus_baseline=diff, failure_rate_by_pressure=fail_rate,
                          random_recall={k: k for k in BUDGETS},
                          random_calls_for_50pct=0.5, random_calls_for_80pct=0.8)
        print(model, json.dumps({n: {**{f"r@{k}": round(v["recall"][k], 3) for k in BUDGETS},
                                     "c80": round(v["calls_for_80pct"], 3)} for n, v in point.items()}))
        print("  C-base", {k: (round(v["value"], 4), np.round(v["ci"], 4).tolist()) for k, v in diff.items()})
    _save("dft_selection_test", out, "exploratory",
          "Within each pressure bin: select the top k% structures by score for DFT recomputation. recall = share of F-abs "
          "failures caught; calls_for_X = fraction of structures that must be recomputed to catch X% of failures "
          "(random: X). Averaged over pressure bins; grouped bootstrap (chemsys, 1,000) for C − baseline.")


# ---------------------------------------------------------------- physics -----------------------------------------
def physics():
    fz = _fz(); out = {}
    for model in (MACE, ORB, MS):
        te = load(model, "test"); te = te[te.fabs.notna()].reset_index(drop=True)
        te["dP"] = (te.P_pred - te.P_dft).abs(); te["absE"] = te.dE_pa.abs()
        P = np.sort(te.p.unique()); r = {}
        r["errors_by_pressure"] = {float(p): dict(F_rmse_med=float(g.F_rmse.median()), F_maxerr_med=float(g.F_maxerr.median()),
                                                  dP_med=float(g.dP.median()), dP_signed_med=float((g.P_pred - g.P_dft).median()),
                                                  dSdev_med=float(g.dSdev_F.median()), n=int(len(g)))
                                   for p, g in te.groupby("p")}
        dcol = DELTA_REF[model]
        r["delta_within_pressure_spearman"] = {float(p): dict(absE=float(spearmanr(g[dcol], g.absE).statistic),
                                                              F_maxerr=float(spearmanr(g[dcol], g.F_maxerr).statistic),
                                                              dP=float(spearmanr(g[dcol], g.dP).statistic))
                                               for p, g in te.groupby("p")}
        r["delta_only_auroc_within_pressure"] = {float(p): auroc(g.fabs.to_numpy(), g[dcol].to_numpy(float)) for p, g in te.groupby("p")}
        if model in fz["best_baseline"]:
            sc = ["u_lat_max", "v_seed"] if model == MACE else ["u_orbconf", "u_orbconf_mean"]
            B = {}
            for s in sc:
                for tgt in ("absE", "F_rmse", "F_maxerr", "dP"):
                    vals = {float(p): float(spearmanr(g[s], g[tgt]).statistic) for p, g in te.groupby("p")}
                    def d150(x, s=s, tgt=tgt):
                        g0, g1 = x[x.p == P[0]], x[x.p == P[-1]]
                        return spearmanr(g1[s], g1[tgt]).statistic - spearmanr(g0[s], g0[tgt]).statistic
                    sub = te[te.p.isin([P[0], P[-1]])].reset_index(drop=True)
                    bs = [d150(sub.iloc[ix]) for ix in _boot_idx(sub.chemsys.to_numpy(), n=1000)]
                    B[f"{s}|{tgt}"] = dict(by_pressure=vals, B150_minus_B0=d150(sub), ci=_ci(bs))
            r["blindness_index_other_targets"] = B
        out[model] = r
        print(model, "δ-only within-P AUROC", {int(k): round(v, 3) for k, v in r["delta_only_auroc_within_pressure"].items()})
        if "blindness_index_other_targets" in r:
            for k, v in r["blindness_index_other_targets"].items():
                print("  ", k, {int(p): round(x, 2) for p, x in v["by_pressure"].items()}, "Δ", round(v["B150_minus_B0"], 3), np.round(v["ci"], 3))
    _save("physics_test", out, "exploratory",
          "Test split. B(P) recomputed with force RMSE, max force error and |ΔP| as targets. δ-only AUROC for MatterSim "
          "uses the MPtrj reference (a proxy for its training data): a label-free transfer check, not R4.")


# ---------------------------------------------------------------- R3 case study -----------------------------------
def r3():
    from pymatgen.core import Composition
    from .data import load_records
    rf = {r.uid: Composition(r.formula).reduced_formula for r in load_records()}
    fz = _fz(); out = {}
    for model, splits in ((MACE, ("calibration", "validation", "test")), (ORB, ("calibration", "validation", "test")),
                          (MS, ("calibration", "test"))):
        d = pd.concat([load(m := model, s).assign(split=s) for s in splits], ignore_index=True)
        d = d[np.isfinite(d.dE_pa)].reset_index(drop=True)
        d["rf"] = d.uid.map(rf)
        d["H_pa"] = d.E_dft / d.natoms + d.p * GPA_TO_EV_A3 * d.vol_pa
        u = fz["best_baseline"].get(model)
        rows = []
        for (f, p), g in d.groupby(["rf", "p"]):
            if g.mat_id.nunique() < 2:
                continue
            g = g.reset_index(drop=True)
            for i in range(len(g)):
                for j in range(i + 1, len(g)):
                    a, b = g.iloc[i], g.iloc[j]
                    dh = a.H_pa - b.H_pa; dh_m = dh + (a.dE_pa - b.dE_pa)
                    rows.append(dict(rf=f, p=p, split=a.split, dH_dft=dh, dH_err=dh_m - dh,
                                     wrong=float(np.sign(dh_m) != np.sign(dh)),
                                     u_pair=(max(a[u], b[u]) if u else np.nan),
                                     delta_pair=max(a[DELTA_REF[model]], b[DELTA_REF[model]])))
        pr = pd.DataFrame(rows)
        n_all = len(pr); pr = pr[pr.dH_dft.abs() > FABS]
        res = dict(n_pairs_total=n_all, n_pairs_after_margin=len(pr), n_formulas=int(pr.rf.nunique()),
                   splits=list(splits), by_pressure={})
        for p, g in pr.groupby("p"):
            e = dict(n=int(len(g)), wrong_rate=float(g.wrong.mean()), median_abs_dH_err_meV=1000 * float(g.dH_err.abs().median()),
                     auroc_delta=auroc(g.wrong.to_numpy(), g.delta_pair.to_numpy(float)))
            if u:
                e["auroc_u"] = auroc(g.wrong.to_numpy(), g.u_pair.to_numpy(float))
            res["by_pressure"][float(p)] = e
        y = pr.wrong.to_numpy()
        res["pooled"] = dict(wrong_rate=float(y.mean()), auroc_delta=auroc(y, pr.delta_pair.to_numpy(float)),
                             auroc_u=(auroc(y, pr.u_pair.to_numpy(float)) if u else None))
        out[model] = res
        print(model, n_all, len(pr), {int(p): (v["n"], round(v["wrong_rate"], 3), round(v.get("auroc_u", np.nan), 2)) for p, v in res["by_pressure"].items()})
    _save("r3_case_study", out, "descriptive (E3 option a)",
          "Polymorph pairs = same reduced formula, same pressure, both relaxed by DFT at that pressure. H/atom = E/atom + P·V/atom. "
          "Pairs with |ΔH_DFT| ≤ 25 meV/atom dropped (fixed margin in place of a DFT-convergence audit). Calibration+validation+test "
          "pooled (MatterSim: calibration+test), so not a held-out test; S3 E3 gate (≥100 groups, ≥300 pairs) assessed in text.")


# ---------------------------------------------------------------- threshold sweep ---------------------------------
SWEEP_MEV = [5, 10, 25, 50, 100, 250, 500]   # 5–100 pre-listed (v6 §F-abs sweep); 250, 500 exploratory


def sweep():
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        te = load(model, "test"); te = te[te.fabs.notna()].reset_index(drop=True)
        sc = _scores(model, te, fz); e = te.dE_pa.abs().to_numpy(); pv = te.p.to_numpy(); P = np.sort(np.unique(pv))
        r = {}
        for t in SWEEP_MEV:
            y = (e > t / 1000).astype(float)
            row = {"fail_rate": {float(p): float(y[pv == p].mean()) for p in P}}
            for name, s in sc.items():
                row[name] = {float(p): auroc(y[pv == p], s[pv == p]) for p in P}
                row[name + "_pooled"] = auroc(y, s)
            r[t] = row
            print(model, t, "meV", {n: [round(row[n][p], 2) for p in P] for n in ("baseline", "C")},
                  "fail", [round(row["fail_rate"][p], 2) for p in P])
        out[model] = r
    _save("threshold_sweep_test", out, "secondary (5–100 meV pre-listed); 250–500 meV exploratory",
          "Within-pressure AUROC of frozen baseline, C and δ for F-abs at each energy threshold.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["r1norm", "calib", "select", "physics", "r3", "sweep"])
    a = ap.parse_args(); globals()[a.cmd]()
