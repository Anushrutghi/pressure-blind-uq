"""Exploratory (post hoc, after v8 review): do the two DFT references agree once per-element offsets are removed?
Per-element x pressure mean of (MatPES error - Alexandria error) is estimated on E005 materials (test chemsys) and applied
to E010 materials (calibration chemsys, disjoint). Output: research/results/reference_offset_alignment.json"""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr
from pbu import ROOT
from pbu.stage2 import load
LAN = {"La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu"}

def prep(path, split):
    w = pd.read_parquet(ROOT / path); w = w[w.status == "ok"].copy(); w["eM"] = (w.H_pred - w.H_dft) / w.natoms
    a = load("mace_mp_0_medium", split); a = a[a.dE_pa.notna()][["mat_id", "p", "dE_pa"]]
    m = w.merge(a, on=["mat_id", "p"]); m["eA"] = m.dE_pa; m["d"] = m.eM - m.eA
    m["els"] = m.chemsys.str.split("-"); m["lan"] = m.els.map(lambda e: bool(LAN & set(e))); return m

fit = prep("research/results/wbm/wbm_test_mace.parquet", "test")
ev = prep("research/results/e010/e010_mace.parquet", "calibration")
x = fit.explode("els"); off = x.groupby(["els", "p"]).d.mean()          # per-element x pressure offset
glob = fit.groupby("p").d.mean()
ev["corr"] = [np.mean([off.get((e, p), glob[p]) for e in els]) for els, p in zip(ev.els, ev.p)]
ev["eM_al"] = ev.eM - ev["corr"]
out = {}
for nm, lv in (("non_lanthanide", False), ("lanthanide", True)):
    d = ev[ev.lan == lv]; r = {}
    for p in sorted(d.p.unique()):
        s = d[d.p == p]; u = np.nan_to_num(s.u_lat_max, posinf=1e300)
        r[str(p)] = dict(n=len(s), agree_raw=spearmanr(s.eM, s.eA)[0], agree_aligned=spearmanr(s.eM_al, s.eA)[0],
                         mae_ratio_raw=float(s.eM.abs().mean() / s.eA.abs().mean()), mae_ratio_aligned=float(s.eM_al.abs().mean() / s.eA.abs().mean()),
                         B_u_alex=spearmanr(u, s.eA.abs())[0], B_u_matpes=spearmanr(u, s.eM.abs())[0], B_u_matpes_aligned=spearmanr(u, s.eM_al.abs())[0])
    out[nm] = r
json.dump(dict(analysis_label="exploratory (post hoc)", result=out), open(ROOT / "research/results/reference_offset_alignment.json", "w"), indent=1)
for k, r in out.items():
    print(k)
    for p, v in r.items(): print(" ", p, {a: round(b, 2) for a, b in v.items()})
