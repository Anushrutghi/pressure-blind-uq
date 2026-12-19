"""Timing only, on CALIBRATION structures. Prints no errors and uses no DFT label."""
import sys, time, pickle, numpy as np
from pathlib import Path
from pbu.splits import select
from pbu.data import load_records
recs = select(load_records(), "calibration"); rng = np.random.default_rng(0)
recs = [recs[i] for i in rng.choice(len(recs), 40, replace=False)]
name = sys.argv[1]
if name == "chgnet":
    from chgnet.model import CHGNet
    from pymatgen.io.ase import AseAtomsAdaptor as A
    m = CHGNet.load(use_device="cpu", verbose=False)
    f = lambda r: m.predict_structure(A.get_structure(r.to_atoms()), return_atom_feas=True)
else:
    from mace.calculators import MACECalculator
    c = MACECalculator(model_paths=str(Path.home()/".cache/mace"/name), device="cpu", default_dtype="float32")
    def f(r):
        a = r.to_atoms(); a.calc = c; a.get_potential_energy(); a.get_forces(); c.get_descriptors(a, invariants_only=True)
f(recs[0]); t = time.time(); ts = []
for r in recs:
    s = time.time(); f(r); ts.append(time.time()-s)
print(name, "median %.3f mean %.3f s/structure" % (np.median(ts), np.mean(ts)))
