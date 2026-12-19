"""Frozen analysis of Amendment 2 (E027). Needs E024/E025 row files and CHGNet scores. Run once: python -m research.ext.v11_cross [--synthetic]"""
import json, pickle, sys, joblib, warnings, numpy as np, pandas as pd
from scipy.stats import beta
from sklearn.metrics import roc_auc_score, average_precision_score
from research.ext.common import *
from research.ext.cross_freeze import disagreement, XC, e014
warnings.filterwarnings("ignore"); SYN = "--synthetic" in sys.argv; NB = 20 if SYN else 4000; AL = .05 / 9
inf = lambda v: np.nan_to_num(np.asarray(v, float), nan=0., posinf=1e300); B = lambda d, s: float(np.mean([rho(x[s], x.e) for _, x in d.groupby("bin")]))
def rec(d, s, t, b, r=np.random.default_rng(9)): v = inf(d[s]); o = np.lexsort((r.random(len(v)), -v))[:int(round(b * len(v)))]; y = (d.e > t).to_numpy(); return y[o].sum() / max(y.sum(), 1)
def run(d, f, al=AL): d = d.reset_index(drop=True); v = [f(d.iloc[i]) for i in boot_idx(np.arange(len(d)), NB, 20261270)]; q = dict(estimate=float(f(d)), ci95=ci(v), ci_adj=ci(v, al), n=len(d)); q["verdict"] = "supported" if q["ci_adj"][0] > 0 else "contradicted" if q["ci_adj"][1] < 0 else "inconclusive"; return q
def accept(cal, s):
    best, q = None, np.sort(cal[s])
    for f in np.arange(.05, 1.0001, .05):
        t = q[int(np.ceil(f * len(q))) - 1]; a = cal[s] <= t; k, n = int((cal.e[a] > .5).sum()), int(a.sum())
        if (beta.ppf(.9, k + 1, n - k) if k < n else 1.) > .1: break
        best = float(t)
    return best
M14, n14, c14, g14 = e014(); off14 = list(M14.uid[M14.set == "offset"]); D, res = {}, dict(protocol="V11 amendment 2, E027", synthetic=SYN)
def load(tag, set_):
    if SYN:                                        # E014 rows under another name, disagreement replaced by noise
        from research.ext.guard_dev import A; d = A.copy(); r = np.random.default_rng(1); d["het"] = r.random(len(d)); d["set"] = np.where(r.random(len(d)) < .12, "cal", "test"); d["learned"] = r.random(len(d)); return d
    d = pd.read_parquet(EXT / f"results/{tag}_rows.parquet"); num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / f"sets/{set_}.pkl", "rb"))}; c, g = load_scores("chgnet", set_).set_index("uid"), load_scores("mace_medium", set_).set_index("uid")
    if tag == "E024": m = pd.read_csv(EXT / "results/E024_manifest.csv", keep_default_na=False); off = list(m.uid[m.set == "offset"])
    else: num, c, g, off = {**n14, **num}, pd.concat([c14, c]), pd.concat([g14, g]), off14
    d["het"] = disagreement(d.uid, off, num, c, g); return d
d = load("E019", "ocsp2"); res["missing_E019"] = int(d.het.isna().sum()); d = d.dropna(subset=["het"]); D["H1"] = run(d, lambda x: B(x, "het") - B(x, "ens")); res["E019"] = {s: B(d, s) for s in ("het", "ens", "u")}
for tag, set_, (a, b, c, e) in (("E025", "e25", ("H2", "H4", "H6", "H8")), ("E024", "e24", ("H3", "H5", "H7", "H9"))):
    d = load(tag, set_); miss = int(d.het.isna().sum()); d["het"] = d.het.fillna(d.het.median())
    for t in ("1", "0.5"): d["cross" + t] = joblib.load(EXT / f"results/guard_cross_{t}.joblib").predict_proba(XC(d))[:, 1]
    cal, te = d[d.set == "cal"], d[d.set == "test"].reset_index(drop=True); th = 1.0 if (te.e > 1).sum() >= 30 else float(te.e.quantile(.95)); D[a] = run(te, lambda x: B(x, "het") - B(x, "ens")); D[b] = run(te, lambda x: rec(x, "het", th, .1) - rec(x, "ens", th, .1)); D[c] = run(te, lambda x: rec(x, "cross1", th, .1) - rec(x, "learned", th, .1)); A = {}
    for s in ("cross0.5", "het"):
        t = accept(cal, s); k = te[s] <= t if t is not None else np.zeros(len(te), bool); x, n = int((te.e[k] > .5).sum()), int(k.sum()); A[s] = dict(accepted=n / len(te), large_error_rate=x / n if n else None, upper_adj=float(beta.ppf(1 - AL, x + 1, n - x)) if n > x else None, severe_in_accepted=int((te.e[k] > th).sum()), severe_total=int((te.e > th).sum()))
    q = A["cross0.5"]; D[e] = dict(estimate=q["large_error_rate"], upper_adj=q["upper_adj"], accepted=q["accepted"], verdict="no structure accepted" if not q["accepted"] else "supported" if q["upper_adj"] <= .1 else "met, not established" if q["large_error_rate"] <= .1 else "not met"); y = te.e > th; S = ("het", "ens", "u", "learned", "cross1"); res[tag] = dict(missing_chgnet=miss, threshold=th, events=int(y.sum()), accept=A, B={s: B(te, s) for s in S}, B_covered={s: B(te[~te.flag], s) for s in S}, AUROC={s: float(roc_auc_score(y, rk(te[s]))) for s in S}, AUPRC={s: float(average_precision_score(y, rk(te[s]))) for s in S}, recall={s: {str(f): float(rec(te, s, th, f)) for f in (.01, .02, .05, .1, .2, .3, .5)} for s in S})
    if not SYN: d.to_parquet(EXT / f"results/E027_{tag}_rows.parquet", index=False)
res["decisions"] = D; json.dump(res, open(EXT / ("results/E027_synthetic.json" if SYN else "results/E027.json"), "w"), indent=1, default=float); print(json.dumps(D, indent=1, default=float))
