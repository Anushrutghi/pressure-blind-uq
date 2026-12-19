import json
import numpy as np
import pandas as pd
import pytest

import pbu.stage2 as s2
from pbu.stats import shared_fraction


def test_auroc_perfect_and_random():
    y = np.array([0] * 50 + [1] * 50)
    assert s2.auroc(y, np.arange(100, dtype=float)) == 1.0
    assert abs(s2.auroc(y, np.random.default_rng(0).random(100)) - 0.5) < 0.2


def test_auroc_handles_nan_and_single_class():
    y = np.array([0, 1] * 10); s = np.arange(20, dtype=float); s[0] = np.nan
    assert np.isfinite(s2.auroc(y, s))
    assert np.isnan(s2.auroc(np.zeros(20, int), np.arange(20.0)))


def test_orb_confidence_reduction():
    p_low = np.zeros(50); p_low[0] = 1.0        # expected bin 0
    p_high = np.zeros(50); p_high[49] = 1.0     # expected bin 49
    d = pd.DataFrame({"confidence_per_atom": [json.dumps([p_low.tolist(), p_high.tolist()])],
                      "confidence_predicted_bins": ["[0, 49]"]})
    out = s2._orb_scores(d)
    assert out.u_orbconf.iloc[0] == 49.0 and out.u_orbconf_mean.iloc[0] == 24.5


def test_shared_fraction_identical_vs_independent():
    rng = np.random.default_rng(1); a = rng.normal(size=5000)
    assert abs(shared_fraction(np.vstack([a, a])) - 1.0) < 1e-12
    assert abs(shared_fraction(np.vstack([a, rng.normal(size=5000)])) - 0.5) < 0.05
    assert shared_fraction(np.vstack([a, -a])) < 1e-12   # anti-correlated: nothing shared


def test_freeze_refuses_without_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(s2, "ROOT", tmp_path)
    with pytest.raises(SystemExit, match="gate"):
        s2.freeze()


def test_load_test_split_locked_without_freeze(monkeypatch):
    monkeypatch.setattr(s2.registry, "events", lambda name: [])
    with pytest.raises(RuntimeError, match="locked"):
        s2.load("mace_mp_0_medium", "test")
