"""Fits and freezes both guards on E014 test + E019 (already seen). Run once: python -m research.ext.guard_freeze"""
import hashlib, json, joblib
from research.ext.guard_dev import A, B, X, L, G
import pandas as pd
D = pd.concat([A, B], ignore_index=True); F = {"simple": (["flag", "ens", "fxe"], L), "learned": (["flag", "ens", "fmax", "psd", "P", "n", "u"], G)}; out = {}
for k, (c, m) in F.items():
    for th in (1.0, .5):
        f = f"research/ext/results/guard_{k}_{th:g}.joblib"; joblib.dump(dict(cols=c, model=m().fit(X(D, c), D.e > th)), f); out[f] = hashlib.sha256(open(f, "rb").read()).hexdigest()
json.dump(dict(n=len(D), note="models *_1 rank severe errors; models *_0.5 rank large errors and drive the accept tier", sha256=out), open("research/ext/results/guard_frozen.json", "w"), indent=1); print(out)
