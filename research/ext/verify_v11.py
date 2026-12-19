"""Recomputes the main point estimates of E025, E027 and E028 from the per-structure result files in this repository. No model runs, no downloads.
Run from the repository root: PYTHONPATH=. python research/ext/verify_v11.py"""
import json, sys, pathlib, numpy as np, pandas as pd
from scipy.stats import rankdata
R = pathlib.Path(__file__).resolve().parent / "results"; rk = lambda x: rankdata(np.nan_to_num(np.asarray(x, float), posinf=1e300)); J = lambda n: json.load(open(R / n))
B = lambda d, s: np.mean([np.corrcoef(rk(g[s]), rk(g.e))[0, 1] for _, g in d.groupby("bin")])
def rec(d, s, t, b): o = d.sort_values(s, ascending=False, kind="stable").head(int(round(b * len(d)))); return (o.e > t).sum() / (d.e > t).sum()
T = lambda n: (lambda d: d[d.set == "test"])(pd.read_parquet(R / n)); a, b, c = T("E027_E025_rows.parquet"), T("E027_E024_rows.parquet"), T("E028_rows.parquet"); q, k = J("E027.json"), J("E028.json"); g, h = q["decisions"], k["decisions"]; m = q["E024"]["threshold"]; s = c[c["cross0.5"] <= k["accept"]["cross0.5"]["threshold"]]
C = [("G1", rec(a, "learned", 1, .1) - rec(a, "ens", 1, .1), J("E025.json")["decisions"]["G1"]), ("H2", B(a, "het") - B(a, "ens"), g["H2"]), ("H3", B(b, "het") - B(b, "ens"), g["H3"]), ("H4", rec(a, "het", 1, .1) - rec(a, "ens", 1, .1), g["H4"]), ("H5", rec(b, "het", m, .1) - rec(b, "ens", m, .1), g["H5"]), ("H6", rec(a, "cross1", 1, .1) - rec(a, "learned", 1, .1), g["H6"]), ("H7", rec(b, "cross1", m, .1) - rec(b, "learned", m, .1), g["H7"]), ("K1", (s.e > .5).mean(), h["K1"]), ("K2", len(s) / len(c), h["K2"]), ("K3", rec(c, "cross1", 1, .1) - rec(c, "ens", 1, .1), h["K3"]), ("K4", B(c, "het") - B(c, "ens"), h["K4"])]
bad = 0
for n, v, d in C: ok = abs(v - d["estimate"]) < .005; bad += not ok; print(f"{n}: recomputed {v:.4f}, reported {d['estimate']:.4f}, {d['verdict']}", "OK" if ok else "DIFFERENT")
sys.exit(bad > 0)
