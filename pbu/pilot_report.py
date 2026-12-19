"""Stage 1 pilot summary on the CALIBRATION split (never test).

Purpose (limitations_log): pipeline baseline check only — does the published
"error rises with pressure" trend reproduce? This is NOT evidence for H1.

Usage: python -m pbu.pilot_report --model mace_mp_0_medium
Writes results/pilot/<model>__calibration_by_pressure.csv and a registry line.
"""
import argparse
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import ROOT, registry

TAU_E = 0.025   # primary F-abs threshold, eV/atom (frozen)


def summarize(df):
    df = df.copy()
    if "status" not in df:
        df["status"] = "ok"
    df["status"] = df["status"].fillna("ok")
    rows = []
    for p, g in df.groupby("p"):
        ok = g[g.status == "ok"]
        dP = ok.P_pred - ok.P_dft
        rows.append(dict(
            p_GPa=p, n=len(g), n_failed=int((g.status == "failed").sum()),
            E_MAE_meV=1000 * ok.dE_pa.abs().mean(),
            E_median_signed_meV=1000 * ok.dE_pa.median(),
            E_mean_signed_meV=1000 * ok.dE_pa.mean(),
            frac_Fabs_E25=float((ok.dE_pa.abs() > TAU_E).mean()),
            n_Fabs_E25_pos=int((ok.dE_pa.abs() > TAU_E).sum()),
            n_Fabs_E25_neg=int((ok.dE_pa.abs() <= TAU_E).sum()),
            F_RMSE_median=ok.F_rmse.median(),
            P_MAE_GPa=dP.abs().mean(), P_median_signed_GPa=dP.median(),
            Sdev_err_median_GPa=ok.dSdev_F.median(),
        ))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    a = ap.parse_args()
    src = ROOT / "results" / "singlepoints" / f"{a.model}__calibration.parquet"
    df = pd.read_parquet(src)
    t = summarize(df)
    out = ROOT / "results" / "pilot" / f"{a.model}__calibration_by_pressure.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(out, index=False)
    rho, pval = spearmanr(t.p_GPa, t.E_MAE_meV)
    print(t.round(4).to_string(index=False))
    print(f"\nBaseline check (NOT H1 evidence): Spearman(pressure, E_MAE) over bins = {rho:.3f}")
    registry.log("run", stage=1, task="pilot_baseline_check", model=a.model, split_id="calibration",
                 n_structures=len(df), n_failed=int(t.n_failed.sum()),
                 baseline_trend_spearman=float(rho), output=str(out.relative_to(ROOT)),
                 interpretation="pipeline baseline check only; not evidence for H1", status="ok")


if __name__ == "__main__":
    main()
