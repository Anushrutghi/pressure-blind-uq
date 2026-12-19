"""Stage 2: baseline selection on VALIDATION, C fitting on CALIBRATION (T1), freeze, then R1 on TEST.

Frozen rules (definitions.md §4, §6, §11, §12):
- Primary metric: AUROC for F-abs (|ΔE/atom| > 25 meV, primary label), per model, pooled over pressures.
- Best baseline per model = highest validation AUROC among its pre-registered scores; frozen before test.
- C (T1) = logistic(z(log u_lat), z(δ_max), interaction), fit on calibration only; z from calibration.
- R1: S_b per pressure bin on test, trend = Spearman over bins, grouped-bootstrap CI (chemsys).

Usage:
  python -m pbu.stage2 select              # validation AUROCs + best baseline (no freeze)
  python -m pbu.stage2 freeze              # writes results/stage2/freeze.json + registry baseline_freeze (UNLOCKS TEST)
  python -m pbu.stage2 r1                  # R1 on the test split (requires freeze + test predictions)
"""
import argparse, hashlib, json, os
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import ROOT, registry
from .stats import shared_fraction

SP = ROOT / "results" / "singlepoints"
OUT = ROOT / "results" / "stage2"
FABS = 0.025  # eV/atom, primary threshold
N_BOOT = 2000
P_BINS = [0.0, 25.0, 50.0, 75.0, 100.0, 125.0, 150.0]

# Pre-registered baseline scores per model (pilot). Higher = less confident.
BASELINES = {
    "mace_mp_0_medium": ["u_lat_max", "v_seed"],
    "orb_v3_conservative_inf_omat": ["u_orbconf", "u_orbconf_mean"],
}
DISJOINT_PAIRS = [("mace_mp_0_medium", "orb_v3_conservative_inf_omat")]
SHARED_PAIRS = [("mace_mp_0_medium", "mattersim_v1_5m")]


def _orb_scores(d):
    k = np.arange(50)

    def red(js, how):
        if js is None:
            return np.nan
        e = np.array(json.loads(js)) @ k
        return float(e.max() if how == "max" else e.mean())
    d = d.copy()
    d["u_orbconf"] = d.confidence_per_atom.map(lambda j: red(j, "max"))
    d["u_orbconf_mean"] = d.confidence_per_atom.map(lambda j: red(j, "mean"))
    return d.drop(columns=["confidence_per_atom", "confidence_predicted_bins"])


def load(model, split):
    if split == "test" and not registry.events("baseline_freeze"):
        # Kaggle scripts rebuild the split themselves, so the lock must also hold when reading files.
        raise RuntimeError("Test split is locked until a baseline_freeze registry event exists.")
    d = pd.read_parquet(SP / f"{model}__{split}.parquet")
    if model.startswith("orb"):
        d = _orb_scores(d)
    lat = ROOT / "results" / os.environ.get("PBU_LATENT_DIR", "latent") / f"{model}__{split}__uncertainty.parquet"
    if lat.exists():
        d = d.merge(pd.read_parquet(lat)[["uid", "u_lat_max", "v_seed"]], on="uid", how="left")
    for ref in ("mptrj", "omat24"):
        f = ROOT / "results" / "delta" / f"delta__{ref}__{split}.parquet"
        if f.exists():
            d = d.merge(pd.read_parquet(f)[["uid", "delta_max"]].rename(columns={"delta_max": f"delta_max_{ref}"}), on="uid", how="left")
    # Failed or non-finite predictions have no defined label: NaN (counted and reported, never labelled 0).
    d["fabs"] = np.where(np.isfinite(d.dE_pa), (d.dE_pa.abs() > FABS).astype(float), np.nan)
    return d


def _offset(d, mu):
    """Apply frozen per-element corrections mu {Z: eV/atom} by composition fraction."""
    from .data import load_records
    comp = {}
    for r in load_records():
        z, c = np.unique(r.numbers, return_counts=True)
        comp[r.uid] = dict(zip(z.tolist(), (c / c.sum()).tolist()))
    return np.array([sum(f * mu.get(z, 0.0) for z, f in comp[u].items()) for u in d.uid])


def auroc(y, s):
    from sklearn.metrics import roc_auc_score
    y = np.asarray(y, float); s = np.asarray(s, float)
    # +inf scores (element missing from the reference) are kept and ranked as maximally uncertain (frozen rule).
    m = ~np.isnan(s) & np.isfinite(y)
    if m.sum() < 10 or len(np.unique(y[m])) < 2:
        return np.nan
    s = s[m].copy(); fin = np.isfinite(s)
    if (~fin).any():
        hi = s[fin].max() if fin.any() else 0.0
        s[s == np.inf] = hi + 1.0; s[s == -np.inf] = (s[fin].min() if fin.any() else 0.0) - 1.0
    return float(roc_auc_score(y[m].astype(int), s))


def _boot_ci(d, fn, seed=0):
    groups = d.chemsys.to_numpy(); uniq = np.unique(groups)
    idx = {g: np.flatnonzero(groups == g) for g in uniq}
    rng = np.random.default_rng(seed); vals = []
    for _ in range(N_BOOT):
        pick = np.concatenate([idx[g] for g in rng.choice(uniq, len(uniq))])
        vals.append(fn(d.iloc[pick]))
    return [float(np.nanpercentile(vals, 2.5)), float(np.nanpercentile(vals, 97.5))]


def select():
    rows, best = [], {}
    for model, scores in BASELINES.items():
        if not (SP / f"{model}__validation.parquet").exists():
            print(f"[missing] validation predictions for {model}"); continue
        d = load(model, "validation")
        for s in scores:
            if s not in d:
                print(f"[missing] score {s} for {model} on validation"); continue
            a = auroc(d.fabs.to_numpy(), d[s].to_numpy(float))
            rows.append(dict(model=model, score=s, auroc_val=a, n=len(d), n_pos=int(np.nansum(d.fabs)), n_unlabelled=int(d.fabs.isna().sum()), n_inf=int(np.isinf(d[s].to_numpy(float)).sum())))
        cand = [r for r in rows if r["model"] == model and np.isfinite(r["auroc_val"])]
        if cand:
            best[model] = max(cand, key=lambda r: r["auroc_val"])["score"]
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "baseline_validation_auroc.csv", index=False)
    print(pd.DataFrame(rows)); print("best:", best)
    return best, rows


def fit_c_t1(model, ulat_col, delta_col):
    """T1: per-model logistic fit on calibration only. Returns frozen coefficients and z-parameters."""
    from sklearn.linear_model import LogisticRegression
    d = load(model, "calibration")
    m = np.isfinite(d[ulat_col]) & np.isfinite(d[delta_col]) & (d[ulat_col] > 0) & d.fabs.notna()
    lu = np.log(d.loc[m, ulat_col].to_numpy(float)); dm = d.loc[m, delta_col].to_numpy(float)
    z = dict(lu_mean=lu.mean(), lu_sd=lu.std(), d_mean=dm.mean(), d_sd=dm.std() or 1.0)
    a = (lu - z["lu_mean"]) / z["lu_sd"]; b = (dm - z["d_mean"]) / z["d_sd"]
    X = np.column_stack([a, b, a * b])
    lr = LogisticRegression(C=1e6, max_iter=1000).fit(X, d.loc[m, "fabs"].to_numpy())
    return dict(model=model, setting="T1", ulat_col=ulat_col, delta_col=delta_col, z=z,
                beta0=float(lr.intercept_[0]), beta=lr.coef_[0].tolist(), n_fit=int(m.sum()))


def freeze():
    src = os.environ.get("PBU_LATENT_DIR", "latent")
    gate = ROOT / "results" / "pilot" / ("stage1_gate.json" if src == "latent" else f"stage1_gate__{src}.json")
    if not gate.exists():
        raise SystemExit(f"Refusing to freeze: Stage 1 gate verdict {gate.name} does not exist yet.")
    missing = [m for m in BASELINES if not (SP / f"{m}__validation.parquet").exists()]
    if missing:
        raise SystemExit(f"Refusing to freeze: validation predictions missing for {missing}.")
    if registry.events("baseline_freeze"):
        raise SystemExit("Already frozen; a second freeze is not allowed.")
    best, rows = select()
    c = {}
    for model, ucol, dcol in [("mace_mp_0_medium", "u_lat_max", "delta_max_mptrj"),
                              ("orb_v3_conservative_inf_omat", "u_orbconf", "delta_max_omat24")]:
        try:
            c[model] = fit_c_t1(model, ucol, dcol)
        except Exception as ex:
            c[model] = {"error": f"{type(ex).__name__}: {ex}"}
    def sha(f):
        return hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None
    inputs = {str(f.relative_to(ROOT)): sha(f) for f in sorted(
        [gate] + [SP / f"{m}__{sp}.parquet" for m in BASELINES for sp in ("calibration", "validation")]
        + [ROOT / "results" / src / f"mace_mp_0_medium__{sp}__uncertainty.parquet" for sp in ("calibration", "validation")]
        + [ROOT / "results" / "delta" / f"delta__{r}__{sp}.parquet" for r in ("mptrj", "omat24") for sp in ("calibration", "validation")])}
    frozen = dict(best_baseline=best, validation_auroc=rows, C_T1=c, fabs_threshold=FABS, latent_source=src,
                  inputs_sha256=inputs,
                  rules={"u_infinite": "Structures with u = inf (element missing from the latent reference) get C = 1 and baseline rank = maximal; kept, never dropped.",
                         "failed_rows": "Model-failed structures are kept as rows and counted; they enter metrics as reported in each table, never silently excluded.",
                         "primary_metric": "Test AUROC for F-abs (|dE/atom| > 25 meV), pooled, per model; grouped bootstrap by chemsys, 2000 resamples. Per-pressure AUROC and NC1 reported alongside (pressure-confound guard)."},
                  note="Frozen before first test access. Any later change must be logged as a deviation.")
    txt = json.dumps(frozen, indent=2, default=float)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "freeze.json").write_text(txt)
    registry.log("baseline_freeze", stage=2, freeze_file="results/stage2/freeze.json", latent_source=src,
                 freeze_sha256=hashlib.sha256(txt.encode()).hexdigest(), best_baseline=best)
    print("FROZEN:", best)


def _test_errors(model, label):
    """Signed ΔE/atom on test; offset_corrected uses per-element μ fitted on CALIBRATION 0 GPa only."""
    from .stage1_gate import add_offset_corrected
    cols = ["uid", "chemsys", "p", "dE_pa", "status"]
    d = load(model, "test")[cols]
    if label == "offset_corrected":
        _, mu = add_offset_corrected(pd.read_parquet(SP / f"{model}__calibration.parquet", columns=cols))
        d = d.assign(dE_pa=d.dE_pa - _offset(d, mu))
    return d


def r1():
    if not registry.events("baseline_freeze"):
        raise SystemExit("R1 runs on test; freeze first.")
    out = {}
    for kind, pairs in (("disjoint", DISJOINT_PAIRS), ("shared", SHARED_PAIRS)):
        for label in ("primary", "offset_corrected"):
            for a, b in pairs:
                da, db = _test_errors(a, label), _test_errors(b, label)
                d = da[["uid", "chemsys", "p", "dE_pa"]].merge(db[["uid", "dE_pa"]], on="uid", suffixes=("_a", "_b")).dropna()
                S = {p: shared_fraction(np.vstack([g.dE_pa_a, g.dE_pa_b])) for p, g in d.groupby("p")}

                def trend(x):
                    s = [shared_fraction(np.vstack([g.dE_pa_a, g.dE_pa_b])) for _, g in x.groupby("p")]
                    return float(spearmanr(sorted(x.p.unique()), s).statistic)
                ci = _boot_ci(d, trend)
                out[f"{kind}|{a}|{b}|{label}"] = dict(S_by_pressure=S, trend=trend(d), trend_CI95=ci,
                                                      independence_floor=0.5, r1_supported=bool(ci[0] > 0),
                                                      n_dropped_failed_or_nan=int(len(da) - len(d)))
                print(kind, label, a, b, {k: round(v, 3) for k, v in S.items()}, "trend CI", np.round(ci, 3))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "r1_test.json").write_text(json.dumps(out, indent=2, default=float))
    registry.log("run", stage=2, task="R1_shared_fraction", split_id="test", output="results/stage2/r1_test.json", status="ok")


def _c_score(d, fz):
    """Frozen T1 detector. u = +inf -> C = 1 (frozen rule). NaN inputs -> NaN (counted)."""
    u = d[fz["ulat_col"]].to_numpy(float); dl = d[fz["delta_col"]].to_numpy(float); z = fz["z"]
    with np.errstate(divide="ignore", invalid="ignore"):
        a = (np.log(u) - z["lu_mean"]) / z["lu_sd"]
    b = (dl - z["d_mean"]) / z["d_sd"]
    with np.errstate(invalid="ignore", over="ignore"):   # inf*0 for u = +inf rows; those are set to 1 below
        eta = fz["beta0"] + fz["beta"][0] * a + fz["beta"][1] * b + fz["beta"][2] * a * b
        c = 1 / (1 + np.exp(-eta))
    c[np.isinf(u) & (u > 0)] = 1.0
    c[np.isnan(u) | np.isnan(dl) | (u <= 0)] = np.nan
    return c


def _fit_logit(X, y):
    from sklearn.linear_model import LogisticRegression
    return LogisticRegression(C=1e6, max_iter=1000).fit(X, y)


def r2(n_perm=1000):
    """R2 on test (pre-registered): ΔAUROC = AUROC(C) − AUROC(frozen best baseline), paired grouped bootstrap by chemsys.
    Secondary: per-pressure AUROC, ablations (δ only, u only, C without interaction refit on calibration), and NC1
    (δ permuted within pressure × chemsys, n_perm times). Holm across models, one-sided α = 0.05 via bootstrap p."""
    if not registry.events("baseline_freeze"):
        raise SystemExit("R2 runs on test; freeze first.")
    fz = json.loads((OUT / "freeze.json").read_text())
    out = {}
    for model, best in fz["best_baseline"].items():
        cfz = fz["C_T1"].get(model, {})
        if "beta" not in cfz:
            out[model] = {"error": "no frozen C"}; continue
        d = load(model, "test")
        n_all = len(d); d = d[d.fabs.notna()].reset_index(drop=True)
        d["C"] = _c_score(d, cfz)
        y = d.fabs.to_numpy()
        res = dict(n_test=n_all, n_unlabelled=n_all - len(d), n_C_nan=int(np.isnan(d.C).sum()), baseline=best,
                   auroc_C=auroc(y, d.C.to_numpy()), auroc_base=auroc(y, d[best].to_numpy(float)))
        res["delta_auroc"] = res["auroc_C"] - res["auroc_base"]
        groups = d.chemsys.to_numpy(); uniq = np.unique(groups); idx = {g: np.flatnonzero(groups == g) for g in uniq}
        rng = np.random.default_rng(0); diffs = []
        Cv, Bv = d.C.to_numpy(), d[best].to_numpy(float)
        for _ in range(N_BOOT):
            pk = np.concatenate([idx[g] for g in rng.choice(uniq, len(uniq))])
            diffs.append(auroc(y[pk], Cv[pk]) - auroc(y[pk], Bv[pk]))
        diffs = np.array(diffs)
        res["delta_auroc_CI95"] = [float(np.nanpercentile(diffs, 2.5)), float(np.nanpercentile(diffs, 97.5))]
        res["p_one_sided"] = float((np.sum(diffs <= 0) + 1) / (np.sum(np.isfinite(diffs)) + 1))
        res["falsified"] = bool(res["delta_auroc_CI95"][0] <= 0)
        # secondary: per pressure
        res["per_pressure"] = {float(p): dict(n=int(len(g)), pos=int(g.fabs.sum()), auroc_C=auroc(g.fabs.to_numpy(), g.C.to_numpy()),
                                              auroc_base=auroc(g.fabs.to_numpy(), g[best].to_numpy(float)))
                               for p, g in d.groupby("p")}
        # ablations
        res["ablation_delta_only"] = auroc(y, d[cfz["delta_col"]].to_numpy(float))
        res["ablation_u_only"] = auroc(y, d[cfz["ulat_col"]].to_numpy(float))
        cal = load(model, "calibration"); z = cfz["z"]
        m = np.isfinite(cal[cfz["ulat_col"]]) & np.isfinite(cal[cfz["delta_col"]]) & (cal[cfz["ulat_col"]] > 0) & cal.fabs.notna()
        Xc = np.column_stack([(np.log(cal.loc[m, cfz["ulat_col"]]) - z["lu_mean"]) / z["lu_sd"], (cal.loc[m, cfz["delta_col"]] - z["d_mean"]) / z["d_sd"]])
        lr = _fit_logit(Xc, cal.loc[m, "fabs"].to_numpy().astype(int))
        u = d[cfz["ulat_col"]].to_numpy(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            Xt = np.column_stack([(np.log(u) - z["lu_mean"]) / z["lu_sd"], (d[cfz["delta_col"]] - z["d_mean"]) / z["d_sd"]])
        ok = np.isfinite(Xt).all(1); c_noint = np.full(len(d), np.nan); c_noint[ok] = lr.predict_proba(Xt[ok])[:, 1]
        c_noint[np.isinf(u) & (u > 0)] = 1.0
        res["ablation_C_no_interaction"] = auroc(y, c_noint)
        # NC1: permute δ within pressure × chemsys
        key = d.p.astype(str) + "|" + d.chemsys
        blocks = [np.flatnonzero(key.to_numpy() == k) for k in key.unique()]
        rngp = np.random.default_rng(1); perm_d = []
        for _ in range(n_perm):
            dp = d.copy(); col = dp[cfz["delta_col"]].to_numpy(float).copy()
            for bl in blocks:
                col[bl] = col[rngp.permutation(bl)]
            dp[cfz["delta_col"]] = col
            perm_d.append(auroc(y, _c_score(dp, cfz)) - res["auroc_base"])
        perm_d = np.array(perm_d)
        res["NC1"] = dict(n_perm=n_perm, delta_auroc_perm_mean=float(np.nanmean(perm_d)),
                          delta_auroc_perm_95=float(np.nanpercentile(perm_d, 95)),
                          p_observed_vs_perm=float((np.sum(perm_d >= res["delta_auroc"]) + 1) / (n_perm + 1)))
        out[model] = res
        print(model, {k: v for k, v in res.items() if k not in ("per_pressure",)})
    # Holm across models (one family, one-sided)
    ps = sorted((v["p_one_sided"], m) for m, v in out.items() if "p_one_sided" in v)
    k = len(ps); running = 0.0
    for i, (p, m) in enumerate(ps):
        running = max(running, min(1.0, (k - i) * p)); out[m]["p_holm"] = running; out[m]["significant_holm"] = bool(running < 0.05)
    out["_note"] = ("Generalization needs >= 4 of 5 models significant (S4); with < 5 models no generalization claim is made. "
                    "Falsified if >= 2 models have CI including 0.")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "r2_test.json").write_text(json.dumps(out, indent=2, default=float))
    registry.log("run", stage=3, task="R2_detector_vs_baseline", split_id="test", output="results/stage2/r2_test.json", status="ok")


def r2_grid(n_boot=N_BOOT):
    """S5 robustness on test: for each of the 108 δ grid cells, refit C (T1, same form) on calibration with that cell's δ,
    evaluate ΔAUROC vs the frozen baseline on test with the same paired grouped bootstrap. Robust if the primary result's
    sign and significance (CI excludes 0 on the same side) hold in >= 80% of cells."""
    if not registry.events("baseline_freeze"):
        raise SystemExit("S5 grid evaluation runs on test; freeze first.")
    from sklearn.linear_model import LogisticRegression
    fz = json.loads((OUT / "freeze.json").read_text())
    prim = json.loads((OUT / "r2_test.json").read_text())
    cells = ["q_percentile", "radius_A", "min_pair_samples", "fallback_factor"]
    out = {}
    for model, best in fz["best_baseline"].items():
        cfz = fz["C_T1"].get(model, {})
        if "beta" not in cfz or model not in prim:
            continue
        ref = cfz["delta_col"].replace("delta_max_", "")
        gc = pd.read_parquet(ROOT / "results" / "delta" / f"delta_grid__{ref}__calibration.parquet")
        gt = pd.read_parquet(ROOT / "results" / "delta" / f"delta_grid__{ref}__test.parquet")
        cal = load(model, "calibration"); tst = load(model, "test"); tst = tst[tst.fabs.notna()].reset_index(drop=True)
        y = tst.fabs.to_numpy(); B = tst[best].to_numpy(float)
        groups = tst.chemsys.to_numpy(); uniq = np.unique(groups); idx = {g: np.flatnonzero(groups == g) for g in uniq}
        picks = [np.concatenate([idx[g] for g in rng.choice(uniq, len(uniq))]) for rng in [np.random.default_rng(0)] for _ in range(n_boot)]
        sign = np.sign(prim[model]["delta_auroc"]); prim_sig = bool(prim[model]["delta_auroc_CI95"][0] > 0 or prim[model]["delta_auroc_CI95"][1] < 0)
        rows = []
        for key, cg in gc.groupby(cells):
            c_cal = cal.merge(cg[["uid", "delta_max"]].rename(columns={"delta_max": "dg"}), on="uid", how="left")
            tg = gt[(gt[cells] == pd.Series(dict(zip(cells, key)))).all(axis=1)]
            c_tst = tst.merge(tg[["uid", "delta_max"]].rename(columns={"delta_max": "dg"}), on="uid", how="left")
            u = c_cal[cfz["ulat_col"]].to_numpy(float)
            m = np.isfinite(u) & (u > 0) & np.isfinite(c_cal.dg) & c_cal.fabs.notna()
            lu = np.log(u[m]); dm = c_cal.dg.to_numpy(float)[m]
            z = dict(lu_mean=lu.mean(), lu_sd=lu.std(), d_mean=dm.mean(), d_sd=dm.std() or 1.0)
            a = (lu - z["lu_mean"]) / z["lu_sd"]; b = (dm - z["d_mean"]) / z["d_sd"]
            lr = LogisticRegression(C=1e6, max_iter=1000).fit(np.column_stack([a, b, a * b]), c_cal.fabs.to_numpy()[m].astype(int))
            f = dict(ulat_col=cfz["ulat_col"], delta_col="dg", z=z, beta0=float(lr.intercept_[0]), beta=lr.coef_[0].tolist())
            C = _c_score(c_tst, f)
            diffs = np.array([auroc(y[pk], C[pk]) - auroc(y[pk], B[pk]) for pk in picks])
            lo, hi = np.nanpercentile(diffs, [2.5, 97.5]); dA = auroc(y, C) - auroc(y, B)
            same = bool(np.sign(dA) == sign and ((lo > 0 or hi < 0) == prim_sig))
            rows.append(dict(zip(cells, key), delta_auroc=float(dA), ci_lo=float(lo), ci_hi=float(hi), same_as_primary=same))
        df = pd.DataFrame(rows)
        df.to_csv(OUT / f"s5_grid__{model}.csv", index=False)
        out[model] = dict(n_cells=len(df), frac_same=float(df.same_as_primary.mean()), robust=bool(df.same_as_primary.mean() >= 0.8),
                          primary_sign=float(sign), primary_significant=prim_sig)
        print(model, out[model])
    (OUT / "s5_grid_test.json").write_text(json.dumps(out, indent=2, default=float))
    registry.log("run", stage=3, task="S5_grid_R2", split_id="test", output="results/stage2/s5_grid_test.json", status="ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("step", choices=["select", "freeze", "r1", "r2", "r2_grid"])
    a = ap.parse_args()
    {"select": select, "freeze": freeze, "r1": r1, "r2": r2, "r2_grid": r2_grid}[a.step]()
