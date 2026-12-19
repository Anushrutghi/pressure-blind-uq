"""E013 analysis. Protocol: research/ext/protocols/E013_model_generalization.md (committed before scoring)."""
import json, numpy as np, pandas as pd
from sklearn.metrics import average_precision_score
from research.ext.common import *
SEED, NB, ND = 20261231, 4000, 9
d = pd.read_parquet(ROOT / "results/singlepoints/mace_mp_0_medium__test.parquet", columns=["uid", "mat_id", "chemsys", "p", "natoms", "E_dft", "E_pred", "vol_pa"])
d = d.merge(pd.read_parquet(ROOT / "results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid")
for m in ("mace_small", "mace_large", "chgnet"):
    s = load_scores(m, "alex_test"); print(m, len(s), "failed", int((s.err != "").sum()))
    d = d.merge(s[["uid", "E", "u"]].rename(columns={"E": f"E_{m}", "u": f"u_{m}"}), on="uid", how="left", validate="1:1")
assert len(d) == 25480
n = d.natoms; d["S"] = 1 - d.vol_pa / d.mat_id.map(d[d.p == 0].set_index("mat_id").vol_pa); d["L"] = d.chemsys.map(is_lan)
ens = np.c_[d.E_mace_small / n, d.E_pred / n, d.E_mace_large / n]
d["e_ens"] = np.abs(ens.mean(1) - d.E_dft / n); d["u_ens"] = ens.std(1, ddof=1)
d["e_med"] = (d.E_pred - d.E_dft).abs() / n; d["u_med"] = d.u_lat_max
for m, k in (("mace_small", "small"), ("chgnet", "chg")): d[f"e_{k}"] = (d[f"E_{m}"] - d.E_dft).abs() / n; d[f"u_{k}"] = d[f"u_{m}"]
res = dict(protocol="research/ext/protocols/E013_model_generalization.md", n=len(d), chemsys=int(d.chemsys.nunique()), models={})
for k in ("chg", "small", "ens", "med"):
    r = dict(primary=k != "med", n_missing=int(d[f"e_{k}"].isna().sum()), MAE_meV=(d.groupby("p")[f"e_{k}"].mean() * 1000).round(1).to_dict())
    x = d[(d.p > 0) & d[f"e_{k}"].notna()].reset_index(drop=True); al = 0.05 / ND
    for lab, sub in (("all", x), ("N", x[~x.L]), ("L", x[x.L])):
        sub = sub.reset_index(drop=True); e, u, S, b, g = (sub[c].to_numpy() for c in (f"e_{k}", f"u_{k}", "S", "p", "chemsys"))
        fS, fSU, fU = crossfit([S], e, b, g, SEED), crossfit([S, u], e, b, g, SEED), crossfit([u], e, b, g, SEED)
        st = lambda i: (meanB(u[i], e[i], b[i]), meanB(S[i], e[i], b[i]), meanB(fSU[i], e[i], b[i]) - meanB(fS[i], e[i], b[i]), meanB(fSU[i], e[i], b[i]) - meanB(fU[i], e[i], b[i]))
        pt = st(np.arange(len(sub))); bs = np.array([st(i) for i in boot_idx(g, NB, SEED)]); D = bs[:, 1] - bs[:, 0]
        q = dict(n=len(sub), chemsys=int(sub.chemsys.nunique()), B_u=pt[0], B_u_ci95=ci(bs[:, 0]), B_S=pt[1], B_S_ci95=ci(bs[:, 1]), S_minus_u=pt[1] - pt[0], S_minus_u_ci95=ci(D), S_minus_u_adj=ci(D, al),
                 u_beyond_S=pt[2], u_beyond_S_ci95=ci(bs[:, 2]), u_beyond_S_adj=ci(bs[:, 2], al), S_beyond_u=pt[3], S_beyond_u_ci95=ci(bs[:, 3]),
                 B_u_by_p={str(p): rho(v[f"u_{k}"], v[f"e_{k}"]) for p, v in sub.groupby("p")}, B_S_by_p={str(p): rho(v.S, v[f"e_{k}"]) for p, v in sub.groupby("p")})
        lo, hi = q["S_minus_u_adj"]; q["verdict_S_vs_u"] = "strain better" if lo > 0 else "uncertainty better" if hi < 0 else "inconclusive"
        lo, hi = q["u_beyond_S_adj"]; q["verdict_increment"] = ("meaningful" if pt[2] >= 0.05 else "small") if lo > 0 else "not established"
        r[lab] = q
    z = d[d.p == 0]; r["B_u_0GPa"] = {l: rho(v[f"u_{k}"], v[f"e_{k}"]) for l, v in (("all", z), ("N", z[~z.L]), ("L", z[z.L]))}
    tail = {}
    for p, v in x.groupby("p"):
        y = (v[f"e_{k}"] >= v[f"e_{k}"].quantile(.99)).to_numpy(); y10 = (v[f"e_{k}"] > 10).to_numpy()
        tail[str(p)] = dict(n_gt10=int(y10.sum()), **{f"{nm}_{s}": val for s, c in (("u", f"u_{k}"), ("S", "S")) for nm, val in
                       (("recall_top10pct_worst1", float((rk(v[c])[y] > .9 * len(v)).mean())), ("AP_worst1", float(average_precision_score(y, rk(v[c])))))})
    r["tail"] = tail; res["models"][k] = r
    print(k, json.dumps({l: {c: r[l][c] for c in ("B_u", "B_S", "S_minus_u_adj", "verdict_S_vs_u", "u_beyond_S", "u_beyond_S_adj", "verdict_increment", "S_beyond_u")} for l in ("all", "N", "L")}, indent=1))
x = d[d.p > 0]; res["u_correlation_150GPa"] = x[x.p == 150][["u_med", "u_small", "u_chg", "u_ens"]].replace(np.inf, 1e9).corr("spearman").round(3).to_dict()
json.dump(res, open(EXT / "results/E013.json", "w"), indent=1)
