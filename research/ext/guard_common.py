"""Label-free diagnostics for the reliability framework (E023-E025). Three MACE-MP-0 members; the medium model is the one being judged."""
import pickle, numpy as np, pandas as pd
from research.ext.common import EXT, load_scores
from research.ext.features import comp
M3 = ("mace_small", "mace_medium", "mace_large")
_cnt = None
def under_covered():
    global _cnt
    if _cnt is None: _cnt = comp([r["numbers"] for r in pickle.load(open(EXT / "sets/mptrj_ref.pkl", "rb"))]).sum(0)
    return _cnt < 5
def diagnostics(set_):
    """uid, n, flag, ens (energy/atom sd), fmax (largest atomic force disagreement), fmean, psd (pressure sd), u, umean, Pm (model pressure), fm (model force RMS)."""
    S = [load_scores(m, set_) for m in M3]; S = [s.set_index("uid").loc[S[1].uid].reset_index() for s in S]; d = S[1][["uid", "n", "u", "u_mean", "P"]].rename(columns={"P": "Pm", "u_mean": "umean"}); num = {r["uid"]: r["numbers"] for r in pickle.load(open(EXT / f"sets/{set_}.pkl", "rb"))}
    d["ens"] = np.std([s.E / s.n for s in S], axis=0, ddof=1); d["psd"] = np.std([s.P for s in S], axis=0, ddof=1); fa = [np.sqrt(np.var(np.stack([a, b, c]), axis=0, ddof=1).sum(1)) for a, b, c in zip(S[0].F, S[1].F, S[2].F)]
    d["fmax"] = [x.max() for x in fa]; d["fmean"] = [x.mean() for x in fa]; d["fm"] = [float(np.sqrt((f ** 2).mean())) for f in S[1].F]; d["flag"] = [bool(under_covered()[np.unique(_z(num[u]))].any()) for u in d.uid]; d["E_medium"] = S[1].E; return d
def _z(z):                                   # column index used by comp()
    c = comp([np.asarray(z)])[0]; return np.flatnonzero(c)
