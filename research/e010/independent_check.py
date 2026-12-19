"""Independent re-computation of E010 primary point estimates (safeguard 6). Written and committed BEFORE any E010
outcome existed. Shares no analysis helpers with pbu/e010_confirm.py: own lanthanide test (element symbols), own
lookup, own Spearman loop. Inputs: research/results/e010/e010_mace.parquet and the Alexandria test predictions
(via pbu.stage2.load, data loader only). Output: research/results/E010_independent_check.json
Run: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python research/e010/independent_check.py
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata

ROOT = Path(__file__).resolve().parents[2]
LANTHANIDES = {"La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
PRESSURES = [25.0, 50.0, 75.0, 100.0, 125.0, 150.0]


def rho(x, y):
    # rank-based, +inf treated as the largest value (rankdata handles inf natively)
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def main():
    d = pd.read_parquet(ROOT / "research/results/e010/e010_mace.parquet")
    d = d[d.status == "ok"].copy()
    d["err"] = np.abs(d.H_pred.values - d.H_dft.values) / d.natoms.values
    d["is_lan"] = d.chemsys.apply(lambda c: len(LANTHANIDES.intersection(c.split("-"))) > 0)
    from pbu.stage2 import load
    a = load("mace_mp_0_medium", "test"); a = a[a.dE_pa.notna()]
    tab = {}
    for c, p, e in zip(a.chemsys, a.p, np.abs(a.dE_pa.values)):
        for el in c.split("-"):
            tab.setdefault((p, el), []).append(e)
    tab = {k: float(np.mean(v)) for k, v in tab.items()}
    pmean = {p: float(np.mean(np.abs(a.dE_pa.values[a.p.values == p]))) for p in PRESSURES}
    d["lk"] = [np.mean([tab.get((p, el), pmean[p]) for el in c.split("-")]) for c, p in zip(d.chemsys, d.p)]
    d = d[~d.u_lat_max.isna()]
    out = {}
    for name, sub in (("N", d[~d.is_lan]), ("L", d[d.is_lan])):
        Bu = [rho(sub.u_lat_max[sub.p == p].values, sub.err[sub.p == p].values) for p in PRESSURES]
        Bl = [rho(sub.lk[sub.p == p].values, sub.err[sub.p == p].values) for p in PRESSURES]
        out[name] = dict(n=int(len(sub)), B_u=Bu, B_lookup=Bl, delta=Bu[-1] - Bu[0],
                         trend=float(spearmanr(PRESSURES, Bu)[0]), gap=float(np.mean(np.array(Bl) - np.array(Bu))))
    out["H3"] = out["L"]["delta"] - out["N"]["delta"]
    json.dump(out, open(ROOT / "research/results/E010_independent_check.json", "w"), indent=1)
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk in ("n", "delta", "trend", "gap")}) for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    main()
