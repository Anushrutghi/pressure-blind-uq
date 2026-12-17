"""Cross-hardware reproducibility of MACE uncertainty scores: Kaggle GPU vs laptop CPU (calibration split).

Pre-registered rule (limitations_log 2026-12-16): Kaggle is primary; a disagreement in gate verdict is reported
as a reproducibility failure and never used to choose between runs.
Run: PYTHONPATH=. .venv/bin/python -m pbu.repro_check
"""
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from . import ROOT, registry

F = "mace_mp_0_medium__calibration__uncertainty.parquet"


def main():
    k = pd.read_parquet(ROOT / "results" / "latent_kaggle" / F)
    l = pd.read_parquet(ROOT / "results" / "latent" / F)
    d = k.merge(l, on="uid", suffixes=("_kaggle", "_laptop"))
    out = {"n_kaggle": len(k), "n_laptop": len(l), "n_matched": len(d)}
    for c in ("u_lat_max", "u_lat_mean", "v_seed"):
        if f"{c}_kaggle" not in d:
            continue
        a, b = d[f"{c}_kaggle"].to_numpy(float), d[f"{c}_laptop"].to_numpy(float)
        fin = np.isfinite(a) & np.isfinite(b)
        out[c] = {"n_finite_both": int(fin.sum()),
                  "inf_pattern_identical": bool((np.isfinite(a) == np.isfinite(b)).all()),
                  "max_abs_diff": float(np.abs(a[fin] - b[fin]).max()),
                  "median_rel_diff": float(np.median(np.abs(a[fin] - b[fin]) / np.maximum(np.abs(b[fin]), 1e-12))),
                  "spearman": float(spearmanr(a[fin], b[fin]).statistic)}
    gates = {}
    for tag in ("", "__latent_kaggle"):
        p = ROOT / "results" / "pilot" / f"stage1_gate{tag}.json"
        if p.exists():
            g = json.loads(p.read_text())
            gates[tag or "laptop"] = {"stage1_pass": g["stage1_pass"],
                                      **{k2: v["PASS"] for k2, v in g["results"].items() if k2.startswith("mace")}}
    out["gates"] = gates
    if len(gates) == 2:
        a, b = gates["laptop"], gates["__latent_kaggle"]
        out["verdicts_identical"] = all(a[x] == b[x] for x in a if x in b)
    (ROOT / "results" / "pilot" / "repro_mace_kaggle_vs_laptop.json").write_text(json.dumps(out, indent=2))
    registry.log("run", stage=1, task="repro_check_mace_latent", result=out, status="ok")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
