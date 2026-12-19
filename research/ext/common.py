"""Shared analysis helpers for the extension (E013+)."""
import numpy as np, pandas as pd
from scipy.stats import rankdata
from sklearn.model_selection import GroupKFold
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; EXT = ROOT / "research/ext"
LAN = set("La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu".split())
def is_lan(c): return bool(LAN & set(c.split("-")))
def rk(x): return rankdata(np.nan_to_num(np.asarray(x, float), posinf=1e300))
def rho(a, b):
    a, b = rk(a), rk(b)
    if len(a) < 4 or a.std() == 0 or b.std() == 0: return np.nan
    return float(np.corrcoef(a, b)[0, 1])
def load_scores(model, set_):
    ps = sorted((EXT / f"scores/{model}__{set_}").glob("part_*.npz")); out = []
    for p in ps:
        z = np.load(p); F = np.split(z["F"], np.cumsum(z["n"])[:-1])
        out.append(pd.DataFrame(dict(uid=z["uid"], E=z["E"], n=z["n"], u=z["u_max"], u_mean=z["u_mean"], err=z["err"], P=-np.trace(z["S"], axis1=1, axis2=2) / 3, F=F)))
    return pd.concat(out, ignore_index=True)
def boot_idx(groups, n, seed):
    g, inv = np.unique(np.asarray(groups), return_inverse=True); by = [np.flatnonzero(inv == i) for i in range(len(g))]; rng = np.random.default_rng(seed)
    for _ in range(n): yield np.concatenate([by[i] for i in rng.integers(0, len(g), len(g))])
def meanB(x, e, b):
    return float(np.mean([rho(x[b == k], e[b == k]) for k in np.unique(b)]))
def crossfit(cols, e, b, groups, seed, k=5):
    """Within-bin ranks, linear model of rank(e), grouped cross-fitting; returns out-of-fold prediction."""
    X = np.zeros((len(e), len(cols))); y = np.zeros(len(e)); out = np.full(len(e), np.nan)
    for v in np.unique(b):
        m = b == v; y[m] = rk(e[m]) / m.sum()
        for j, c in enumerate(cols): X[m, j] = rk(c[m]) / m.sum()
    u = np.unique(groups); fold = dict(zip(u, np.random.default_rng(seed).integers(0, k, len(u)))); f = np.array([fold[g] for g in groups])
    for v in np.unique(b):
        for i in range(k):
            tr, te = (b == v) & (f != i), (b == v) & (f == i)
            if te.any():
                A = np.c_[np.ones(tr.sum()), X[tr]]; w = np.linalg.lstsq(A, y[tr], rcond=None)[0]; out[te] = np.c_[np.ones(te.sum()), X[te]] @ w
    return out
def ci(v, alpha=0.05): return [float(np.nanquantile(v, alpha / 2)), float(np.nanquantile(v, 1 - alpha / 2))]
