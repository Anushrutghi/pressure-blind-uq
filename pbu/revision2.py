"""Revision 2 analyses (third external review, 2026-12-17). NOT confirmatory: frozen R1/R2 results stand unchanged.

  calib2     valid split-conformal: s(u) and C fitted on calibration; conformal quantile on the untouched VALIDATION
             split; evaluated on test. Structure-level, group-weighted (1/|group|) and group-level (max per chemsys)
             variants, pooled and per pressure (Mondrian).                                   [secondary: coverage]
  detect     imbalance-aware metrics: prevalence, PR-AUC (failure and success class), balanced accuracy at a
             calibration-frozen operating point, catastrophic thresholds, DFT-call CIs.       [exploratory]
  r1sim      simulation validating shared-error metrics under unequal error scales.          [exploratory]
  decompose  ΔE = pressure bias + material offset + residual; which component each score tracks. [exploratory]

Usage: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. python -m pbu.revision2 <cmd>
"""
import argparse, json
from math import ceil
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, pearsonr
from sklearn.metrics import average_precision_score

from .stage2 import load, auroc
from .stats import shared_fraction
from .revision import _fz, _scores, _RankIso, _save, _ci, _boot_idx, _calls_for, shared_z, _mad_scale, MACE, ORB, MS

ALPHA = 0.10


# ---------------------------------------------------------------- conformal helpers -------------------------------
def conformal_q(nc, alpha=ALPHA):
    """Split-conformal quantile: the ceil((n+1)(1-alpha))-th smallest score (inf if it exceeds n)."""
    s = np.sort(np.asarray(nc, float)); n = len(s); k = ceil((n + 1) * (1 - alpha))
    return float(s[k - 1]) if k <= n else float("inf")


def weighted_conformal_q(nc, groups, alpha=ALPHA):
    """Group-weighted quantile: each structure weighted 1/|its group| (every group has total weight 1).
    Level ceil((G+1)(1-alpha))/G over G groups; reduces exactly to conformal_q when every group has size 1."""
    nc = np.asarray(nc, float); g = np.asarray(groups)
    _, inv, cnt = np.unique(g, return_inverse=True, return_counts=True)
    G = len(cnt); w = 1.0 / cnt[inv]
    k = ceil((G + 1) * (1 - alpha))
    if k > G:
        return float("inf")
    o = np.argsort(nc, kind="stable"); cw = np.cumsum(w[o])
    return float(nc[o][np.searchsorted(cw, k - 1e-9)])


def group_conformal_q(nc, groups, alpha=ALPHA):
    """Group-level quantile: nonconformity of a group = max over its members. Valid under exchangeable groups
    and gives simultaneous coverage of all members of a new group with probability >= 1-alpha."""
    m = pd.Series(np.asarray(nc, float)).groupby(np.asarray(groups)).max().to_numpy()
    return conformal_q(m, alpha)


def _grouped_cov_ci(cov, groups, n=1000, seed=0):
    g = pd.DataFrame({"c": cov.astype(float), "g": groups}).groupby("g").c.agg(["sum", "count"])
    s, c = g["sum"].to_numpy(), g["count"].to_numpy(); rng = np.random.default_rng(seed)
    ix = rng.integers(0, len(s), size=(n, len(s)))
    return _ci(s[ix].sum(1) / c[ix].sum(1))


def calib2():
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        sp = {k: load(model, k) for k in ("calibration", "validation", "test")}
        sp = {k: v[v.fabs.notna()].reset_index(drop=True) for k, v in sp.items()}
        cal, val, te = sp["calibration"], sp["validation"], sp["test"]
        sc = {k: _scores(model, v, fz) for k, v in sp.items()}
        e = {k: v.dE_pa.abs().to_numpy() for k, v in sp.items()}
        P = np.sort(te.p.unique()); res = {}
        for name in ("none", "baseline", "C"):
            if name == "none":
                s = {k: np.ones(len(v)) for k, v in sp.items()}
            else:
                ok = np.isfinite(sc["calibration"][name])
                f = _RankIso().fit(sc["calibration"][name][ok], e["calibration"][ok])
                med = np.nanmedian(sc["calibration"][name])
                s = {k: f(np.nan_to_num(sc[k][name], nan=med)) for k in sp}
            nc = {k: e[k] / s[k] for k in sp}
            vg, vp = val.chemsys.to_numpy(), val.p.to_numpy()
            # quantiles on VALIDATION only
            Q = {"structure": {"pooled": conformal_q(nc["validation"])},
                 "group_weighted": {"pooled": weighted_conformal_q(nc["validation"], vg)},
                 "group_max": {"pooled": group_conformal_q(nc["validation"], vg)}}
            for p in P:
                m = vp == p
                Q["structure"][p] = conformal_q(nc["validation"][m])
                Q["group_weighted"][p] = weighted_conformal_q(nc["validation"][m], vg[m])
                Q["group_max"][p] = group_conformal_q(nc["validation"][m], vg[m])
            r = {}
            tg, tp = te.chemsys.to_numpy(), te.p.to_numpy()
            for var in Q:
                for mode in ("pooled", "mondrian"):
                    rows = {}
                    for p in P:
                        m = tp == p; q = Q[var]["pooled"] if mode == "pooled" else Q[var][p]
                        cov = nc["test"][m] <= q
                        per_g = pd.Series(cov).groupby(tg[m]).agg(["mean", "min"])
                        rows[float(p)] = dict(coverage=float(cov.mean()), coverage_CI95=_grouped_cov_ci(cov, tg[m]),
                                              group_simultaneous_coverage=float(per_g["min"].mean()),
                                              median_halfwidth_meV=1000 * float(np.median(q * s["test"][m])),
                                              n_test=int(m.sum()), n_groups=int(len(per_g)))
                    # per-chemsys coverage over all pressures (groups with >= 7 test structures)
                    qv = np.array([Q[var]["pooled"] if mode == "pooled" else Q[var][p] for p in tp])
                    pg = pd.Series(nc["test"] <= qv).groupby(tg).agg(["mean", "count"])
                    pg = pg[pg["count"] >= 7]["mean"]
                    r[f"{var}|{mode}"] = dict(by_pressure=rows, per_chemsys=dict(
                        n_groups=int(len(pg)), share_ge_0p8=float((pg >= 0.8).mean()), p10=float(pg.quantile(0.1))))
            res[name] = dict(quantiles={v: {str(k): float(x) for k, x in d.items()} for v, d in Q.items()}, variants=r)
            for key in ("structure|pooled", "structure|mondrian", "group_weighted|mondrian", "group_max|mondrian"):
                print(model, name, key, [round(r[key]["by_pressure"][float(p)]["coverage"], 3) for p in P])
        out[model] = dict(results=res, n=dict(calibration=len(cal), validation=len(val), test=len(te)))
    _save("calibration_v2_test", out, "secondary (coverage pre-listed); group variants exploratory",
          "Supersedes calibration_test.json conformal numbers (there s(u) and the quantile shared the calibration split, "
          "on which C was also fitted, so no finite-sample guarantee). Here: C and s(u) fitted on calibration; conformal "
          "quantile on the chemsys-disjoint VALIDATION split (used before only to choose the best baseline score); "
          "evaluated on test. Target 90%. Coverage is empirical; validity assumes exchangeable chemical systems.")


# ---------------------------------------------------------------- imbalance-aware detection -----------------------
def _ap(y, s):
    return float(average_precision_score(y, s)) if 0 < y.sum() < len(y) else float("nan")


def detect():
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        cal = load(model, "calibration"); cal = cal[cal.fabs.notna()].reset_index(drop=True)
        te = load(model, "test"); te = te[te.fabs.notna()].reset_index(drop=True)
        scc = {k: np.nan_to_num(v, nan=-np.inf) for k, v in _scores(model, cal, fz).items()}
        sct = {k: np.nan_to_num(v, nan=-np.inf) for k, v in _scores(model, te, fz).items()}
        y = te.fabs.to_numpy().astype(int); yc = cal.fabs.to_numpy().astype(int)
        et = te.dE_pa.abs().to_numpy(); tp, cp = te.p.to_numpy(), cal.p.to_numpy(); P = np.sort(np.unique(tp))
        g = te.chemsys.to_numpy()
        # operating point: per pressure, threshold giving 80% recall of failures on CALIBRATION (frozen)
        thr = {n: {p: float(np.quantile(scc[n][(cp == p) & (yc == 1)], 0.2)) for p in P} for n in scc}

        def metrics(ix):
            r = {}
            for n, s in sct.items():
                d = {}
                for p in P:
                    j = ix[tp[ix] == p]; yy, ss = y[j], s[j]
                    pred = ss >= thr[n][p]
                    rec = pred[yy == 1].mean() if yy.sum() else np.nan
                    spec = (~pred[yy == 0]).mean() if (yy == 0).sum() else np.nan
                    d[p] = dict(ap_fail=_ap(yy, ss), ap_success=_ap(1 - yy, -ss), recall=rec, specificity=spec,
                                balanced_acc=np.nanmean([rec, spec]),
                                ap_cat250=_ap((et[j] > 0.25).astype(int), ss), ap_cat500=_ap((et[j] > 0.5).astype(int), ss),
                                calls80=_calls_for(yy, ss, 0.8) if yy.sum() else np.nan)
                r[n] = d
            return r
        allix = np.arange(len(te)); point = metrics(allix)
        boots = [metrics(ix) for ix in _boot_idx(g, n=500, seed=1)]
        res = {}
        for n in sct:
            res[n] = {}
            for p in P:
                row = {}
                for k, v in point[n][p].items():
                    row[k] = dict(value=float(v), CI95=_ci([b[n][p][k] for b in boots]))
                res[n][float(p)] = row
        diff = {}
        for p in P:
            diff[float(p)] = {k: dict(value=float(point["C"][p][k] - point["baseline"][p][k]),
                                      CI95=_ci([b["C"][p][k] - b["baseline"][p][k] for b in boots]))
                              for k in ("ap_fail", "ap_success", "balanced_acc", "calls80")}
        prev = {float(p): dict(fail_25=float(y[tp == p].mean()), cat_250=float((et[tp == p] > 0.25).mean()),
                               cat_500=float((et[tp == p] > 0.5).mean())) for p in P}
        out[model] = dict(prevalence=prev, by_score=res, C_minus_baseline=diff,
                          thresholds_from_calibration={n: {str(p): v for p, v in t.items()} for n, t in thr.items()})
        for n in sct:
            print(model, n, "APfail", [round(point[n][p]["ap_fail"], 2) for p in P],
                  "APsucc", [round(point[n][p]["ap_success"], 2) for p in P],
                  "BA", [round(point[n][p]["balanced_acc"], 2) for p in P])
        print(model, "prev", [round(prev[float(p)]["fail_25"], 2) for p in P])
    _save("detection_imbalance_test", out, "exploratory",
          "Within each pressure bin on test. AP = average precision (PR-AUC); random AP = prevalence (failure class) or "
          "1 − prevalence (success class). Operating point: per-pressure threshold giving 80% failure recall on the "
          "calibration split, frozen, applied to test. Catastrophic = |ΔE| > 250 / 500 meV/atom. calls80 = fraction of "
          "structures recomputed to catch 80% of failures. Grouped bootstrap (chemsys, 500).")


# ---------------------------------------------------------------- R1 metric simulation ----------------------------
def simulate_pair(rho, ratio, n, rng, heavy=False):
    if heavy:
        z1, z2 = rng.standard_t(3, n), rng.standard_t(3, n)
    else:
        z1, z2 = rng.standard_normal(n), rng.standard_normal(n)
    a = z1; b = np.sqrt(ratio) * (rho * z1 + np.sqrt(1 - rho ** 2) * z2)
    return a, b


def sim_metrics(a, b):
    ra, rb = np.clip(_mad_scale(a), -5, 5), np.clip(_mad_scale(b), -5, 5)
    return dict(S_b=shared_fraction(np.vstack([a, b])), S_z=shared_z(a, b),
                rho_from_S_z=2 * shared_z(a, b) - 1, spearman=float(spearmanr(a, b).statistic),
                rho_from_S_robust=2 * shared_z(ra, rb) - 1)


def r1sim():
    rng = np.random.default_rng(0); rows = []
    for heavy in (False, True):
        for rho in (0.0, 0.2, 0.5, 0.8):
            for ratio in (1, 45, 3270):
                ms = [sim_metrics(*simulate_pair(rho, ratio, 3640, rng, heavy)) for _ in range(200)]
                row = dict(noise="t3" if heavy else "gaussian", rho=rho, var_ratio=ratio,
                           S_b_analytic=(1 + ratio + 2 * rho * np.sqrt(ratio)) / (2 * (1 + ratio)))
                for k in ms[0]:
                    v = np.array([m[k] for m in ms]); row[k] = float(v.mean()); row[k + "_sd"] = float(v.std())
                rows.append(row)
                print(row["noise"], rho, ratio, {k: round(row[k], 3) for k in ("S_b", "rho_from_S_z", "spearman", "rho_from_S_robust")})
    pd.DataFrame(rows).to_csv("results/stage2/r1_simulation.csv", index=False)
    _save("r1_simulation", dict(rows=rows), "exploratory (method validation; no data)",
          "n = 3,640 per pressure bin (test size), 200 replicates. S_b = pre-registered shared fraction; analytic "
          "S_b = (1 + r + 2ρ√r) / (2(1 + r)) for variance ratio r → 1/2 as r → ∞ for any ρ. S_z = (1+ρ)/2.")


# ---------------------------------------------------------------- error decomposition -----------------------------
def decompose_frame(d):
    """d: columns p, mat_id, dE_pa. Returns bias, offset, resid with bias + offset + resid == dE_pa."""
    bias = d.groupby("p").dE_pa.transform("mean")
    r1 = d.dE_pa - bias
    offset = r1.groupby(d.mat_id).transform("mean")
    return bias, offset, r1 - offset


def decompose():
    fz = _fz(); out = {}
    for model in (MACE, ORB, MS):
        te = load(model, "test"); te = te[te.dE_pa.notna()].reset_index(drop=True)
        bias, off, res = decompose_frame(te)
        tot = te.dE_pa.var()
        shares = dict(pressure_bias=float(bias.var() / tot), material_offset=float(off.var() / tot),
                      residual=float(res.var() / tot), mean_square_bias_meV2=float((1000 * bias).pow(2).mean()))
        row = dict(variance_share=shares)
        if model != MS:
            sc = {k: v for k, v in _scores(model, te, fz).items()}
            extra = ["u_lat_max", "v_seed"] if model == MACE else ["u_orbconf", "u_orbconf_mean"]
            for c in extra:
                sc[c] = te[c].to_numpy(float)
            tp = te.p.to_numpy(); P = np.sort(np.unique(tp)); g = te.chemsys.to_numpy()
            tgt = {"abs_offset": off.abs().to_numpy(), "abs_residual": res.abs().to_numpy(), "abs_dE": te.dE_pa.abs().to_numpy(),
                   "signed_offset": off.to_numpy(), "signed_residual": res.to_numpy()}

            def stat(ix):
                o = {}
                for n, s in sc.items():
                    for t, y in tgt.items():
                        v = []
                        for p in P:
                            j = ix[tp[ix] == p]; ok = np.isfinite(s[j])
                            v.append(spearmanr(s[j][ok], y[j][ok]).statistic)
                        o[f"{n}|{t}"] = float(np.mean(v))
                return o
            pt = stat(np.arange(len(te))); bs = [stat(ix) for ix in _boot_idx(g, n=300, seed=2)]
            row["within_pressure_spearman_mean"] = {k: dict(value=v, CI95=_ci([b[k] for b in bs])) for k, v in pt.items()}
            for k, v in pt.items():
                print(model, k, round(v, 3))
        print(model, {k: round(v, 3) for k, v in shares.items()})
        out[model] = row
    _save("error_decomposition_test", out, "exploratory",
          "Targets: |component| and signed component (signed matters when the pressure bias dominates |ΔE|, as for MACE). Signed ΔE (eV/atom) on test = pressure bias (mean per pressure) + material offset (mean over pressures of each "
          "material after removing bias) + residual. Spearman of each score with |offset| and |residual| within each "
          "pressure bin, averaged over bins; grouped bootstrap (chemsys, 300).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["calib2", "detect", "r1sim", "decompose"])
    globals()[ap.parse_args().cmd]()
