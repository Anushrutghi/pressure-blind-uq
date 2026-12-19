"""Independent check of E027 (H1-H9). Imports no project code; reuses the helpers of check_v11.py. Written before any V11 analysis was run.
Run: .venv/bin/python research/ext/audit/check_v11_cross.py [--selftest]"""
import sys, json
src = open(__file__.replace("_cross", "")).read(); exec(src[:src.index("for tag, f in ((")])
def het(uids, off, Z, c, g): y = ((c.Ep / c.na) - (g.Ep / g.na).reindex(c.index)).dropna(); o = [u for u in off if u in y.index]; return pd.Series(_res([Z[u] for u in uids], y.reindex(uids), fit([Z[u] for u in o], y[o])), index=uids)
def _res(Z, y, co): A = np.array([fr(z) for z in Z]); return np.abs(y.to_numpy(float) - A @ co[0])     # keeps structures with unfitted elements (zero offset), as in the protocol code
c14 = scores("chgnet__ocsp"); off14 = list(o14.uid)
if "--selftest" in sys.argv:
    t = man("E014"); u = list(t.uid[t.set == "test"]); h = het(u, off14, n0, c14, m14); r = pd.read_parquet(X / "results/E014_test_rows.parquet").set_index("uid"); q = pd.DataFrame(dict(h=h, e=r.e, bin=r.bin)).dropna(); print("E014 disagreement correlation", round(B(q, "h"), 4), "(project code: 0.563)"); sys.exit()
def cross(d):
    L = lambda v: np.log(np.maximum(np.asarray(v, float), 1e-6)); u = d.u.to_numpy(float); u = np.where(np.isinf(u), u[np.isfinite(u)].max(), u); M = np.column_stack([d.flag.to_numpy(float), L(d.ens), np.log(np.maximum(d.fmax.to_numpy(np.float32), np.float32(1e-6))), L(d.psd), d.Pm.to_numpy(float) / 100, L(d.na), L(u), L(d.het.fillna(d.het.median()))]); return [joblib.load(X / f"results/guard_cross_{t}.joblib").predict_proba(M)[:, 1] for t in ("1", "0.5")]
G = {}; Z2 = pk("ocsp2"); c2, g2 = scores("chgnet__ocsp2"), scores("mace_medium__ocsp2"); r = pd.read_parquet(X / "results/E019_rows.parquet").set_index("uid"); r["het"] = het(list(r.index), off14, {**n0, **Z2}, pd.concat([c14, c2]), pd.concat([m14, g2])); r = r.dropna(subset=["het"]); G["H1"] = B(r, "het") - B(r, "ens")
for tag, s, (a, b, c, e) in (("E025", "e25", ("H2", "H4", "H6", "H8")), ("E024", "e24", ("H3", "H5", "H7", "H9"))):
    d, Z = diag(s); M = man(tag).set_index("uid"); d = d.join(M[["E", "bin", "set"]]); y = (d.E.astype(float) - d.Ep) / d.na; o = d.set == "offset"; d["e"] = resid([Z[u] for u in d.index], y, fit([Z[u] for u in d.index[o]], y[o]) if tag == "E024" else co14); ch, g = scores(f"chgnet__{s}"), scores(f"mace_medium__{s}")
    h = het(list(d.index), list(d.index[o]), Z, ch, g) if tag == "E024" else het(list(d.index), off14, {**n0, **Z}, pd.concat([c14, ch]), pd.concat([m14, g])); d["het"] = h; d = apply_guard(d[~o & d.e.notna()].copy()); d["het"] = d.het.fillna(d.het.median()); d["c1"], d["c5"] = cross(d); cal, te = d[d.set == "cal"], d[d.set == "test"].copy(); th = 1.0 if (te.e > 1).sum() >= 30 else te.e.quantile(.95)
    G[a] = B(te, "het") - B(te, "ens"); G[b] = rec(te, "het", th, .1) - rec(te, "ens", th, .1); G[c] = rec(te, "c1", th, .1) - rec(te, "learned1", th, .1); t, v = None, np.sort(cal.c5)
    for i in range(1, 21):
        x = v[int(np.ceil(round(i * .05, 10) * len(v))) - 1]; k = cal[cal.c5 <= x]; n = int((k.e > .5).sum())
        if n == len(k) or beta.ppf(.9, n + 1, len(k) - n) > .1: break
        t = x
    G[e] = None if t is None else float((te.e[te.c5 <= t] > .5).mean())
J = json.load(open(X / "results/E027.json"))["decisions"]; OUT = {}
for k, v in G.items(): j = J[k]["estimate"]; ok = (v is None) == (j is None) and (v is None or abs(v - j) < .01); OUT[k] = dict(frozen=j, independent=v, agree=bool(ok)); print(k, j, v, "OK" if ok else "DIFFERENT")
json.dump(OUT, open(X / "audit/check_v11_cross.json", "w"), indent=1, default=float)
