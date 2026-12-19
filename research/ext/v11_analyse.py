"""Frozen analyses of protocol V11. Run once each: python -m research.ext.v11_analyse e021|e024|e025|e026 [--synthetic]"""
import glob, json, pickle, sys, warnings, joblib, numpy as np, pandas as pd
from scipy.stats import beta
from sklearn.metrics import roc_auc_score, average_precision_score
from research.ext.common import *
from research.ext.features import comp
from research.ext.e014_analyse import fit_offsets
from research.ext.guard_common import diagnostics
from research.ext.guard_dev import X as GX
warnings.filterwarnings("ignore"); SYN = "--synthetic" in sys.argv; NB = 20 if SYN else 4000; OUT = "_synthetic" if SYN else ""
rd = lambda n: pd.read_csv(EXT / f"results/{n}_manifest.csv", keep_default_na=False).drop(columns=["fmax", "frms"], errors="ignore"); pk = lambda n: {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / f"sets/{n}.pkl", "rb"))}
def iso(s): return pd.concat([pd.DataFrame({k: np.load(p)[k] for k in ("uid", "S_iso", "flag")}) for p in sorted(glob.glob(str(EXT / f"scores/iso_mace_medium__{s}/part*.npz")))]).rename(columns={"flag": "isoflag"})
def offs(nums, y, how="huber"): C = comp(nums); ok = (C > 0).sum(0) >= 5; g = (C[:, ~ok] == 0).all(1); c = np.zeros(119); c[ok] = fit_offsets((C / C.sum(1, keepdims=True))[g][:, ok], np.asarray(y)[g], how); return c, ok     # y = (E_dft - E_model)/n
def apply(nums, y, co): C = comp(nums); c, ok = co; r = np.asarray(y) - C @ c / C.sum(1); r[(C[:, ~ok] > 0).any(1)] = np.nan; return np.abs(r)
def ocsp_offsets(how="huber"):
    M = rd("E014"); M = M[M.set == "offset"].merge(load_scores("mace_medium", "ocsp")[["uid", "E"]].rename(columns={"E": "Em"}), on="uid"); n = pk("ocsp"); return offs([n[u] for u in M.uid], (M.E.astype(float) - M.Em) / M.n, how)
def fake(M, s): r = np.random.default_rng(5); n = len(M); h = r.lognormal(size=n); d = pd.DataFrame(dict(uid=M.uid, Pm=M.P.astype(float), umean=r.lognormal(size=n), u=h * r.lognormal(size=n), ens=h * .05 * r.lognormal(size=n), psd=h, fmax=h, fmean=h, fm=h, flag=r.random(n) < .1, e=h * .3 * r.lognormal(size=n), F=h, S_iso=r.random(n))); d["u"] = np.where(d.flag, np.inf, d.u); return M.drop(columns=["flag"], errors="ignore").merge(d, on="uid")
def run(d, fn, al, seed=20261262):
    d = d.reset_index(drop=True); v = np.array([fn(d.iloc[i]) for i in boot_idx(np.arange(len(d)), NB, seed)]); return dict(estimate=float(fn(d)), ci95=ci(v), ci_adj=ci(v, al), n=len(d))
sup = lambda q: "supported" if q["ci_adj"][0] > 0 else "contradicted" if q["ci_adj"][1] < 0 else "inconclusive"
fin = lambda s: np.nan_to_num(np.asarray(s, float), posinf=1e300)
def recall(d, s, th, b, r=np.random.default_rng(9)): v = fin(d[s]); o = np.lexsort((r.random(len(v)), -v))[:int(round(b * len(v)))]; y = (d.e > th).to_numpy(); return y[o].sum() / max(y.sum(), 1)
def B(d, s, y="e"): return float(np.mean([rho(g[s], g[y]) for _, g in d.groupby("bin")]))
def guard(d):
    for k in ("simple", "learned"):
        for th, nm in ((1, ""), (.5, "_acc")): m = joblib.load(EXT / f"results/guard_{k}_{th:g}.joblib"); d[k + nm] = m["model"].predict_proba(GX(d, m["cols"]))[:, 1]
    return d
def accept(cal, te, s, alpha=.10, conf=.90):
    best = None; q = np.sort(cal[s])
    for f in np.arange(.05, 1.0001, .05):
        t = q[int(np.ceil(f * len(q))) - 1]; a = cal[s] <= t; k, n = int((cal.e[a] > .5).sum()), int(a.sum()); ub = beta.ppf(conf, k + 1, n - k) if k < n else 1.
        if ub > alpha: break                       # fixed sequence, strictest first
        best = float(t)
    return best
def prospective(tag, set_):
    M = rd(tag); omat = tag == "E024"; d = M.drop(columns=["n"]) if not SYN else M
    if SYN: d = fake(M[M.set != "offset"], set_)
    else:
        n = pk(set_); F = pickle.load(open(EXT / f"sets/{set_}_labels_forces.pkl", "rb")); s = diagnostics(set_); med = load_scores("mace_medium", set_); s["F"] = s.uid.map({u: float(np.sqrt(((f - F[u]) ** 2).mean())) for u, f in zip(med.uid, med.F)}); d = d.merge(s, on="uid", validate="1:1"); y = (d.E.astype(float) - d.E_medium) / d.n
        o = (d.set == "offset").to_numpy(); co = offs([n[u] for u in d.uid[o]], y[o]) if omat else ocsp_offsets(); d["e"] = apply([n[u] for u in d.uid], y, co); co2 = offs([n[u] for u in d.uid[o]], y[o], "ols") if omat else ocsp_offsets("ols"); d["e_ols"] = apply([n[u] for u in d.uid], y, co2); d = d[~o]
        if omat: d = d.merge(iso("e24_iso"), on="uid", how="left")
    res = dict(protocol="V11 " + tag, synthetic=SYN, dropped=int(d.e.isna().sum())); d = guard(d[d.e.notna()].reset_index(drop=True)); cal, te = d[d.set == "cal"], d[d.set == "test"].reset_index(drop=True); th = 1.0 if (te.e > 1).sum() >= 30 else float(te.e.quantile(.95)); res["severe_threshold"] = th; al = .05 / 8; D = {}; te["r"] = 0
    if not omat: D["G1"] = run(te, lambda x: recall(x, "learned", th, .1) - recall(x, "ens", th, .1), al); D["G3"] = run(te, lambda x: recall(x, "simple", th, .2) - recall(x, "ens", th, .2), al)
    else:
        D["G2"] = run(te, lambda x: recall(x, "learned", th, .1) - recall(x, "ens", th, .1), al); auc = lambda x, s: roc_auc_score(x.e > th, rk(x[s])); D["G4"] = run(te, lambda x: auc(x, "learned") - auc(x, "u"), al); D["G7"] = run(te[~te.flag], lambda x: B(x, "ens") - B(x, "u"), al); te["S"] = te.S_iso.fillna(te.S_iso.median()); D["G8"] = run(te, lambda x: B(x, "S") - B(x, "u"), al)
    for q in D.values(): q["verdict"] = sup(q)
    acc = {}
    for s in ("learned_acc", "simple_acc", "ens", "u", "Pm"):
        t = accept(cal, te, s); a = te[s] <= t if t is not None else np.zeros(len(te), bool); k, n_ = int((te.e[a] > .5).sum()), int(a.sum()); acc[s] = dict(threshold=t, accepted=float(a.mean()), large_error_rate=k / n_ if n_ else None, upper95=float(beta.ppf(.95, k + 1, n_ - k)) if n_ > k else None, upper_adj=float(beta.ppf(1 - al, k + 1, n_ - k)) if n_ > k else None, base_rate=float((te.e > .5).mean()), severe_in_accepted=int((te.e[a] > th).sum()), severe_total=int((te.e > th).sum()))
    g = acc["learned_acc"]; D["G6" if omat else "G5"] = dict(estimate=g["large_error_rate"], upper_adj=g["upper_adj"], accepted=g["accepted"], verdict="no structure accepted" if not g["accepted"] else "supported" if g["upper_adj"] <= .1 else "met, not established" if g["large_error_rate"] <= .1 else "not met"); res["decisions"] = D; res["accept"] = acc
    SIG = ["u", "umean", "ens", "fmax", "fmean", "psd", "fm", "Pm", "simple", "learned"] + (["S"] if omat else []); r = np.random.default_rng(1); te["random"] = r.random(len(te)); T = {}
    for t in (.1, .25, .5, 1., 2., th):
        y = te.e > t
        if y.sum() < 10: continue
        T[f"{t:.3g}"] = dict(prevalence=float(y.mean()), events=int(y.sum()), **{s: dict(AUROC=float(roc_auc_score(y, rk(te[s]))), AUPRC=float(average_precision_score(y, rk(te[s]))), recall={str(b): float(np.mean([recall(te, s, t, b) for _ in range(20)])) for b in (.01, .02, .05, .1, .2, .3, .5)}, precision10=float(np.mean([recall(te, s, t, .1) for _ in range(20)]) * y.sum() / round(.1 * len(te))), false_alarm10=float((round(.1 * len(te)) - np.mean([recall(te, s, t, .1) for _ in range(20)]) * y.sum()) / (~y).sum())) for s in SIG + ["random"]})
    res["detection"] = T; res["B"] = {g: dict(n=len(x), **{s: B(x, s) for s in SIG}) for g, x in (("all", te), ("unflagged", te[~te.flag])) if len(x) > 50}; res["B_force"] = {s: B(te, s, "F") for s in ("u", "ens", "fmax", "fmean", "fm")}; res["share_flagged"] = float(te.flag.mean()); res["MAE"] = {str(b): float(x.e.mean()) for b, x in te.groupby("bin")}; res["median"] = {str(b): float(x.e.median()) for b, x in te.groupby("bin")}
    if not SYN: te["e0"] = te.e; te["e"] = te.e_ols; res["B_ols"] = {s: B(te.dropna(subset=["e"]), s) for s in SIG}; te["e"] = te.e0
    res["extra"] = {k: run(te, lambda x, a=a, b=b, f=f: recall(x, a, th, f) - recall(x, b, th, f), .05) for k, a, b, f in (("learned-simple@10", "learned", "simple", .1), ("simple-ens@10", "simple", "ens", .1), ("learned-ens@20", "learned", "ens", .2), ("learned-u@10", "learned", "u", .1))} if NB else {}
    json.dump(res, open(EXT / f"results/{tag}{OUT}.json", "w"), indent=1, default=float); pd.concat([cal, te]).drop(columns=["dir", "file"], errors="ignore").to_parquet(EXT / f"results/{tag}{OUT}_rows.parquet", index=False); print(json.dumps(dict(D=D, accept=acc, B=res["B"]), indent=1, default=float))
def e021():
    M = rd("E021")
    if SYN: o = fake(M, "")
    else: s = diagnostics("e21m").merge(iso("e21m"), on="uid"); n = pk("e21m"); o = M.drop(columns=["n"]).merge(s, on="uid"); o["e"] = apply([n[u] for u in o.uid], (o.E.astype(float) - o.E_medium) / o.n, ocsp_offsets()); o = o[o.e.notna()]
    a = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__test.parquet", columns=["uid", "chemsys", "p", "natoms", "E_dft", "E_pred"]).merge(pd.read_parquet(ROOT / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid").merge(iso("alex_e018"), on="uid"); a["s"] = (a.E_pred - a.E_dft) / a.natoms; a["e"] = a.s.abs()
    for m in ("mace_small", "mace_large"): a = a.merge(load_scores(m, "alex_test")[["uid", "E"]].rename(columns={"E": m}), on="uid")
    a["ens"] = np.std([a.E_pred / a.natoms, a.mace_small / a.natoms, a.mace_large / a.natoms], axis=0, ddof=1); cal = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__calibration.parquet"); num = {**pk("alex_cal"), **pk("alex_test")}; a["e_off"] = np.nan
    for p in (50., 100.): c, m = cal[cal.p == p], (a.p == p).to_numpy(); a.loc[m, "e_off"] = apply([num[u] for u in a.uid[m]], -a.s[m], offs([num[u] for u in c.uid], (c.E_dft - c.E_pred) / c.natoms))
    a["bin"] = a.p.map({50.: 2, 100.: 4}); a["chemsys"] = a.chemsys.map(lambda c: "-".join(sorted(c.split("-")))); a = a.dropna(subset=["bin"]).rename(columns={"u_lat_max": "u"}); W = a[["chemsys", "bin", "e", "e_off", "S_iso", "u", "ens"]].merge(o[["chemsys", "bin", "e", "S_iso", "u", "ens", "fm", "flag", "P"]], on=["chemsys", "bin"], suffixes=("_a", "_o")); W = W.dropna(subset=["S_iso_a", "S_iso_o"]); d = lambda s, ea="e_a": (lambda x: B(x, s + "_a", ea) - B(x, s + "_o", "e_o")); res = dict(protocol="V11 E021", synthetic=SYN, pairs=len(W), systems=int(W.chemsys.nunique()), pairs_by_bin=W.bin.value_counts().to_dict(), decisions={})
    def rb(fn, al):                                # resample chemical systems
        v = np.array([fn(W.iloc[i]) for i in boot_idx(W.chemsys, NB, 20261265)]); return dict(estimate=float(fn(W)), ci95=ci(v), ci_adj=ci(v, al), n=len(W))
    W["e_off"] = W.e_off.fillna(W.e_a)
    for k, s in (("M1", "S_iso"), ("M2", "u")): q = rb(d(s), .025); q["verdict"] = sup(q); res["decisions"][k] = q
    res["sensitivity"] = {"M1 offsets removed": rb(d("S_iso", "e_off"), .025), "M2 offsets removed": rb(d("u", "e_off"), .025), "ensemble": rb(d("ens"), .05), "ensemble offsets removed": rb(d("ens", "e_off"), .05)}; res["B"] = {f"{s}{x}": B(W, s + x, e) for s in ("S_iso", "u", "ens") for x, e in (("_a", "e_a"), ("_o", "e_o"))}; res["B_offsets_removed"] = {s: B(W, s + "_a", "e_off") for s in ("S_iso", "u", "ens")}; res["median_e"] = dict(alexandria=float(W.e_a.median()), opencsp=float(W.e_o.median())); res["error_rank_agreement"] = float(np.mean([rho(x.e_a, x.e_o) for _, x in W.groupby("bin")])); res["strain_agreement"] = float(np.mean([rho(x.S_iso_a, x.S_iso_o) for _, x in W.groupby("bin")])); q = W.groupby("bin").fm.transform(lambda x: pd.qcut(x, 3, labels=False)); res["by_model_force_tertile"] = {str(k): {s: B(W[q == k], s + "_o", "e_o") for s in ("S_iso", "u", "ens")} for k in range(3)}
    json.dump(res, open(EXT / f"results/E021{OUT}.json", "w"), indent=1, default=float); W.to_parquet(EXT / f"results/E021{OUT}_rows.parquet", index=False); print(json.dumps(res, indent=1, default=float))
def e026():
    M = rd("E014"); n = pk("ocsp"); med = load_scores("mace_medium", "ocsp")[["uid", "E"]].rename(columns={"E": "Em"}); r = np.random.default_rng(3); sel = set(pk("ocsp_ot"))
    if SYN: om = M[["uid"]].assign(Eo=med.set_index("uid").loc[M.uid].Em.to_numpy() + r.normal(size=len(M)), uo=r.random(len(M)))
    else: om = load_scores("mace_omat", "ocsp_ot")[["uid", "E", "u"]].rename(columns={"E": "Eo", "u": "uo"})
    M = M[M.uid.isin(sel)].merge(om, on="uid").merge(med, on="uid"); o = (M.set == "offset").to_numpy(); N = [n[u] for u in M.uid]; No = [n[u] for u in M.uid[o]]; E = M.E.astype(float); yo, dm = (E - M.Eo) / M.n, (M.Eo - M.Em) / M.n; M["eo"] = apply(N, yo, offs(No, yo[o])); M["dis"] = apply(N, dm, offs(No, dm[o])); t = M[~o].merge(pd.read_parquet(EXT / "results/E014_test_rows.parquet")[["uid", "e", "Sf", "u", "u_ens"]], on="uid").dropna(subset=["eo", "dis"]); c = comp([x["numbers"] for x in pickle.load(open(EXT / "sets/omat_ref.pkl", "rb"))]).sum(0); t["under_o"] = [(c[np.flatnonzero(comp([n[u]])[0])] < 5).any() for u in t.uid]; t["under_m"] = np.isinf(t.u); cov = t[~t.under_o]; al = .05 / 3; D = {}
    D["T1"] = run(cov, lambda x: B(x, "uo", "eo"), al); D["T1"]["verdict"] = "supported" if D["T1"]["ci_adj"][1] < .3 else "contradicted" if D["T1"]["ci_adj"][0] > .3 else "inconclusive"; D["T2"] = run(t, lambda x: B(x, "Sf", "eo"), al); D["T2"]["verdict"] = "supported" if D["T2"]["ci_adj"][1] < .1 else "contradicted" if D["T2"]["ci_adj"][0] > .1 else "inconclusive"; D["T3"] = run(t, lambda x: B(x, "dis", "e") - B(x, "u_ens", "e"), al); D["T3"]["verdict"] = sup(D["T3"])
    f = t.under_m; res = dict(protocol="V11 E026", synthetic=SYN, n=len(t), decisions=D, under_covered_omat=float(t.under_o.mean()), MAE=dict(mp_trained=float(t.e.mean()), omat_trained=float(t.eo.mean())), median=dict(mp_trained=float(t.e.median()), omat_trained=float(t.eo.median())), noble=dict(median_mp=float(t.e[f].median()), median_omat=float(t.eo[f].median())), covered=dict(median_mp=float(t.e[~f].median()), median_omat=float(t.eo[~f].median())), B_errors_omat={s: B(t, s, "eo") for s in ("uo", "Sf", "u_ens", "dis")}, B_errors_mp={s: B(t, s, "e") for s in ("u", "Sf", "u_ens", "dis")}, B_errors_mp_no_noble={s: B(t[~f], s, "e") for s in ("u", "Sf", "u_ens", "dis")}, B_errors_omat_no_noble={s: B(t[~f], s, "eo") for s in ("uo", "Sf", "u_ens", "dis")}, T3_no_noble=run(t[~f], lambda x: B(x, "dis", "e") - B(x, "u_ens", "e"), .05)); json.dump(res, open(EXT / f"results/E026{OUT}.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
{"e021": e021, "e024": lambda: prospective("E024", "e24"), "e025": lambda: prospective("E025", "e25"), "e026": e026}[sys.argv[1]]()
