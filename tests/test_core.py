"""Unit tests required by the protocol (plan Verification section)."""
import numpy as np
import pytest
from ase import Atoms

from pbu import stats, units, signal


# --- §3 decomposition identity -------------------------------------------------
def test_decomposition_sums_to_mse():
    rng = np.random.default_rng(0)
    r = rng.normal(0.3, 1.0, size=(5, 400)) + rng.normal(0, 2.0, size=(1, 400))
    d = stats.decomposition(r)
    assert abs(d["bias2"] + d["struct_systematic"] + d["variant_var"] - d["mse"]) <= 1e-10 * d["mse"]


def test_decomposition_detects_hidden_errors_with_zero_mean():
    r = np.array([[1.0, -1.0, 1.0, -1.0]] * 3)   # mean 0, large errors, no variant spread
    d = stats.decomposition(r)
    assert d["bias2"] == 0 and d["variant_var"] == 0 and d["struct_systematic"] == pytest.approx(1.0)


def test_shared_fraction_extremes():
    rng = np.random.default_rng(1)
    c = rng.normal(size=1000)
    assert stats.shared_fraction(np.vstack([c, c, c])) == pytest.approx(1.0)
    indep = rng.normal(size=(3, 20000))
    assert stats.shared_fraction(indep) == pytest.approx(1 / 3, abs=0.03)


def test_holm():
    assert stats.holm([0.01, 0.04, 0.03, 0.2]) == [True, False, False, False]
    assert stats.holm([0.001, 0.01, 0.02]) == [True, True, True]


# --- §8 stress convention ------------------------------------------------------
def test_vasp_to_ase_sign_and_pressure():
    s_vasp = np.diag([503.4, 503.4, 503.4])          # kB, compression positive (from data)
    s_ase = units.vasp_kbar_to_ase(s_vasp)
    assert np.all(np.diag(s_ase) < 0)                # ASE: compression negative
    assert units.pressure_gpa_from_ase(s_ase) == pytest.approx(50.34, abs=1e-6)


def test_deviatoric_is_traceless():
    s = units.vasp_kbar_to_ase([[500, 10, 0], [10, 480, 5], [0, 5, 520]])
    assert abs(np.trace(units.deviatoric(s))) < 1e-14


# --- §6 δ on hand-built dimers -----------------------------------------------
def _dimer(d, z=14):
    return Atoms(numbers=[z, z], positions=[[0, 0, 0], [d, 0, 0]], cell=[20, 20, 20], pbc=True)


def test_delta_zero_above_reference_and_positive_below():
    q_ref = {(14, 14): (2.30, 1000)}
    _, dmax, _, fb = signal.delta(_dimer(2.50), q_ref)
    assert dmax == 0.0 and not fb
    _, dmax, _, _ = signal.delta(_dimer(2.07), q_ref)
    assert dmax == pytest.approx(1 - 2.07 / 2.30)


def test_delta_fallback_uses_covalent_radii():
    from ase.data import covalent_radii
    q = 0.9 * 2 * covalent_radii[14]
    _, dmax, _, fb = signal.delta(_dimer(0.8 * q), {})
    assert fb and dmax == pytest.approx(0.2)


# --- data: real-file checks (skipped if data absent) ----------------------------
def _records(p):
    from pbu.data import RAW, load_records
    if not (RAW / "P000.json.bz2").exists():
        pytest.skip("raw data not downloaded")
    return load_records(pressures=(p,))


def test_real_stress_matches_target_pressure():
    for p in (0, 150):
        recs = _records(p)[:500]
        ps = np.array([units.pressure_gpa_from_ase(r.S_dft) for r in recs])
        assert np.median(np.abs(ps - p)) < 1.5


def test_enthalpy_equals_energy_at_zero_pressure():
    for r in _records(0)[:200]:
        assert r.E_dft == pytest.approx(r.H_dft)
