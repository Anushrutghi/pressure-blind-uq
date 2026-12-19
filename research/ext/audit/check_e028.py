"""Independent check of E028 (K1-K4). Imports no project code; reuses the helpers of the other checks. Written before any E028 structure was scored.
Run: .venv/bin/python research/ext/audit/check_e028.py"""
import json, sys
src = open(__file__.replace("check_e028", "check_v11_cross")).read(); _f = __file__; __file__ = _f.replace("check_e028", "check_v11_cross"); exec(src[:src.index("G = {}; Z2")])
d, Z = diag("e28"); M = man("E028").set_index("uid"); d = d.join(M[["E", "bin", "set"]]); d["e"] = resid([Z[u] for u in d.index], (d.E.astype(float) - d.Ep) / d.na, co14); d["het"] = het(list(d.index), off14, {**n0, **Z}, pd.concat([c14, scores("chgnet__e28")]), pd.concat([m14, scores("mace_medium__e28")])); d = d[d.e.notna()].copy(); d["het"] = d.het.fillna(d.het.median()); d["c1"], d["c5"] = cross(d)
cal, te = d[d.set == "cal"], d[d.set == "test"]; th = 1.0 if (te.e > 1).sum() >= 30 else te.e.quantile(.95); v, t = np.sort(cal.c5), None
for pct in range(10, 101, 5):
    x = v[-(-pct * len(v) // 100) - 1]; k = cal[cal.c5 <= x]; n = int((k.e > .5).sum())
    if n == len(k) or beta.ppf(.9, n + 1, len(k) - n) > .08: break
    t = x
a = te[te.c5 <= t] if t is not None else te[:0]; G = dict(K1=float((a.e > .5).mean()) if len(a) else None, K2=len(a) / len(te), K3=rec(te, "c1", th, .1) - rec(te, "ens", th, .1), K4=B(te, "het") - B(te, "ens"))
J = json.load(open(X / "results/E028.json"))["decisions"]; OUT = {}
for k, g in G.items(): j = J[k]["estimate"]; ok = (g is None) == (j is None) and (g is None or abs(g - j) < .01); OUT[k] = dict(frozen=j, independent=g, agree=bool(ok)); print(k, j, g, "OK" if ok else "DIFFERENT")
json.dump(OUT, open(X / "audit/check_e028.json", "w"), indent=1, default=float)
