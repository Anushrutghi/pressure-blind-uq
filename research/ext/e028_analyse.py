"""Frozen analysis of Amendment 3 (E028). Run once: python -m research.ext.e028_analyse [--synthetic]"""
import json, pickle, sys, warnings, joblib, numpy as np, pandas as pd
from scipy.stats import beta
from research.ext.common import *
from research.ext.cross_freeze import disagreement, XC, e014
from research.ext.guard_common import diagnostics
from research.ext.guard_dev import X as GX
warnings.filterwarnings("ignore"); SYN = "--synthetic" in sys.argv; NB = 20 if SYN else 4000; AL = .05 / 4; LIMIT = .08
inf = lambda v: np.nan_to_num(np.asarray(v, float), nan=0., posinf=1e300)
B = lambda d, s: float(np.mean([rho(x[s], x.e) for _, x in d.groupby("bin")]))
def rec(d, s, t, b, r=np.random.default_rng(9)): v = inf(d[s]); o = np.lexsort((r.random(len(v)), -v))[:int(round(b * len(v)))]; y = (d.e > t).to_numpy(); return float(y[o].sum() / max(y.sum(), 1))
def run(d, f, al=AL): d = d.reset_index(drop=True); v = [f(d.iloc[i]) for i in boot_idx(np.arange(len(d)), NB, 20261281)]; q = dict(estimate=float(f(d)), ci95=ci(v), ci_adj=ci(v, al), n=len(d)); q["verdict"] = "supported" if q["ci_adj"][0] > 0 else "contradicted" if q["ci_adj"][1] < 0 else "inconclusive"; return q
lo = lambda k, n, a: float(beta.ppf(a, k, n - k + 1)) if k else 0.
up = lambda k, n, a: float(beta.ppf(1 - a, k + 1, n - k)) if k < n else 1.
def accept(cal, s):
    best, q, path = None, np.sort(inf(cal[s])), []
    for i in range(2, 21):
        t = q[int(np.ceil(round(i * .05, 10) * len(q))) - 1]; a = inf(cal[s]) <= t; k, n = int((cal.e[a] > .5).sum()), int(a.sum()); path.append([round(i * .05, 2), k, n, up(k, n, .1)])
        if path[-1][3] > LIMIT: break
        best = float(t)
    return best, path
def load():
    if SYN:                                        # seen data (E019) with a random stand-in for the disagreement; tests the code only
        from research.ext.guard_dev import B as S; d = S.copy(); r = np.random.default_rng(1); d["het"] = r.lognormal(size=len(d)); d["set"] = np.where(r.random(len(d)) < .25, "cal", "test"); d["nel"] = 3; return d, 0, 0
    from research.ext.v11_analyse_helpers import ocsp_offsets, apply
    M = pd.read_csv(EXT / "results/E028_manifest.csv", keep_default_na=False).drop(columns=["n", "fmax"]); num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / "sets/e28.pkl", "rb"))}; d = M.merge(diagnostics("e28"), on="uid", validate="1:1"); d["e"] = apply([num[u] for u in d.uid], (d.E.astype(float) - d.E_medium) / d.n, ocsp_offsets()); drop = int(d.e.isna().sum()); d = d[d.e.notna()].reset_index(drop=True)
    M14, n14, c14, g14 = e014(); d["het"] = disagreement(d.uid, list(M14.uid[M14.set == "offset"]), {**n14, **num}, pd.concat([c14, load_scores("chgnet", "e28").set_index("uid")]), pd.concat([g14, load_scores("mace_medium", "e28").set_index("uid")])); miss = int(d.het.isna().sum()); d["nel"] = d.chemsys.str.count("-") + 1; return d, drop, miss
def main():
    d, drop, miss = load(); d["het"] = d.het.fillna(d.het.median())
    for t in ("1", "0.5"):
        d["cross" + t] = joblib.load(EXT / f"results/guard_cross_{t}.joblib").predict_proba(XC(d))[:, 1]
        for k in ("simple", "learned"): m = joblib.load(EXT / f"results/guard_{k}_{t}.joblib"); d[k + t] = m["model"].predict_proba(GX(d, m["cols"]))[:, 1]
    cal, te = d[d.set == "cal"], d[d.set == "test"].reset_index(drop=True); th = 1.0 if (te.e > 1).sum() >= 30 else float(te.e.quantile(.95)); ACC = {}
    for s in ("cross0.5", "learned0.5", "simple0.5", "het", "ens", "u"):
        t, path = accept(cal, s); k = inf(te[s]) <= t if t is not None else np.zeros(len(te), bool); a = te[k]; x, n = int((a.e > .5).sum()), len(a); g = lambda c: {str(v): [int((q.e > .5).sum()), len(q)] for v, q in a.groupby(c)}
        ACC[s] = dict(threshold=t, path=path, n=n, accepted=n / len(te), accepted_lower_adj=lo(n, len(te), AL), large=x, rate=x / n if n else None, upper_adj=up(x, n, AL) if n else None, severe=int((a.e > th).sum()), median_error=float(a.e.median()) if n else None, by_bin=g("bin"), by_elements=g("nel"), by_flag=g("flag"))
    q = ACC["cross0.5"]; D = dict(K1=dict(estimate=q["rate"], upper_adj=q["upper_adj"], verdict="no structure accepted" if not q["n"] else "supported" if q["upper_adj"] <= .1 else "met, not established" if q["rate"] <= .1 else "not met"), K2=dict(estimate=q["accepted"], lower_adj=q["accepted_lower_adj"], verdict="supported" if q["accepted_lower_adj"] > .2 else "not supported"), K3=run(te, lambda x: rec(x, "cross1", th, .1) - rec(x, "ens", th, .1)), K4=run(te, lambda x: B(x, "het") - B(x, "ens")))
    S = ("cross1", "learned1", "simple1", "het", "ens", "u", "Pm"); res = dict(protocol="V11 amendment 3, E028", synthetic=SYN, dropped=drop, missing_chgnet=miss, n_cal=len(cal), n_test=len(te), severe_threshold=th, severe_total=int((te.e > th).sum()), base_rate=float((te.e > .5).mean()), share_flagged=float(te.flag.mean()), decisions=D, validated=all(D[k]["verdict"] == "supported" for k in ("K1", "K2", "K3")), accept=ACC, B={s: B(te, s) for s in S}, B_covered={s: B(te[~te.flag], s) for s in S}, recall={s: {str(f): float(np.mean([rec(te, s, th, f) for _ in range(20)])) for f in (.01, .02, .05, .1, .2, .3, .5)} for s in S})
    json.dump(res, open(EXT / ("results/E028_synthetic.json" if SYN else "results/E028.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
    if not SYN: d.drop(columns=["dir"], errors="ignore").to_parquet(EXT / "results/E028_rows.parquet", index=False)
if __name__ == "__main__": main()
