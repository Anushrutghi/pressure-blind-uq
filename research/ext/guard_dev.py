"""Development of the decision rule on data already seen (fit: E014 dev+test; select: E019). No prospective data. Run: python -m research.ext.guard_dev"""
import json, numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score
from research.ext.common import *
from research.ext.guard_common import diagnostics
warnings.filterwarnings("ignore")
def labels(which):
    if which == "ocsp":
        t = pd.read_parquet(EXT / "results/E014_test_rows.parquet")[["uid", "e", "Sf"]]; M = pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False); return t.merge(M[["uid", "bin", "P", "L"]], on="uid")
    return pd.read_parquet(EXT / "results/E019_rows.parquet")[["uid", "e", "bin", "P", "L"]]
A = diagnostics("ocsp").merge(labels("ocsp"), on="uid"); B = diagnostics("ocsp2").merge(labels("ocsp2"), on="uid")
lg = lambda x: np.log(np.maximum(x, 1e-6))
def X(d, k):
    c = dict(flag=d.flag.astype(float), ens=lg(d.ens), fmax=lg(d.fmax), psd=lg(d.psd), P=d.Pm / 100, n=lg(d.n), u=lg(np.where(np.isinf(d.u), d.u[~np.isinf(d.u)].max() if (~np.isinf(d.u)).any() else 1, d.u))); c["fxe"] = c["flag"] * c["ens"]; return np.column_stack([np.asarray(c[q], float) for q in k])
L = lambda: make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)); G = lambda: HistGradientBoostingClassifier(max_iter=150, max_depth=3, learning_rate=.05, min_samples_leaf=40, random_state=0)
CAND = {"logit: flag, ens": (["flag", "ens"], L), "logit: flag, ens, flag x ens": (["flag", "ens", "fxe"], L), "logit: + fmax, psd": (["flag", "ens", "fxe", "fmax", "psd"], L), "logit: + fmax, psd, P": (["flag", "ens", "fxe", "fmax", "psd", "P"], L), "boosted: flag, ens, fmax, psd": (["flag", "ens", "fmax", "psd"], G), "boosted: all": (["flag", "ens", "fmax", "psd", "P", "n", "u"], G)}
def main():
    print("E014", len(A), "E019", len(B)); res = {}
    for th in (.1, .25, .5, 1., 2.): print("prevalence >", th, round((A.e > th).mean(), 3), round((B.e > th).mean(), 3))
    rng = np.random.default_rng(3)
    def met(s, e, th):
        s = np.nan_to_num(np.asarray(s, float), posinf=1e300); y = e > th; o = np.lexsort((rng.random(len(s)), -s)); r = {f"R{int(b*100)}": y[o[:int(b * len(s))]].sum() / y.sum() for b in (.05, .1, .2, .3)}; return dict(AUROC=roc_auc_score(y, rankdata(s)), AP=average_precision_score(y, rankdata(s)), **r)
    for th in (.5, 1., 2.):
        S = {"random": rng.random(len(B)), "pressure": B.Pm, "latent": B.u, "latent mean": B.umean, "ens": B.ens, "fmax (atomic)": B.fmax, "fmean": B.fmean, "psd": B.psd, "model force": B.fm, "flag, then ens (E019 rule)": B.ens + 1e6 * B.flag}
        for k, (c, m) in CAND.items(): S[k] = m().fit(X(A, c), A.e > th).predict_proba(X(B, c))[:, 1]
        res[th] = {k: met(v, B.e.to_numpy(), th) for k, v in S.items()}; print(f"\n> {th} eV/atom"); print(pd.DataFrame(res[th]).T.round(3).to_string())
    json.dump({str(k): v for k, v in res.items()}, open(EXT / "results/guard_dev.json", "w"), indent=1, default=float)
    for nm, d in (("E014", A), ("E019", B)): print(nm, "within-bin corr with e:", {s: round(float(np.mean([rho(g[s], g.e) for _, g in d[~d.flag].groupby("bin")])), 3) for s in ("ens", "fmax", "fmean", "psd", "u", "umean", "fm")}, "(unflagged)")
if __name__ == "__main__": main()
