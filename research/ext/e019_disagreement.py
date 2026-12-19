"""Descriptive values of cross-model disagreement on E019 structures without a missing element (Table 8, sample 2). Run after v11_cross: python -m research.ext.e019_disagreement"""
import json, pickle, numpy as np, pandas as pd
from research.ext.common import *
from research.ext.cross_freeze import disagreement, e014
M, n, c, g = e014(); r = pd.read_parquet(EXT / "results/E019_rows.parquet"); n2 = {x["uid"]: x["numbers"] for x in pickle.load(open(EXT / "sets/ocsp2.pkl", "rb"))}
r["het"] = disagreement(r.uid, list(M.uid[M.set == "offset"]), {**n, **n2}, pd.concat([c, load_scores("chgnet", "ocsp2").set_index("uid")]), pd.concat([g, load_scores("mace_medium", "ocsp2").set_index("uid")])); miss = int(r.het.isna().sum()); d = r[~r.flag.astype(bool)].dropna(subset=["het"]).reset_index(drop=True)
B = lambda x: np.mean([rho(q.het, q.e) for _, q in x.groupby("bin")]); v = [B(d.iloc[i]) for i in boot_idx(np.arange(len(d)), 300, 1)]; o = d.sort_values("het", ascending=False).head(int(.1 * len(d)))
res = dict(label="descriptive", n=len(d), missing_chgnet=miss, B_covered=float(B(d)), ci95=ci(v), recall10_covered=float((o.e > 1).sum() / (d.e > 1).sum())); json.dump(res, open(EXT / "results/E019_disagreement.json", "w"), indent=1); print(res)
