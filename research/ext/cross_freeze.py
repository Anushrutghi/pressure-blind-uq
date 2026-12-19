"""Fits and freezes the cross-model guard on E014 test only. Cross-validated comparison printed for information. Run once: python -m research.ext.cross_freeze"""
import hashlib, json, pickle, joblib, numpy as np, pandas as pd
from research.ext.common import *
from research.ext.features import comp
from research.ext.e014_analyse import fit_offsets
from research.ext.guard_dev import A, X, G
from sklearn.metrics import roc_auc_score, average_precision_score
def met(s, e, th):
    s = np.nan_to_num(np.asarray(s, float), nan=0.); y = e > th; o = np.argsort(-s); return dict(AUROC=roc_auc_score(y, s), AP=average_precision_score(y, s), **{f"R{int(b * 100)}": y[o[:int(b * len(s))]].sum() / y.sum() for b in (.05, .1, .2, .3)})
def disagreement(uids, off, num, c, g):
    """|per-atom energy difference CHGNet - MACE medium| after removing per-element offsets fitted to the same difference on low-pressure structures. No labels."""
    y = (c.E / c.n - g.E.reindex(c.index) / g.n.reindex(c.index)).dropna(); o = [u for u in off if u in y.index]; C = comp([num[u] for u in o]); ok = (C > 0).sum(0) >= 5; k = (C[:, ~ok] == 0).all(1); w = np.zeros(119); w[ok] = fit_offsets((C / C.sum(1, keepdims=True))[k][:, ok], y[o].to_numpy()[k], "huber"); D = comp([num[u] for u in uids]); return np.abs(y.reindex(uids).to_numpy() - D @ w / D.sum(1))
COLS = ["flag", "ens", "fmax", "psd", "P", "n", "u"]
def XC(d): h = d.het.fillna(d.het.median()); return np.c_[X(d, COLS), np.log(np.maximum(h, 1e-6))]
def e014(): M = pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False); num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / "sets/ocsp.pkl", "rb"))}; return M, num, load_scores("chgnet", "ocsp").set_index("uid"), load_scores("mace_medium", "ocsp").set_index("uid")
if __name__ == "__main__":
    M, num, c, g = e014(); d = A.copy(); d["het"] = disagreement(d.uid, M.uid[M.set == "offset"], num, c, g); f = np.random.default_rng(4).integers(0, 5, len(d)); out = {}
    for th in (1., .5):
        y = (d.e > th).to_numpy(); P, Q = np.zeros(len(d)), np.zeros(len(d))
        for i in range(5): t = f != i; P[~t] = G().fit(XC(d)[t], y[t]).predict_proba(XC(d)[~t])[:, 1]; Q[~t] = G().fit(X(d, COLS)[t], y[t]).predict_proba(X(d, COLS)[~t])[:, 1]
        print(f"E014 cross-validated, > {th}"); print(pd.DataFrame({"cross-model guard": met(P, d.e.to_numpy(), th), "guard without CHGNet": met(Q, d.e.to_numpy(), th), "disagreement alone": met(d.het, d.e.to_numpy(), th), "ensemble": met(d.ens, d.e.to_numpy(), th)}).T.round(3).to_string())
        n = f"research/ext/results/guard_cross_{th:g}.joblib"; joblib.dump(G().fit(XC(d), y), n); out[n] = hashlib.sha256(open(n, "rb").read()).hexdigest()
    json.dump(out, open(EXT / "results/guard_cross_frozen.json", "w"), indent=1); print(out)
