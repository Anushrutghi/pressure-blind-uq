"""E014 and E018 analyses. Protocol: research/ext/protocols/E014_external_validation.md (committed before scoring)."""
import json, pickle, glob, sys, warnings, numpy as np, pandas as pd
from sklearn.linear_model import HuberRegressor, QuantileRegressor
from sklearn.metrics import average_precision_score
from research.ext.common import *
from research.ext.features import comp
warnings.filterwarnings("ignore"); NB = 4000
def load_iso(s): return pd.concat([pd.DataFrame(dict(np.load(p))) for p in sorted(glob.glob(str(EXT / f"scores/iso_mace_medium__{s}/part*.npz")))], ignore_index=True)
def fit_offsets(X, y, how):
    c0 = np.linalg.lstsq(X, y, rcond=None)[0]; r = y - X @ c0          # both robust losses are regression-equivariant, so fitting the residual is the same problem, better conditioned
    if how == "ols": return c0
    if how == "huber": return c0 + HuberRegressor(fit_intercept=False, alpha=1e-6, max_iter=5000).fit(X, r).coef_
    return c0 + QuantileRegressor(quantile=.5, alpha=0, fit_intercept=False, solver="highs").fit(X, r).coef_
def linfit(dev, te, cols, tgt):
    out = np.zeros(len(te))
    for b in range(5):
        c, t = dev[dev.bin == b], (te.bin == b).to_numpy(); w = np.linalg.lstsq(np.c_[np.ones(len(c)), np.column_stack([rk(c[k]) / len(c) for k in cols])], rk(c[tgt]) / len(c), rcond=None)[0]
        R = [np.searchsorted(np.sort(np.nan_to_num(c[k].to_numpy(float), posinf=1e300)), np.nan_to_num(te.loc[t, k].to_numpy(float), posinf=1e300)) / len(c) for k in cols]; out[t] = np.c_[np.ones(t.sum()), np.column_stack(R)] @ w
    return out
def e014():
    M = pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False); rows = {r["uid"]: r for r in pickle.load(open(EXT / "sets/ocsp.pkl", "rb"))}; FD = pickle.load(open(EXT / "sets/ocsp_labels_forces.pkl", "rb")); res = dict(protocol="E014", failures={})
    M["E"] = M.E.astype(float); M["P"] = M.P.astype(float)
    for m in ("mace_medium", "mace_small", "mace_large", "chgnet"):
        s = load_scores(m, "ocsp"); assert len(s) == len(M); res["failures"][m] = int((s.err != "").sum())
        s[f"F_{m}"] = [float(np.sqrt(((f - FD[u]) ** 2).mean())) for u, f in zip(s.uid, s.F)]; M = M.merge(s[["uid", "E", "u", "P", f"F_{m}"]].rename(columns={"E": f"E_{m}", "u": f"u_{m}", "P": f"P_{m}"}), on="uid", validate="1:1")
    iso = load_iso("ocsp_iso"); res["iso_flags"] = {str(k): int(v) for k, v in iso.flag.value_counts().items()}; M = M.merge(iso[["uid", "S_iso", "flag"]], on="uid", how="left")
    C = comp([rows[u]["numbers"] for u in M.uid]); X = C / C.sum(1, keepdims=True); off, dev_, te_ = ((M.set == k).to_numpy() for k in ("offset", "dev", "test")); ok_el = (C[off] > 0).sum(0) >= 5; good = ~((C > 0) & ~ok_el).any(1); res["dropped_energy_test"] = int((te_ & ~good).sum()); el = np.flatnonzero(ok_el); Xe = X[:, el]
    M["E_ens"] = M[["E_mace_small", "E_mace_medium", "E_mace_large"]].mean(1); M["u_ens"] = (M[["E_mace_small", "E_mace_medium", "E_mace_large"]].div(M.n, axis=0)).std(axis=1); res["alignment_cv"] = {}
    for m in ("mace_medium", "mace_small", "mace_large", "chgnet", "ens"):
        y = ((M.E - M[f"E_{m}"]) / M.n).to_numpy()
        for how, mask in (("huber", off), ("ols", off), ("lad", off), ("huber_dev", dev_)) if m == "mace_medium" else (("huber", off),):
            mk = mask & good; M[f"r_{m}_{how}"] = -(y - Xe @ fit_offsets(Xe[mk], y[mk], "huber" if how == "huber_dev" else how)); M.loc[~good, f"r_{m}_{how}"] = np.nan
        if m == "mace_medium":                                   # out-of-sample alignment quality inside the offset set
            k = np.flatnonzero(off & good); f = np.random.default_rng(1).integers(0, 5, len(k))
            for how in ("huber", "ols", "lad"):
                r = np.concatenate([y[k[f == i]] - Xe[k[f == i]] @ fit_offsets(Xe[k[f != i]], y[k[f != i]], how) for i in range(5)]); res["alignment_cv"][how] = dict(median_abs_meV=float(np.median(np.abs(r)) * 1000), mean_abs_meV=float(np.abs(r).mean() * 1000))
    M["e"] = M.r_mace_medium_huber.abs(); M["u"] = M.u_mace_medium; M["F"] = M.F_mace_medium; M["dP"] = (M.P_mace_medium - M.P).abs(); M["e_ens"] = M.r_ens_huber.abs(); M["Sf"] = M.S_iso.fillna(M.S_iso.median())
    dv, t = M[dev_ & good & M.e.notna()].reset_index(drop=True), M[te_].reset_index(drop=True); tE = t[t.e.notna()].reset_index(drop=True)
    tE["f_S"], tE["f_Su"], tE["f_u"] = linfit(dv, tE, ["Sf"], "e"), linfit(dv, tE, ["Sf", "u"], "e"), linfit(dv, tE, ["u"], "e")
    def B(d, s, y="e"): return float(np.mean([rho(g[s], g[y]) for _, g in d.groupby("bin")]))
    def arr(d, cols): return {c: d[c].to_numpy(float) for c in cols}
    def mb(A, s, y, i, b): return meanB(A[s][i], A[y][i], b[i])
    al = 0.05 / 7; dec = {}
    def run(d, fn, seed):
        pt = fn(np.arange(len(d))); bs = np.array([fn(i) for i in boot_idx(d.chemsys, NB, seed)]); return dict(estimate=float(pt), ci95=ci(bs), ci_adj=ci(bs, al), n=len(d))
    def rec(A, s, b, y):
        v = []
        for k in range(5): m = b == k; v.append((rk(A[s][m]) > .9 * m.sum())[y[m]])
        return np.concatenate(v).mean()
    cols = ["u", "Sf", "e", "u_ens", "f_S", "f_Su", "f_u"]; sN, sL = tE[~tE.L].reset_index(drop=True), tE[tE.L].reset_index(drop=True); bt = t.bin.to_numpy(); At = arr(t, ["u", "Sf", "F"]); W = {}
    for nm, d in (("N", sN), ("L", sL), ("all", tE)): W[nm] = (arr(d, cols), d.bin.to_numpy())
    aN, bN = W["N"]; aL, bL = W["L"]; aA, bA = W["all"]
    dec["V1"] = run(sN, lambda i: mb(aN, "u", "e", i, bN), 20261234); dec["V2"] = run(sN, lambda i: mb(aN, "Sf", "e", i, bN) - mb(aN, "u", "e", i, bN), 20261234); dec["V3"] = run(sL, lambda i: mb(aL, "Sf", "e", i, bL) - mb(aL, "u", "e", i, bL), 20261234)
    dec["V4"] = run(tE, lambda i: mb(aA, "f_Su", "e", i, bA) - mb(aA, "f_S", "e", i, bA), 20261234); dec["V5"] = run(t, lambda i: mb(At, "Sf", "F", i, bt) - mb(At, "u", "F", i, bt), 20261234)
    def v6(i):
        b, e = bA[i], aA["e"][i]; y = np.zeros(len(i), bool)
        for k in range(5): m = b == k; y[m] = e[m] >= np.quantile(e[m], .99)
        return rec({s: aA[s][i] for s in ("u", "Sf")}, "u", b, y) - rec({s: aA[s][i] for s in ("u", "Sf")}, "Sf", b, y)
    dec["V6"] = run(tE, v6, 20261234); dec["V7"] = run(tE, lambda i: mb(aA, "u_ens", "e", i, bA) - mb(aA, "u", "e", i, bA), 20261234)
    g = lambda q, thr, up: "supported" if ((q["ci_adj"][0] > thr) if up else (q["ci_adj"][1] < thr)) else "contradicted" if ((q["ci_adj"][1] < thr) if up else (q["ci_adj"][0] > thr)) else "inconclusive"
    for k, thr, up in (("V1", .3, False), ("V2", 0, True), ("V3", 0, False), ("V4", 0, True), ("V5", 0, True), ("V6", 0, True), ("V7", 0, True)): dec[k]["verdict"] = g(dec[k], thr, up)
    if dec["V4"]["verdict"] == "supported" and dec["V4"]["estimate"] < .05: dec["V4"]["verdict"] = "small (above 0, below 0.05)"
    res["decisions"] = dec; print(json.dumps(dec, indent=1))
    S = {}
    for nm, d in (("all", tE), ("N", tE[~tE.L]), ("L", tE[tE.L]), ("n<=10", tE[tE.n <= 10]), ("n11-14", tE[(tE.n > 10) & (tE.n <= 14)]), ("n>14", tE[tE.n > 14])):
        S[nm] = dict(n=len(d), MAE_meV={str(b): float(x.e.mean() * 1000) for b, x in d.groupby("bin")}, median_meV={str(b): float(x.e.median() * 1000) for b, x in d.groupby("bin")},
            energy={s: B(d, s) for s in ("u", "Sf", "u_ens")}, force={s: B(d, s, "F") for s in ("u", "Sf", "u_ens")}, pressure={s: B(d, s, "dP") for s in ("u", "Sf", "u_ens")}, chgnet_energy=float(np.mean([rho(x.u_chgnet, x.r_chgnet_huber.abs()) for _, x in d.groupby("bin")])), chgnet_strain=float(np.mean([rho(x.Sf, x.r_chgnet_huber.abs()) for _, x in d.groupby("bin")])),
            small_latent=float(np.mean([rho(x.u_mace_small, x.r_mace_small_huber.abs()) for _, x in d.groupby("bin")])), ens_on_ens_mean=float(np.mean([rho(x.u_ens, x.e_ens) for _, x in d.groupby("bin")])),
            u_by_bin={str(b): rho(x.u, x.e) for b, x in d.groupby("bin")}, S_by_bin={str(b): rho(x.Sf, x.e) for b, x in d.groupby("bin")}, estimators={h: {s: float(np.mean([rho(x[s], x[f"r_mace_medium_{h}"].abs()) for _, x in d.groupby("bin")])) for s in ("u", "Sf", "u_ens")} for h in ("huber", "ols", "lad", "huber_dev")})
    S["S_beyond_u_all"] = B(tE, "f_Su") - B(tE, "f_u"); res["secondary"] = S
    tE["f_uS_ens"] = linfit(dv, tE, ["Sf", "u_ens"], "e"); bud = {}
    for nm, y in (("gt100meV", tE.e > .1), ("gt500meV", tE.e > .5), ("gt1eV", tE.e > 1), ("worst5pct", tE.e >= tE.groupby("bin").e.transform(lambda x: x.quantile(.95)))):
        y = y.to_numpy(); bud[nm] = dict(events=int(y.sum()))
        if y.sum() < 10: continue
        for s in ("u", "Sf", "u_ens", "f_Su", "f_uS_ens"):
            q = {}
            for b in [.01, .02, .05, .1, .2, .3, .5]:
                fl = np.zeros(len(tE), bool)
                for k in range(5): m = bA == k; fl[m] = rk(tE[s][m]) > (1 - b) * m.sum()
                q[str(b)] = dict(recall=float(fl[y].mean()), precision=float(y[fl].mean()))
            pct = np.zeros(len(tE))
            for k in range(5): m = bA == k; pct[m] = 1 - rk(tE[s][m]) / m.sum()
            q["budget_for_80"] = float(np.quantile(pct[y], .8)); q["AP"] = float(average_precision_score(y, -pct)); q["prevalence"] = float(y.mean()); bud[nm][s] = q
    res["budgets"] = bud
    cal = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__calibration.parquet").merge(pd.read_parquet(ROOT / "results/latent_kaggle/mace_mp_0_medium__calibration__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid"); cal["e"] = (cal.E_pred - cal.E_dft).abs() / cal.natoms; cov = {}
    for k in range(5):
        c = cal[cal.p == [0, 25, 50, 75, 100][k]]; x = tE[tE.bin == k]; w = c.e.quantile(.9); r = (c.e / c.u_lat_max).quantile(.9); cov[str(k)] = dict(alex_pressure=[0, 25, 50, 75, 100][k], constant_width=float((x.e <= w).mean()), scaled_by_u=float((x.e <= r * x.u).mean()))
    res["alexandria_calibrated_90pct_coverage"] = cov; tE.drop(columns=["dir"]).to_parquet(EXT / "results/E014_test_rows.parquet", index=False); json.dump(res, open(EXT / "results/E014.json", "w"), indent=1, default=float)
def e018():
    d = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__test.parquet", columns=["uid", "mat_id", "chemsys", "p", "natoms", "E_dft", "E_pred", "vol_pa"]).merge(pd.read_parquet(ROOT / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid"); d["s"] = (d.E_pred - d.E_dft) / d.natoms; d["e"] = d.s.abs(); z = d[d.p == 0].set_index("mat_id"); d["S"] = 1 - d.vol_pa / d.mat_id.map(z.vol_pa); d["grow"] = d.e - d.mat_id.map(z.e)
    cal = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__calibration.parquet"); nums = {r["uid"]: r["numbers"] for k in ("cal", "test") for r in pickle.load(open(EXT / f"sets/alex_{k}.pkl", "rb"))}; d["e_off"] = np.nan
    for p in (50., 100., 150.):
        c, m = cal[cal.p == p], (d.p == p).to_numpy(); Xc, Xt = (comp([nums[u] for u in q]) for q in (c.uid, d.uid[m])); Xc /= Xc.sum(1, keepdims=True); Xt /= Xt.sum(1, keepdims=True); w = fit_offsets(Xc, ((c.E_pred - c.E_dft) / c.natoms).to_numpy(), "huber"); d.loc[m, "e_off"] = np.abs(d.s[m] - Xt @ w)
    iso = load_iso("alex_e018"); x = d.merge(iso, on="uid"); x["L"] = x.chemsys.map(is_lan); fc = comp([r["numbers"] for r in pickle.load(open(EXT / "sets/mptrj_ref.pkl", "rb"))]); cnt = (fc > 0).sum(0); x["rar"] = [-int(min(cnt[k] for k in set(nums[u]))) for u in x.uid]
    res = dict(protocol="E018", n_materials=int(x.mat_id.nunique()), flags={str(k): int(v) for k, v in x.flag.value_counts().items()})
    for nm, g in (("N", x[~x.L]), ("L", x[x.L])):
        g = g.reset_index(drop=True); b = g.p.to_numpy(); A = {c: g[c].to_numpy(float) for c in ("S_iso", "S", "u_lat_max", "e", "e_off", "grow", "rar")}; G = lambda i, s="S_iso", t="e": meanB(A[s][i], A[t][i], b[i]) - meanB(A["u_lat_max"][i], A[t][i], b[i]); I = list(boot_idx(g.mat_id, NB, 20261236)); bs = [G(i) for i in I]; a = np.arange(len(g)); lo, hi = ci(bs, .025)
        r = dict(n_materials=int(g.mat_id.nunique()), G=G(a), ci95=ci(bs), ci_adj=[lo, hi], verdict="strain better" if lo > 0 else "u better" if hi < 0 else "inconclusive", B={t: {s: {str(p): rho(q[s], q[t]) for p, q in g.groupby("p")} for s in ("S_iso", "S", "u_lat_max", "rar")} for t in ("e", "e_off", "grow")}, rho_iso_dft={str(p): rho(q.S_iso, q.S) for p, q in g.groupby("p")})
        for k, (s, t) in {"G_dft_strain": ("S", "e"), "G_offset_removed": ("S_iso", "e_off"), "G_error_growth": ("S_iso", "grow")}.items(): r[k] = dict(estimate=G(a, s, t), ci95=ci([G(i, s, t) for i in I[:1000]]))
        if nm == "L": r["leave_one_element_out"] = {el: G(np.flatnonzero(~g.chemsys.str.split("-").map(lambda c: el in c).to_numpy())) for el in sorted(LAN)}; r["single_element"] = {el: dict(n=int(k.sum() // 3), G=G(np.flatnonzero(k))) for el in sorted(LAN) if (k := g.chemsys.str.split("-").map(lambda c: el in c).to_numpy()).sum() >= 150}
        res[nm] = r; print(nm, json.dumps(r, indent=1, default=float))
    json.dump(res, open(EXT / "results/E018.json", "w"), indent=1, default=float)
if __name__ == "__main__": {"e014": e014, "e018": e018}[sys.argv[1]]()
