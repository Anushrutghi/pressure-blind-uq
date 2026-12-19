"""Single-point evaluation of a model on one split (Stage 1 pilot).

Usage: python -m pbu.run_singlepoints --model mace_mp_0_medium --split calibration
Writes results/singlepoints/<model>__<split>.parquet (checkpointed every chunk) and a registry line.
Test split is refused by pbu.splits.select unless a baseline_freeze event exists.
"""
import argparse, time, platform
import numpy as np
import pandas as pd

from . import ROOT, registry
from .data import load_records
from .splits import select
from .units import pressure_gpa_from_ase, voigt_to_matrix, deviatoric

OUTDIR = ROOT / "results" / "singlepoints"


def get_calc(model):
    if model == "mace_mp_0_medium":
        from mace.calculators import mace_mp
        import mace
        return mace_mp(model="medium", device="cpu", default_dtype="float64"), {"package": "mace-torch", "version": mace.__version__, "checkpoint": "medium"}
    raise ValueError(f"unknown model {model}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--split", required=True, choices=["calibration", "validation", "test"])
    ap.add_argument("--chunk", type=int, default=1000)
    args = ap.parse_args()

    recs = select(load_records(), args.split)
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out = OUTDIR / f"{args.model}__{args.split}.parquet"
    done = set(pd.read_parquet(out)["uid"]) if out.exists() else set()
    todo = [r for r in recs if r.uid not in done]
    calc, meta = get_calc(args.model)
    t_start = time.time()
    rows = []
    for k, r in enumerate(todo, 1):
        n = r.natoms
        base = dict(uid=r.uid, mat_id=r.mat_id, chemsys=r.chemsys, p=r.p_target_gpa, natoms=n,
                    E_dft=r.E_dft, P_dft=pressure_gpa_from_ase(r.S_dft), vol_pa=r.volume / n)
        t = time.perf_counter()
        try:
            a = r.to_atoms(); a.calc = calc
            E = a.get_potential_energy(); F = a.get_forces(); S = voigt_to_matrix(a.get_stress())
            if not (np.isfinite(E) and np.all(np.isfinite(F)) and np.all(np.isfinite(S))):
                raise FloatingPointError("non-finite model output")
            dF = F - r.F_dft
            rows.append(dict(
                base, status="ok", error=None, E_pred=E, dE_pa=(E - r.E_dft) / n,
                F_rmse=float(np.sqrt((dF ** 2).mean())), F_maxerr=float(np.linalg.norm(dF, axis=1).max()),
                P_pred=pressure_gpa_from_ase(S),
                dSdev_F=float(np.linalg.norm(deviatoric(S) - deviatoric(r.S_dft)) * 160.21766208),
                dS_F=float(np.linalg.norm(S - r.S_dft) * 160.21766208), t_s=time.perf_counter() - t,
            ))
        except Exception as ex:  # never drop a structure silently (limitations_log, failure handling)
            rows.append(dict(base, status="failed", error=f"{type(ex).__name__}: {ex}"[:300],
                             E_pred=np.nan, dE_pa=np.nan, F_rmse=np.nan, F_maxerr=np.nan, P_pred=np.nan,
                             dSdev_F=np.nan, dS_F=np.nan, t_s=time.perf_counter() - t))
        if k % args.chunk == 0 or k == len(todo):
            df = pd.DataFrame(rows)
            if out.exists():
                df = pd.concat([pd.read_parquet(out), df], ignore_index=True)
            df.to_parquet(out, index=False)
            rows = []
            print(f"{k}/{len(todo)}  {time.time()-t_start:.0f}s", flush=True)
    df = pd.read_parquet(out)
    if "status" not in df:            # rows from runs before failure handling existed (all succeeded)
        df["status"] = "ok"
    df["status"] = df["status"].fillna("ok")
    n_failed = int((df["status"] == "failed").sum())
    fail_by_p = df[df["status"] == "failed"].groupby("p").size().to_dict()
    registry.log("run", stage=1, model=args.model, checkpoint=meta, dataset_source="alexandria_pbe_pressure",
                 split_id=args.split, n_structures=len(df), n_expected=len(recs), n_failed=n_failed,
                 failed_by_pressure=fail_by_p, runtime_s=time.time() - t_start,
                 output=str(out.relative_to(ROOT)),
                 status="ok" if len(df) == len(recs) and n_failed == 0 else ("partial" if len(df) < len(recs) else "ok_with_failures"))


if __name__ == "__main__":
    main()
