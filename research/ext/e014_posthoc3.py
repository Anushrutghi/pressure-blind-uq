"""POST HOC 3: increments beyond strain in E014 without infinite latent distances (grouped cross-fitting; intervals resample fixed out-of-fold predictions).
Run: python -m research.ext.e014_posthoc3   (output: logs/E014_v4_finite.log)"""
import numpy as np, pandas as pd
from research.ext.common import *
t = pd.read_parquet(EXT / "results/E014_test_rows.parquet"); t = t[~np.isinf(t.u)]
for k, x in (("all", t), ("N", t[~t.L]), ("L", t[t.L])):
    b, e, g = x.bin.to_numpy(), x.e.to_numpy(), x.chemsys.to_numpy(); P = {n: crossfit([x[c] for c in cs], e, b, g, 1) for n, cs in dict(S=["Sf"], Su=["Sf", "u"], Se=["Sf", "u_ens"], Seu=["Sf", "u_ens", "u"]).items()}; B = lambda n, i: meanB(P[n][i], e[i], b[i]); a = np.arange(len(e))
    v = np.array([(B("Su", i) - B("S", i), B("Se", i) - B("S", i)) for i in boot_idx(g, 300, 2)]); print(k, len(x), f"u beyond S {B('Su',a)-B('S',a):.3f}", ci(v[:, 0]), f"ens beyond S {B('Se',a)-B('S',a):.3f}", ci(v[:, 1]), f"u beyond S+ens {B('Seu',a)-B('Se',a):.3f}")
