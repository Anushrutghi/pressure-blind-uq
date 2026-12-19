"""E019/E020 analysis. Protocol: protocols/E019_prospective_rule.md. Run once: python -m research.ext.e019_analyse   (--synthetic: fake scores, no real output read)"""
import glob, json, pickle, sys, warnings, numpy as np, pandas as pd
from sklearn.neighbors import NearestNeighbors
from research.ext.common import *
from research.ext.features import comp
from research.ext.e014_analyse import fit_offsets
warnings.filterwarnings("ignore"); NB = 4000; AL = .05 / 5; SYN = "--synthetic" in sys.argv; MODELS = ("mace_small", "mace_medium", "mace_large")
def desc(s): ps = sorted((EXT / f"scores/mace_medium__{s}").glob("part_*.npz")); z = [np.load(p) for p in ps]; return np.concatenate([q["desc"] for q in z]), np.concatenate([q["Z"] for q in z]), np.concatenate([np.repeat(q["uid"], q["n"]) for q in z]) if s == "ocsp2" else None
def enriched_u():
    D0, Z0, _ = desc("mptrj_ref"); D1, Z1, _ = desc("mptrj_enrich"); D, Z = np.r_[D0, D1], np.r_[Z0, Z1]; X, zx, uid = desc("ocsp2"); d = np.full(len(X), np.inf)
    for z in np.unique(zx):
        if (Z == z).sum() >= 5: m = zx == z; d[m] = NearestNeighbors(n_neighbors=5).fit(D[Z == z]).kneighbors(X[m])[0].mean(1)
    return pd.Series(d).groupby(uid).max()
def offsets(how):
    M = pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False); M = M[M.set == "offset"].merge(load_scores("mace_medium", "ocsp")[["uid", "E"]].rename(columns={"E": "Em"}), on="uid"); num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / "sets/ocsp.pkl", "rb"))}
    C = comp([num[u] for u in M.uid]); ok = (C > 0).sum(0) >= 5; X = C / C.sum(1, keepdims=True); g = (C[:, ~ok] == 0).all(1); c = np.zeros(C.shape[1]); c[ok] = fit_offsets(X[g][:, ok], ((M.E.astype(float) - M.Em) / M.n).to_numpy()[g], how); return c, ok
def main():
    M = pd.read_csv(EXT / "results/E019_manifest.csv", keep_default_na=False); num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / "sets/ocsp2.pkl", "rb"))}; C = comp([num[u] for u in M.uid]); X = C / C.sum(1, keepdims=True); rng = np.random.default_rng(0)
    cnt = comp([r["numbers"] for r in pickle.load(open(EXT / "sets/mptrj_ref.pkl", "rb"))]).sum(0); M["flag"] = ((C > 0) & (cnt < 5)).any(1); res = dict(protocol="E019", synthetic=SYN, failures={})
    if SYN:
        h = rng.lognormal(size=len(M)); M["u"] = np.where(M.flag, np.inf, rng.lognormal(size=len(M))); M["u_enr"] = rng.lognormal(size=len(M)); M["ens"] = h * rng.lognormal(size=len(M)); e = {k: h * (1 + 3 * M.flag) * rng.normal(size=len(M)) for k in ("huber", "ols", "lad")}; M["F"] = M["fm"] = h; dropped = np.zeros(len(M), bool)
    else:
        FD = pickle.load(open(EXT / "sets/ocsp2_labels_forces.pkl", "rb"))
        for m in MODELS:
            s = load_scores(m, "ocsp2"); assert len(s) == len(M); res["failures"][m] = int((s.err != "").sum()); M = M.merge(s[["uid", "E"]].rename(columns={"E": "E_" + m}), on="uid", validate="1:1")
            if m == "mace_medium": M = M.merge(pd.DataFrame(dict(uid=s.uid, u=s.u, F=[float(np.sqrt(((f - FD[u]) ** 2).mean())) for u, f in zip(s.uid, s.F)], fm=[float(np.sqrt((f ** 2).mean())) for f in s.F])), on="uid")
        M["ens"] = M[["E_" + m for m in MODELS]].div(M.n, axis=0).std(axis=1); M["u_enr"] = M.uid.map(enriched_u()); y = ((M.E_mace_medium - M.E.astype(float)) / M.n).to_numpy(); e = {}
        for how in ("huber", "ols", "lad"): c, ok = offsets(how); e[how] = y + X @ c
        dropped = ((C > 0) & ~ok).any(1); res["flag_equals_infinite_u"] = float((M.flag == np.isinf(M.u)).mean())
    for k, v in e.items(): M["e_" + k] = np.abs(v)
    M["e"] = M.e_huber; M["rule"] = M.ens.rank(pct=True) + M.flag * 10; M["fl"] = M.flag.astype(float); res["dropped"] = int(dropped.sum()); M = M[~dropped].reset_index(drop=True)
    def B(d, s, y="e"): b = d.bin.to_numpy(); return meanB(d[s].to_numpy(float), d[y].to_numpy(float), b)
    def share80(d, s, q, rg):
        P = []
        for _, g in d.groupby("bin"): v = np.nan_to_num(g[s].to_numpy(float), posinf=1e300); o = np.lexsort((rg.random(len(g)), -v)); r = np.empty(len(o)); r[o] = np.arange(1, len(o) + 1); P.append((r / len(g))[(g.e >= g.e.quantile(1 - q)).to_numpy()])
        return float(np.quantile(np.concatenate(P), .8))
    def recall(d, s, ev, f, rg):
        h = n = 0
        for _, g in d.groupby("bin"): v = np.nan_to_num(g[s].to_numpy(float), posinf=1e300); o = np.lexsort((rg.random(len(g)), -v))[:int(round(f * len(g)))]; w = ev(g); h += w[o].sum(); n += w.sum()
        return float(h / max(n, 1))
    def run(d, fn):
        d = d.reset_index(drop=True); p = fn(d); v = np.array([fn(d.iloc[i]) for i in boot_idx(np.arange(len(d)), NB if not SYN else 20, 20261251)]); return dict(estimate=float(p), ci95=ci(v), ci_adj=ci(v, AL), n=len(d))
    U, K, N = M[~M.known], M[M.known], M[~M.flag]; keep = ["bin", "e", "u", "u_enr", "ens", "rule", "fl"]; rg = np.random.default_rng(20261252); D = {}
    D["R1"] = run(U[keep], lambda d: B(d, "rule") - B(d, "u")); D["R2"] = run(K[keep], lambda d: B(d, "rule") - B(d, "u")); D["R3"] = run(N[keep], lambda d: B(d, "ens") - B(d, "u")); D["R4"] = run(M[keep], lambda d: share80(d, "rule", .05, rg)); D["R5"] = run(U[keep], lambda d: B(d, "u") - B(d, "u_enr"))
    for k, q in D.items():
        lo, hi = q["ci_adj"]; q["verdict"] = ("supported" if hi < .8 else "contradicted" if lo > .8 else "inconclusive") if k == "R4" else ("supported" if lo > 0 else "contradicted" if hi < 0 else "inconclusive")
    res["decisions"] = D; res["rule_validated"] = all(D[k]["verdict"] == "supported" for k in ("R1", "R2", "R4")); S = {}; SIG = ("u", "u_enr", "ens", "rule", "fl")
    for nm, d in (("all", M), ("U", U), ("K", K), ("unflagged", N), ("flagged", M[M.flag]), ("N", M[~M.L]), ("L", M[M.L]), ("U unflagged", U[~U.flag]), ("K unflagged", K[~K.flag])):
        if len(d) < 50: S[nm] = dict(n=len(d)); continue
        S[nm] = dict(n=len(d), flagged=float(d.flag.mean()), median_e={str(b): float(g.e.median()) for b, g in d.groupby("bin")}, MAE=float(d.e.mean()), B={s: B(d, s) for s in SIG}, B_ols={s: B(d, s, "e_ols") for s in SIG}, B_lad={s: B(d, s, "e_lad") for s in SIG}, B_by_bin={s: {str(b): rho(g[s], g.e) for b, g in d.groupby("bin")} for s in SIG}, force={s: B(d, s, "F") for s in ("u", "ens", "fm")}, share80_worst5={s: float(np.mean([share80(d, s, .05, rg) for _ in range(20)])) for s in SIG}, recall10={ev: {s: float(np.mean([recall(d, s, f, .1, rg) for _ in range(20)])) for s in SIG} for ev, f in (("worst1pct", lambda g: (g.e >= g.e.quantile(.99)).to_numpy()), ("worst5pct", lambda g: (g.e >= g.e.quantile(.95)).to_numpy()), ("gt1eV", lambda g: (g.e > 1).to_numpy()))})
    q = {s: run(d[keep], f) for s, d, f in (("rule_minus_ens", M, lambda d: B(d, "rule") - B(d, "ens")), ("rule_minus_flag", M, lambda d: B(d, "rule") - B(d, "fl")), ("rule_minus_u_enr", M, lambda d: B(d, "rule") - B(d, "u_enr")))}; res["secondary"] = S; res["secondary_differences"] = q
    f = EXT / ("results/E019_synthetic.json" if SYN else "results/E019.json"); json.dump(res, open(f, "w"), indent=1, default=float); print(json.dumps(dict(decisions=D, validated=res["rule_validated"], diff=q, dropped=res["dropped"], B={k: v.get("B") for k, v in S.items()}), indent=1, default=float))
    if not SYN: M.drop(columns=["dir"]).to_parquet(EXT / "results/E019_rows.parquet", index=False)
main()
