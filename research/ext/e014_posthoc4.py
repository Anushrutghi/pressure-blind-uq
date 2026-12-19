"""POST HOC 4: E014 top-fraction metrics with random tie-breaking. The frozen code gives tied scores their average rank, so when 25% of structures
share u = inf none of them enters the top decile, and V6 and the budget curves of u are tie artefacts. Mean over 50 random tie-breaks.
Run: python -m research.ext.e014_posthoc4"""
import json, numpy as np, pandas as pd
from research.ext.common import *
t = pd.read_parquet(EXT / "results/E014_test_rows.parquet"); t["inf"] = np.isinf(t.u); t["flag_ens"] = t.u_ens + np.where(t.inf, 1e6, 0); rng = np.random.default_rng(20261244); res = {"label": "post hoc"}
def pct(d, s):
    out = np.zeros(len(d))
    for b in range(5): m = (d.bin == b).to_numpy(); v = np.nan_to_num(d.loc[m, s].to_numpy(float), posinf=1e300); o = np.lexsort((rng.random(m.sum()), -v)); r = np.empty(len(o)); r[o] = np.arange(len(o)); out[m] = r / m.sum()
    return out                                                                # 0 = flagged first
for nm, d in (("all", t), ("finite", t[~t.inf].reset_index(drop=True))):
    Y = {"worst1pct": d.e >= d.groupby("bin").e.transform(lambda x: x.quantile(.99)), "worst5pct": d.e >= d.groupby("bin").e.transform(lambda x: x.quantile(.95)), "gt1eV": d.e > 1, "gt100meV": d.e > .1}; res[nm] = {}
    for s in ("u", "Sf", "u_ens", "flag_ens"):
        P = [pct(d, s) for _ in range(50 if s == "u" else 1)]
        for k, y in Y.items(): res[nm].setdefault(k, {"events": int(y.sum())})[s] = dict(recall={str(b): float(np.mean([(p[y] < b).mean() for p in P])) for b in (.05, .1, .2, .3, .5)}, budget80=float(np.mean([np.quantile(p[y], .8) for p in P])), precision10=float(np.mean([y[p < .1].mean() for p in P])))
res["share_of_worst1pct_with_inf_u"] = float(t.inf[(t.e >= t.groupby("bin").e.transform(lambda x: x.quantile(.99)))].mean())
json.dump(res, open(EXT / "results/E014_posthoc4.json", "w"), indent=1)
for k in ("all", "finite"):
    for y, v in res[k].items(): print(k, y, v["events"], {s: (round(q["recall"]["0.1"], 3), round(q["budget80"], 3), round(q["precision10"], 3)) for s, q in v.items() if s != "events"})
print(res["share_of_worst1pct_with_inf_u"])
