"""Unit and sign conventions (definitions.md §8).

Internal convention = ASE: stress in eV/Å^3, tension positive, so P = -Tr(σ)/3.
VASP (Alexandria files): stress in kB, compression positive.
"""
import numpy as np

EV_A3_PER_GPA = 1.0 / 160.21766208          # 1 GPa in eV/Å^3
KBAR_PER_GPA = 10.0


def vasp_kbar_to_ase(stress_kbar):
    """VASP stress (kB, compression positive) -> ASE stress (eV/Å^3, tension positive)."""
    s = np.asarray(stress_kbar, dtype=float)
    return -(s / KBAR_PER_GPA) * EV_A3_PER_GPA


def pressure_gpa_from_ase(stress_ase):
    """P in GPa from an ASE-convention 3x3 stress (or Voigt-6)."""
    s = np.asarray(stress_ase, dtype=float)
    if s.shape == (6,):
        tr = s[0] + s[1] + s[2]
    else:
        tr = np.trace(s)
    return float(-tr / 3.0 / EV_A3_PER_GPA)


def deviatoric(stress_ase):
    """σ_dev = σ + P·I (ASE convention; P in eV/Å^3)."""
    s = np.asarray(stress_ase, dtype=float)
    p = -np.trace(s) / 3.0
    return s + p * np.eye(3)


def voigt_to_matrix(v):
    v = np.asarray(v, dtype=float)
    xx, yy, zz, yz, xz, xy = v
    return np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])
