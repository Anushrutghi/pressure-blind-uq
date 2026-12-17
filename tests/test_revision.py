import numpy as np
from scipy.stats import pearsonr
from pbu.revision import shared_z, _recall_at, _calls_for, _RankIso


def test_shared_z_equals_half_one_plus_rho():
    rng = np.random.default_rng(1)
    a = rng.normal(size=500); b = 0.3 * a + rng.normal(size=500) * 50   # very different scales
    assert abs(shared_z(a, b) - (1 + pearsonr(a, b).statistic) / 2) < 1e-12


def test_oracle_selection_recall():
    rng = np.random.default_rng(2)
    y = (rng.random(1000) < 0.2).astype(float); s = y + rng.random(1000) * 0.1   # oracle-like score
    assert _recall_at(y, s, 0.2) == 1.0
    assert abs(_calls_for(y, s, 1.0) - y.mean()) < 2e-3


def test_conformal_coverage_nominal():
    rng = np.random.default_rng(3)
    u = rng.random(20000); err = np.abs(rng.normal(size=20000)) * (0.1 + u)   # heteroscedastic, u informative
    f = _RankIso().fit(u[:10000], err[:10000])
    nc = err[:10000] / f(u[:10000]); q = np.quantile(nc, np.ceil(10001 * 0.9) / 10000)
    cov = np.mean(err[10000:] / f(u[10000:]) <= q)
    assert abs(cov - 0.9) < 0.01
