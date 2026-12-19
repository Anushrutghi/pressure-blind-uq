"""E004 (H2): can a conformal interval calibrated only at lower pressures cover |ΔE| at unseen higher pressures?

Normalised split conformal: nonconformity r = |ΔE| / s(x); interval [0, q·s(x)].
Scale models s(x), all fitted on the CALIBRATION split at P ≤ P_fit, by OLS on log|ΔE| (geometric-mean model):
  const      s = 1
  iso_u      isotonic |ΔE| on percentile of the frozen baseline score u (revision-2 method; cannot extrapolate in u-rank)
  lin_P      log s = a + b·P
  feat       log s = a + b1·log u + b2·δ + b3·P
  feat_noP   log s = a + b1·log u + b2·δ
  dev        log s = a + b·log(dev + 1e-3), dev = |E/atom(model) − E/atom(other scored model)|  (label-free, cross-architecture)
  dev_feat   log s = a + b1·log(dev+1e-3) + b2·log u + b3·δ
Conformal quantile q on the VALIDATION split at P ≤ P_fit. "nearest_bin": Mondrian quantile of iso_u from the highest
calibrated pressure bin, applied to unseen pressures.

Modes:
  dev    P_fit = 75: fit on cal ≤ 75, conformalise on val ≤ 75, evaluate on val at 100–150 (development only).
  final  P_fit = 100: fit on cal ≤ 100, conformalise on val ≤ 100, evaluate on TEST at 125–150 (and ≤ 100 for reference).
         Runs only if research/protocol/PROTOCOL_v7_E004.md exists (pre-registration).
Metrics: coverage, median half-width (meV/atom), mean interval score IS = q s + (1/α)·max(0, |ΔE| − q s).
"""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd

from .stage2 import load
from .revision import _fz, _scores, _RankIso, _ci, _boot_idx, MACE, ORB
from .revision2 import conformal_q
from .research_v7 import _save

ROOT = Path(__file__).resolve().parents[1]
ALPHA = 0.10
OTHER = {MACE: ORB, ORB: MACE}


def frame(model, split, fz):
    d = load(model, split); d = d[d.dE_pa.notna()].reset_index(drop=True)
    o = load(OTHER[model], split)[["uid", "E_pred", "natoms"]].rename(columns={"E_pred": "E_o", "natoms": "n_o"})
    d = d.merge(o, on="uid", how="left")
    s = _scores(model, d, fz)
    u = s["baseline"]; fin = u[np.isfinite(u)]
    d["u"] = np.where(np.isfinite(u), u, fin.max())
    d["dlt"] = np.nan_to_num(s["delta"], nan=0.0)
    d["dev"] = (d.E_pred / d.natoms - d.E_o / d.n_o).abs()
    d["e"] = d.dE_pa.abs()
    return d


def design(d, kind):
    lu = np.log(np.clip(d.u.to_numpy(), 1e-12, None)); ld = np.log(d.dev.to_numpy() + 1e-3)
    cols = {"lin_P": [d.p.to_numpy()], "feat": [lu, d.dlt.to_numpy(), d.p.to_numpy()], "feat_noP": [lu, d.dlt.to_numpy()],
            "dev": [ld], "dev_feat": [ld, lu, d.dlt.to_numpy()]}[kind]
    return np.column_stack([np.ones(len(d))] + cols)


def fit_scales(cal):
    y = np.log(cal.e.to_numpy() + 1e-4); models = {}
    for k in ("lin_P", "feat", "feat_noP", "dev", "dev_feat"):
        X = design(cal, k); models[k] = np.linalg.lstsq(X, y, rcond=None)[0]
    iso = _RankIso().fit(cal.u.to_numpy(), cal.e.to_numpy())
    return models, iso


def scale(models, iso, d, k):
    if k == "const":
        return np.ones(len(d))
    if k in ("iso_u", "nearest_bin"):
        return iso(d.u.to_numpy())
    return np.exp(design(d, k) @ models[k])


def run(mode):
    if mode == "final" and not (ROOT / "research/protocol/PROTOCOL_v7_E004.md").exists():
        raise SystemExit("final mode requires the committed pre-registration research/protocol/PROTOCOL_v7_E004.md")
    pfit = 75.0 if mode == "dev" else 100.0
    fz = _fz(); out = {}
    for model in (MACE, ORB):
        cal = frame(model, "calibration", fz); val = frame(model, "validation", fz)
        ev = val if mode == "dev" else frame(model, "test", fz)
        cal_f = cal[cal.p <= pfit]; val_f = val[val.p <= pfit]
        models, iso = fit_scales(cal_f)
        res = {}
        for k in ("const", "iso_u", "nearest_bin", "lin_P", "feat", "feat_noP", "dev", "dev_feat"):
            if k == "nearest_bin":
                vv = val_f[val_f.p == pfit]; q = conformal_q(vv.e.to_numpy() / scale(models, iso, vv, k))
            else:
                q = conformal_q(val_f.e.to_numpy() / scale(models, iso, val_f, k))
            s_ev = scale(models, iso, ev, k); e = ev.e.to_numpy(); pv = ev.p.to_numpy(); g = ev.chemsys.to_numpy()
            up = q * s_ev; cov = e <= up; IS = up + (1 / ALPHA) * np.clip(e - up, 0, None)
            rows = {}
            for p in np.sort(np.unique(pv)):
                m = pv == p
                rows[float(p)] = dict(coverage=float(cov[m].mean()), median_halfwidth_meV=1000 * float(np.median(up[m])),
                                      interval_score_meV=1000 * float(IS[m].mean()), unseen=bool(p > pfit))
            unseen = pv > pfit
            bs = [(cov[ix][unseen[ix]].mean(), IS[ix][unseen[ix]].mean()) for ix in _boot_idx(g, n=300, seed=5)]
            res[k] = dict(q=float(q), by_pressure=rows,
                          unseen=dict(coverage=float(cov[unseen].mean()), coverage_CI95=_ci([b[0] for b in bs]),
                                      interval_score_meV=1000 * float(IS[unseen].mean()),
                                      interval_score_CI95=[1000 * x for x in _ci([b[1] for b in bs])]))
            print(model, mode, k, "unseen cov %.3f IS %.0f" % (res[k]["unseen"]["coverage"], res[k]["unseen"]["interval_score_meV"]),
                  {int(p): round(r["coverage"], 2) for p, r in rows.items()})
        out[model] = dict(P_fit=pfit, coefficients={k: v.tolist() for k, v in models.items()}, results=res)
    _save(f"E004_extrap_{mode}", out, "exploratory" if mode == "dev" else "pre-registered exploratory (v7 addendum)",
          f"Normalised split conformal, scale fitted on calibration P ≤ {pfit:.0f}, quantile on validation P ≤ {pfit:.0f}; "
          f"evaluated on {'validation' if mode == 'dev' else 'test'}. Target 90%. Grouped bootstrap (chemsys, 300) on unseen pressures.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["dev", "final"])
    run(ap.parse_args().mode)
