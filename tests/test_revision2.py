import numpy as np
import pandas as pd
from pbu.revision2 import (conformal_q, weighted_conformal_q, group_conformal_q, simulate_pair, sim_metrics,
                           decompose_frame)


def test_weighted_equals_standard_for_singletons():
    x = np.random.default_rng(0).random(501)
    assert weighted_conformal_q(x, np.arange(501)) == conformal_q(x)


def test_group_conformal_nominal_simultaneous_coverage():
    rng = np.random.default_rng(1); hits = []
    for _ in range(300):
        def draw(G):
            sizes = rng.integers(1, 8, G); g = np.repeat(np.arange(G), sizes)
            eff = rng.normal(0, 1, G)[g]
            return np.abs(eff + rng.normal(0, 1, len(g))), g
        nc, g = draw(200); q = group_conformal_q(nc, g)
        nt, gt = draw(1)
        hits.append(np.all(nt <= q))
    assert 0.86 <= np.mean(hits) <= 0.96


def test_sim_scale_free_recovers_rho_and_Sb_collapses():
    rng = np.random.default_rng(2)
    m = sim_metrics(*simulate_pair(0.8, 3270, 20000, rng))
    assert abs(m["rho_from_S_z"] - 0.8) < 0.02 and abs(m["rho_from_S_robust"] - 0.8) < 0.03
    assert abs(m["S_b"] - 0.5) < 0.03


def test_decomposition_sums():
    rng = np.random.default_rng(3)
    d = pd.DataFrame(dict(p=np.tile([0, 50, 100], 40), mat_id=np.repeat(np.arange(40), 3), dE_pa=rng.normal(size=120)))
    b, o, r = decompose_frame(d)
    assert np.allclose(b + o + r, d.dE_pa)
