"""Amendment 1 sensitivity: E024 without chemical systems seen by the guards. Run after e024: python -m research.ext.v11_sens"""
import json, sys, numpy as np, pandas as pd
sys.argv = ["x", "none"]
from sklearn.metrics import roc_auc_score
from research.ext.common import *
d = pd.read_parquet(EXT / "results/E024_rows.parquet"); J = json.load(open(EXT / "results/E024.json")); th = J["severe_threshold"]; key = lambda c: "-".join(sorted(c.split("-"))); seen = {key(c) for n in ("E014", "E019") for c in pd.read_csv(EXT / f"results/{n}_manifest.csv", keep_default_na=False).chemsys}
te = d[(d.set == "test") & ~d.chemsys.map(key).isin(seen)].reset_index(drop=True); inf = lambda v: np.nan_to_num(np.asarray(v, float), posinf=1e300)
def rec(x, s, b): v = inf(x[s]); o = np.lexsort((np.random.default_rng(9).random(len(v)), -v))[:round(b * len(v))]; y = (x.e > th).to_numpy(); return y[o].sum() / y.sum()
B = lambda x, s: float(np.mean([rho(g[s], g.e) for _, g in x.groupby("bin")])); auc = lambda x, s: roc_auc_score(x.e > th, rk(x[s])); F = dict(G2=lambda x: rec(x, "learned", .1) - rec(x, "ens", .1), G4=lambda x: auc(x, "learned") - auc(x, "u"), G7=lambda x: B(x[~x.flag], "ens") - B(x[~x.flag], "u"), G8=lambda x: B(x, "S") - B(x, "u")); idx = list(boot_idx(np.arange(len(te)), 1000, 5)); out = dict(n=len(te))
for k, f in F.items(): out[k] = dict(estimate=float(f(te)), ci95=ci([f(te.iloc[i]) for i in idx]), main=J["decisions"][k]["estimate"])
t = J["accept"]["learned_acc"]["threshold"]; a = te.learned_acc <= t if t is not None else np.zeros(len(te), bool); out["G6"] = dict(accepted=float(np.mean(a)), large_error_rate=float((te.e[a] > .5).mean()) if np.any(a) else None, main=J["decisions"]["G6"]["estimate"]); json.dump(out, open(EXT / "results/E024_sensitivity.json", "w"), indent=1); print(json.dumps(out, indent=1))
