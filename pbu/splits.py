"""Grouped splits by chemical system (definitions.md §11) with a test-split guard.

calibration 40% / validation 20% / test 40% of chemical systems (seeded).
The test split can only be loaded after a `baseline_freeze` registry event; its first
access is itself logged (`test_split_first_access`).
"""
import json
import numpy as np
from . import ROOT
from . import registry

SPLIT_FILE = ROOT / "configs" / "splits_v6.json"
SEED = 20261216
FRACTIONS = {"calibration": 0.4, "validation": 0.2, "test": 0.4}


def make_splits(chemsys_list, seed=SEED):
    systems = sorted(set(chemsys_list))
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(systems))
    n = len(systems)
    n_cal = int(round(FRACTIONS["calibration"] * n))
    n_val = int(round(FRACTIONS["validation"] * n))
    assign = {}
    for rank, idx in enumerate(order):
        cs = systems[idx]
        assign[cs] = "calibration" if rank < n_cal else ("validation" if rank < n_cal + n_val else "test")
    return assign


def write_splits(chemsys_list):
    assign = make_splits(chemsys_list)
    SPLIT_FILE.parent.mkdir(parents=True, exist_ok=True)
    SPLIT_FILE.write_text(json.dumps({"seed": SEED, "fractions": FRACTIONS, "unit": "chemsys",
                                      "assignment": assign}, indent=0, sort_keys=True))
    return assign


def load_assignment():
    return json.loads(SPLIT_FILE.read_text())["assignment"]


class TestSplitLocked(RuntimeError):
    pass


def select(records, split):
    """Return records in `split`. Guards the test split (S6)."""
    if split == "test":
        if not registry.events("baseline_freeze"):
            raise TestSplitLocked("Test split is locked until a baseline_freeze registry event exists.")
        if not registry.events("test_split_first_access"):
            registry.log("test_split_first_access", split_id="test")
    assign = load_assignment()
    return [r for r in records if assign[r.chemsys] == split]
