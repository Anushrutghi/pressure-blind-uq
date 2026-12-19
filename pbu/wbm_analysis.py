"""E005 analysis (exploratory): are the MACE-MP-0 conclusions robust to the DFT reference?
Labels: WBM-MatPES enthalpy error per atom at the MatPES geometry (H_pred − H_dft equals E_pred − E_dft at fixed geometry and P).
Compares with Alexandria labels for the same (material, pressure) on the test split. Nothing is fitted on WBM labels:
chem_prior, s(u), C and conformal quantiles all come from Alexandria calibration/validation splits.
  (a) label agreement: within-pressure Spearman of signed errors, median errors;
  (b) B(P) and within-pressure AUROC (F-abs, 25 meV/atom) for u_lat, V_seed, δ, C and chem_prior on MatPES labels;
  (c) pressure-differenced label |e(P) − e(25 GPa)| per material (removes material offsets incl. DFT-settings offsets);
  (d) coverage on MatPES labels of the Alexandria-calibrated per-pressure and pooled conformal intervals (revision-2 procedure).
"""
import glob, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from .stage2 import load
from .revision import _fz, _scores, _RankIso, _ci, _boot_idx, MACE
from .revision2 import conformal_q
from .research_v7 import _save, chem_prior, auroc

def main(path=None):
    w = pd.read_parquet(path) if path else pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("research/results/wbm/part_*.parquet"))])
    n_all = len(w); n_fail = int((w.status != "ok").sum())
    w = w[w.status == "ok"].copy()
    out_all = {}
    for subset in ("all", "no_lanthanides"):
        out_all[subset] = analyse(w.copy(), subset, n_all, n_fail)
    _save("E005_wbm_matpes", out_all, "exploratory",
          "MACE-MP-0 on WBM-MatPES test-chemsys structures; labels H_pred − H_dft per atom (MatPES PBE, re-relaxed geometry). "
          "All scores, priors, scales and quantiles from Alexandria cal/val; nothing fitted on WBM. Grouped bootstrap (chemsys, 200). "
          "Subset no_lanthanides drops structures containing La–Lu (added after seeing large element offsets in partial data).")


def analyse(w, subset, n_all, n_fail):
    print("=====", subset)
    import pickle
    if subset == "no_lanthanides":
        recs = {r.uid: set(r.numbers) for r in pickle.load(open("data/processed/alex_pressure_records.pkl", "rb"))}
        keep = [not (recs[f"{m}@P{int(p):03d}"] & set(range(57, 72))) for m, p in zip(w.mat_id, w.p)]
        w = w[np.array(keep)].copy()
    w["uid"] = [f"{m}@P{int(p):03d}" for m, p in zip(w.mat_id, w.p)]
    w["dE_pa"] = (w.H_pred - w.H_dft) / w.natoms
    w["fabs"] = (w.dE_pa.abs() > 0.025).astype(float)
    fz = _fz()
    cal = load(MACE, "calibration"); cal = cal[cal.dE_pa.notna()].reset_index(drop=True)
    val = load(MACE, "validation"); val = val[val.fabs.notna()].reset_index(drop=True)
    te = load(MACE, "test")[["uid", "dE_pa"]].rename(columns={"dE_pa": "dE_alex"})
    w = w.merge(te, on="uid", how="left").reset_index(drop=True)
    sc = _scores(MACE, w, fz); sc["u_lat_max"] = w.u_lat_max.to_numpy(float); sc["v_seed"] = w.v_seed.to_numpy(float)
    sc["chem_prior"] = chem_prior(cal, w)
    P = np.sort(w.p.unique()); g = w.chemsys.to_numpy(); e = w.dE_pa.abs().to_numpy(); y = w.fabs.to_numpy(); pv = w.p.to_numpy()
    out = dict(subset=subset, n_rows_total=n_all, n_failed=n_fail, n_used=len(w), n_matched_alexandria=int(w.dE_alex.notna().sum()))
    print({float(p): round(1000 * w.dE_pa[w.p == p].abs().mean()) for p in np.sort(w.p.unique())}, "MAE meV MatPES")
    # (a) agreement
    agr = {}
    for p in P:
        m = (pv == p) & w.dE_alex.notna().to_numpy()
        agr[float(p)] = dict(n=int(m.sum()), spearman_signed=float(spearmanr(w.dE_pa[m], w.dE_alex[m])[0]),
                             median_matpes_meV=1000 * float(w.dE_pa[m].median()), median_alex_meV=1000 * float(w.dE_alex[m].median()),
                             mae_matpes_meV=1000 * float(w.dE_pa[m].abs().mean()), mae_alex_meV=1000 * float(w.dE_alex[m].abs().mean()),
                             fail_rate=float(y[pv == p].mean()))
    out["agreement"] = agr
    # (b) ranking on MatPES labels
    def B(ix, s):
        return float(np.nanmean([spearmanr(s[ix][pv[ix] == p], e[ix][pv[ix] == p], nan_policy="omit")[0] for p in P]))
    def A(ix, s):
        return float(np.nanmean([auroc(y[ix][pv[ix] == p], s[ix][pv[ix] == p]) for p in P]))
    boots = list(_boot_idx(g, n=200, seed=11)); allix = np.arange(len(w)); rk = {}
    for k in ("u_lat_max", "v_seed", "delta", "C", "chem_prior"):
        s = np.nan_to_num(sc[k], nan=np.nanmedian(sc[k]), posinf=1e300)
        rk[k] = dict(B_by_pressure={float(p): float(spearmanr(s[pv == p], e[pv == p])[0]) for p in P},
                     B_mean=B(allix, s), B_mean_CI95=_ci([B(ix, s) for ix in boots]),
                     auroc_by_pressure={float(p): auroc(y[pv == p], s[pv == p]) for p in P}, auroc_mean=A(allix, s))
        print(k, "B", [round(v, 2) for v in rk[k]["B_by_pressure"].values()], "mean %.3f" % rk[k]["B_mean"], rk[k]["B_mean_CI95"])
    sp = np.nan_to_num(sc["chem_prior"]); su = np.nan_to_num(sc["u_lat_max"], posinf=1e300)
    def inc(ix):
        from scipy.stats import rankdata
        a = b = 0.0
        vals = []
        for p in P:
            j = ix[pv[ix] == p]; vals.append((auroc(y[j], rankdata(sp[j]) + rankdata(su[j])), auroc(y[j], sp[j])))
        v = np.array(vals); return float(np.nanmean(v[:, 0]) - np.nanmean(v[:, 1]))
    rk["incremental_rankavg_u_over_prior"] = dict(value=inc(allix), CI95=_ci([inc(ix) for ix in boots]))
    print("incremental", rk["incremental_rankavg_u_over_prior"])
    out["ranking_matpes"] = rk
    # (c) pressure-differenced label
    base = w[w.p == P.min()].set_index("mat_id").dE_pa
    w["d_diff"] = (w.dE_pa - w.mat_id.map(base)).abs()
    dd = {}
    for k in ("u_lat_max", "v_seed", "delta", "C", "chem_prior"):
        s = np.nan_to_num(sc[k], nan=np.nanmedian(sc[k]), posinf=1e300)
        dd[k] = {float(p): float(spearmanr(s[(pv == p) & w.d_diff.notna().to_numpy()], w.d_diff[(pv == p) & w.d_diff.notna().to_numpy()])[0]) for p in P if p > P.min()}
        print("diff", k, [round(v, 2) for v in dd[k].values()])
    out["ranking_pressure_differenced"] = dd
    # (d) coverage of Alexandria-calibrated intervals on MatPES labels
    cov = {}
    for name in ("baseline", "C"):
        sc_cal = _scores(MACE, cal, fz)[name]; sc_val = _scores(MACE, val, fz)[name]; ok = np.isfinite(sc_cal)
        f = _RankIso().fit(sc_cal[ok], cal.dE_pa.abs().to_numpy()[ok]); med = np.nanmedian(sc_cal)
        nv = val.dE_pa.abs().to_numpy() / f(np.nan_to_num(sc_val, nan=med)); nw = e / f(np.nan_to_num(sc[name], nan=med))
        qp = conformal_q(nv); rows = {}
        for p in P:
            qm = conformal_q(nv[val.p.to_numpy() == p]); m = pv == p
            rows[float(p)] = dict(pooled=float((nw[m] <= qp).mean()), mondrian=float((nw[m] <= qm).mean()))
        cov[name] = rows; print("coverage", name, {int(p): (round(r["pooled"], 2), round(r["mondrian"], 2)) for p, r in rows.items()})
    out["coverage_alexandria_calibrated"] = cov
    return out

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
