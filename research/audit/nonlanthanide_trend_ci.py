"""Saves the Section 4.2 / Table 6 intervals for non-lanthanide B(150) - B(25) on Alexandria (v9 audit V9).
Grouped bootstrap over chemsys, 500 resamples, seed 5 (as computed for v9). Output: research/results/nonlanthanide_trend_ci.json"""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr
from pbu import ROOT
from pbu.stage2 import load
LAN = {"La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu"}
B = lambda d, p: spearmanr(np.nan_to_num(d[d.p == p].u_lat_max, posinf=1e300), d[d.p == p].e)[0]
out = {}
for split in ("calibration", "test"):
    t = load("mace_mp_0_medium", split); t = t[t.dE_pa.notna()].copy(); t["e"] = t.dE_pa.abs()
    t = t[~t.chemsys.map(lambda s: bool(LAN & set(s.split("-"))))]
    f = lambda d: B(d, 150.) - B(d, 25.); rng = np.random.default_rng(5); cs = t.chemsys.unique(); g = {k: x for k, x in t.groupby("chemsys")}
    v = [f(pd.concat([g[k] for k in rng.choice(cs, len(cs))])) for _ in range(500)]
    out[split] = dict(point=f(t), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))])
json.dump(out, open(ROOT / "research/results/nonlanthanide_trend_ci.json", "w"), indent=1, default=float); print(out)
