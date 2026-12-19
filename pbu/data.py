"""Loading the Alexandria high-pressure benchmark into protocol records.

Each record = one relaxed structure at one target pressure, with:
  E_dft  = H - P_target * V   (enthalpy in the files; VASP PSTRESS enthalpy uses the target P)
  F_dft  per-atom forces (eV/Å)
  S_dft  stress, ASE convention (eV/Å^3)
Grouping keys: mat_id (material group) and chemsys (split unit).
"""
import bz2, json, pickle
from dataclasses import dataclass, field
import numpy as np

from . import ROOT
from .units import vasp_kbar_to_ase, EV_A3_PER_GPA

RAW = ROOT / "data" / "raw" / "alex_pressure"
CACHE = ROOT / "data" / "processed" / "alex_pressure_records.pkl"
PRESSURES_GPA = (0, 25, 50, 75, 100, 125, 150)


@dataclass
class Record:
    uid: str                 # f"{mat_id}@P{p:03d}"
    mat_id: str
    chemsys: str
    formula: str
    prototype_id: str
    spg: int
    p_target_gpa: float
    numbers: np.ndarray      # (n,)
    positions: np.ndarray    # (n,3) Å
    cell: np.ndarray         # (3,3) Å
    E_dft: float             # eV (total, not per atom)
    H_dft: float             # eV
    F_dft: np.ndarray        # (n,3) eV/Å
    S_dft: np.ndarray        # (3,3) eV/Å^3, ASE convention
    source: str = "alexandria_pbe_pressure"
    extra: dict = field(default_factory=dict)

    @property
    def natoms(self):
        return len(self.numbers)

    @property
    def volume(self):
        return float(abs(np.linalg.det(self.cell)))

    def to_atoms(self):
        from ase import Atoms
        return Atoms(numbers=self.numbers, positions=self.positions, cell=self.cell, pbc=True)


def _parse_entry(e, p):
    from pymatgen.core import Element
    d = e["data"]
    st = e["structure"]
    cell = np.array(st["lattice"]["matrix"], dtype=float)
    pos = np.array([s["xyz"] for s in st["sites"]], dtype=float)
    nums = np.array([Element(s["species"][0]["element"]).Z for s in st["sites"]], dtype=int)
    F = np.array([s["properties"]["forces"] for s in st["sites"]], dtype=float)
    H = float(d["energy_total"])
    V = abs(np.linalg.det(cell))
    E = H - (p * EV_A3_PER_GPA) * V
    return Record(
        uid=f"{d['mat_id']}@P{p:03d}", mat_id=d["mat_id"],
        chemsys="-".join(sorted(d["elements"])), formula=d["formula"],
        prototype_id=d.get("prototype_id"), spg=int(d.get("spg") or 0),
        p_target_gpa=float(p), numbers=nums, positions=pos, cell=cell,
        E_dft=E, H_dft=H, F_dft=F, S_dft=vasp_kbar_to_ase(d["stress"]),
    )


def load_records(pressures=PRESSURES_GPA, use_cache=True):
    if use_cache and CACHE.exists():
        recs = pickle.loads(CACHE.read_bytes())
        return [r for r in recs if r.p_target_gpa in pressures]
    recs = []
    for p in PRESSURES_GPA:
        with bz2.open(RAW / f"P{p:03d}.json.bz2", "rt") as fh:
            for e in json.load(fh)["entries"]:
                recs.append(_parse_entry(e, p))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_bytes(pickle.dumps(recs))
    return [r for r in recs if r.p_target_gpa in pressures]
