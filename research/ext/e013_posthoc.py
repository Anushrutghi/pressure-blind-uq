"""E013 POST-HOC check (written after E013 results were seen): is the ensemble advantage mechanical?
Judge one model's error with the disagreement of the OTHER two MACE models only (the judged model enters neither the score nor the spread), plus CHGNet variants."""
import json, numpy as np, pandas as pd
from research.ext.common import *
d = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__test.parquet", columns=["uid", "mat_id", "chemsys", "p", "natoms", "E_dft", "E_pred", "vol_pa"]).merge(pd.read_parquet(ROOT / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid")
for m in ("mace_small", "mace_large", "chgnet"): d = d.merge(load_scores(m, "alex_test")[["uid", "E"]].rename(columns={"E": m}), on="uid")
d["S"] = 1 - d.vol_pa / d.mat_id.map(d[d.p == 0].set_index("mat_id").vol_pa); d = d[d.p > 0].reset_index(drop=True); d["L"] = d.chemsys.map(is_lan)
e = {k: (d[c] / d.natoms).to_numpy() for k, c in (("small", "mace_small"), ("medium", "E_pred"), ("large", "mace_large"), ("chgnet", "chgnet"))}; y = (d.E_dft / d.natoms).to_numpy(); out = {}
for judged in ("small", "medium", "large"):
    a, b = [k for k in ("small", "medium", "large") if k != judged]; err = np.abs(e[judged] - y)
    sc = dict(strain=d.S.to_numpy(), others_spread=np.abs(e[a] - e[b]), full_spread=np.std([e["small"], e["medium"], e["large"]], axis=0, ddof=1), dev_from_chgnet=np.abs(e[judged] - e["chgnet"]), latent_medium=d.u_lat_max.to_numpy())
    for lab, m in (("all", np.ones(len(d), bool)), ("N", ~d.L.to_numpy()), ("L", d.L.to_numpy())):
        p, g = d.p.to_numpy()[m], d.chemsys.to_numpy()[m]; E = err[m]; X = {k: v[m] for k, v in sc.items()}; I = list(boot_idx(g, 300, 5)); r = {k: meanB(v, E, p) for k, v in X.items()}
        D = {k: ci([meanB(X[k][i], E[i], p[i]) - meanB(X["strain"][i], E[i], p[i]) for i in I]) for k in ("others_spread", "full_spread")}; out[f"{judged}|{lab}"] = dict(B=r, minus_strain_ci95=D)
        print(judged, lab, {k: round(v, 3) for k, v in r.items()}, "others-strain", np.round(D["others_spread"], 3), "full-strain", np.round(D["full_spread"], 3), flush=True)
    big = err > 10; pr = np.zeros(len(d)); 
    for q in np.unique(d.p): m = (d.p == q).to_numpy(); pr[m] = rk(sc["others_spread"][m]) / m.sum()
    out[f"{judged}|gt10"] = dict(n=int(big.sum()), recall_top10pct_others_spread=float((pr[big] > .9).mean())); print(judged, out[f"{judged}|gt10"])
json.dump(dict(label="post hoc", **out), open(EXT / "results/E013_posthoc.json", "w"), indent=1)
