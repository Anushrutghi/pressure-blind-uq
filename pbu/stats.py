"""Frozen statistics: hierarchical decomposition (§3), shared fraction (§4), grouped bootstrap."""
import numpy as np


def decomposition(r):
    """r: array (K variants, N structures) of signed residuals within one bin.

    Returns dict with bias2, struct_systematic, variant_var, mse; the three terms sum to mse
    (population variances, equal structure weights).
    """
    r = np.asarray(r, dtype=float)
    if r.ndim == 1:
        r = r[None, :]
    rbar = r.mean(axis=0)
    bias2 = rbar.mean() ** 2
    struct = rbar.var()                 # population variance over structures
    variant = r.var(axis=0).mean()      # population variance over variants, averaged
    mse = (r ** 2).mean()
    return {"bias2": float(bias2), "struct_systematic": float(struct),
            "variant_var": float(variant), "mse": float(mse)}


def shared_fraction(rbar_models):
    """rbar_models: array (M models, N structures) of variant-averaged residuals.

    S = Var_i(c_i) / mean_m Var_i(rbar_m,i), with c_i = mean_m rbar_m,i.
    """
    R = np.asarray(rbar_models, dtype=float)
    c = R.mean(axis=0)
    denom = R.var(axis=1).mean()
    return float(c.var() / denom) if denom > 0 else float("nan")


def grouped_bootstrap(stat_fn, groups, n_boot=2000, seed=0, alpha=0.05):
    """Resample whole groups with replacement. stat_fn(index_array) -> float."""
    groups = np.asarray(groups)
    uniq = np.unique(groups)
    idx_by_g = {g: np.flatnonzero(groups == g) for g in uniq}
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([idx_by_g[g] for g in pick])
        vals.append(stat_fn(idx))
    vals = np.asarray(vals)
    return float(np.nanpercentile(vals, 100 * alpha / 2)), float(np.nanpercentile(vals, 100 * (1 - alpha / 2)))


def holm(pvalues, alpha=0.05):
    """Holm step-down. Returns list of booleans (reject) in input order."""
    p = np.asarray(pvalues, dtype=float)
    order = np.argsort(p)
    m = len(p)
    reject = np.zeros(m, dtype=bool)
    for k, i in enumerate(order):
        if p[i] <= alpha / (m - k):
            reject[i] = True
        else:
            break
    return reject.tolist()
