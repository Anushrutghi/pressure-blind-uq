# =====================================================================================
# MatterSim Kaggle run: FIXED VERSION (numpy breakage fix). Copy this whole file.
#
# IF YOUR KAGGLE SESSION ALREADY HAS MATTERSIM INSTALLED (it does, from the earlier attempts):
#   1. In a NEW cell, run once:
#        !pip install -q --force-reinstall --no-deps "numpy>=2.1,<2.3"
#        !pip install -q "setuptools<81"
#   2. Run -> Restart (restart the kernel; NOT factory reset)
#   3. Delete that cell, paste THIS file into one cell, then Run All.
# IN A FRESH SESSION: just Run All. It installs, stops with "RESTART THE KERNEL";
#   restart, then Run All again.
# =====================================================================================

# Stage 1 pilot: MatterSim v1 5M, TEST split only. Protocol v6.
# Run on Kaggle (GPU T4, Internet ON). Same structure as stage1_kaggle_orb_EXECUTED.py.
# Outputs (download BOTH): mattersim_v1_5m__test.parquet, mattersim_v1_5m_run_meta_test.json
# Energies, forces and stress only (no uncertainty outputs; none are pre-registered for MatterSim here).


# %% TEST-SPLIT LOCK: Claude fills this in ONLY after the baseline freeze (registry event baseline_freeze).
FREEZE_SHA256 = "2f6cc31b5086d91c04c98027f582408d7884a8436afce4f7e8c49af379056556"
assert FREEZE_SHA256 != "FILL_AFTER_FREEZE" and len(FREEZE_SHA256) == 64, (
    "TEST SPLIT LOCKED: the baseline freeze has not happened. Do not run this script yet.")

# %% 0. Install (Kaggle only). Skipped if mattersim is already installed: reinstalling upgrades numpy
#      mid-session and leaves a broken mixed numpy ("_blas_supports_fpe" AttributeError).
#      numpy is held at <2.3 (what Kaggle's numba/scipy expect) and force-reinstalled once to repair mixed files.
#      AFTER THE FIRST INSTALL: restart the kernel (Run -> Restart), then Run All again.
import subprocess, sys, os, importlib.util
if os.path.isdir("/kaggle/working") and importlib.util.find_spec("mattersim") is None:
    pin = "numpy>=2.1,<2.3"
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "mattersim", "setuptools<81", pin], check=False)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--force-reinstall", "--no-deps", pin], check=False)
    raise SystemExit("Installed mattersim. NOW RESTART THE KERNEL (Run -> Restart), then Run All again.")

# %% 1. Imports and environment
import bz2, json, hashlib, time, urllib.request, platform, traceback
import numpy as np, pandas as pd, torch
from ase import Atoms
from ase.data import atomic_numbers

assert torch.cuda.is_available(), "CUDA GPU is required (Settings -> Accelerator -> GPU T4)."
device = "cuda"
print("Python:", sys.version); print("PyTorch:", torch.__version__)
print("GPU:", torch.cuda.get_device_name(0), "x", torch.cuda.device_count())

# %% 2. Frozen protocol configuration
EXPECTED_SPLIT_SHA = "340d001c07af77a92f25e7965dc6abcc450745d09ed27b4f6a9ca2b3b083dffc"
SEED = 20261216
FRACS = (0.4, 0.2, 0.4)
P_LIST = (0, 25, 50, 75, 100, 125, 150)
GPA = 1 / 160.21766208
MODEL = "mattersim_v1_5m"
CKPT = "MatterSim-v1.0.0-5M.pth"
WORK = "/kaggle/working" if os.path.isdir("/kaggle/working") else "."
BASE = "https://alexandria.icams.rub.de/data/pbe/benchmarks/pressure"
OUT = os.path.join(WORK, f"{MODEL}__test.parquet")
META_PATH = os.path.join(WORK, f"{MODEL}_run_meta_test.json")

# %% 3. Download benchmark data
entries = {}
for p in P_LIST:
    fn = os.path.join(WORK, f"P{p:03d}.json.bz2")
    if not os.path.exists(fn):
        print(f"Downloading P{p:03d} ..."); urllib.request.urlretrieve(f"{BASE}/P{p:03d}.json.bz2", fn)
    with bz2.open(fn, "rt") as fh:
        entries[p] = json.load(fh)["entries"]
    print(f"P={p} GPa: {len(entries[p])} structures")

# %% 4. Rebuild and verify frozen split
systems = sorted({"-".join(sorted(e["data"]["elements"])) for p in P_LIST for e in entries[p]})
order = np.random.default_rng(SEED).permutation(len(systems))
n = len(systems); n_cal = int(round(FRACS[0] * n)); n_val = int(round(FRACS[1] * n))
assign = {}
for rank, idx in enumerate(order):
    assign[systems[idx]] = "calibration" if rank < n_cal else ("validation" if rank < n_cal + n_val else "test")
sha = hashlib.sha256(json.dumps(assign, sort_keys=True).encode()).hexdigest()
assert sha == EXPECTED_SPLIT_SHA, f"FROZEN SPLIT MISMATCH: {sha}"
print("Frozen split verified:", sha)

# %% 5. Load MatterSim
from mattersim.forcefield import MatterSimCalculator
import mattersim
calc = MatterSimCalculator(load_path=CKPT, device=device)
print("MatterSim loaded:", CKPT, "mattersim", getattr(mattersim, "__version__", "unknown"))

# %% 6. Stress-sign check (protocol unit test): a cell compressed 5% must give P > 0
from ase.build import bulk
si = bulk("Si", "diamond", a=5.43 * 0.95); si.calc = calc
s = si.get_stress()  # Voigt, ASE convention (tension-positive)
P_si = -(s[0] + s[1] + s[2]) / 3 / GPA
print(f"Stress-sign check: Si compressed 5% -> P = {P_si:.2f} GPa")
assert P_si > 0, "STRESS SIGN CONVENTION VIOLATED: compressed cell must give P > 0"

# %% 7. Helpers
def voigt_to_matrix(v):
    xx, yy, zz, yz, xz, xy = v
    return np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])

def dev(s):
    return s - np.trace(s) / 3 * np.eye(3)

# %% 8. Metadata and session logging
meta = {"model": MODEL, "checkpoint": CKPT, "mattersim_version": getattr(mattersim, "__version__", "unknown"),
        "split_sha": sha, "seed": SEED, "fractions": FRACS, "pressures_gpa": list(P_LIST), "device": device,
        "gpu_name": torch.cuda.get_device_name(0), "gpu_count": torch.cuda.device_count(),
        "gpu_mem_total_MB": torch.cuda.get_device_properties(0).total_memory / 2**20,
        "torch": torch.__version__, "python": sys.version, "stress_sign_check_P_GPa": float(P_si), "sessions": []}
if os.path.exists(META_PATH):
    old = json.load(open(META_PATH))
    assert old.get("split_sha") == sha, "Existing metadata has a different split hash."
    meta["sessions"] = old.get("sessions", [])
session = {"start": time.strftime("%Y-%m-%dT%H:%M:%S"), "n_new": 0, "n_failed_new": 0, "interrupted": True}
meta["sessions"].append(session)
json.dump(meta, open(META_PATH, "w"), indent=2)

# %% 9. Resume support
done = set(pd.read_parquet(OUT)["uid"]) if os.path.exists(OUT) else set()
print("Existing structures:", len(done))
rows, t0 = [], time.time()
torch.cuda.reset_peak_memory_stats()

# %% 10. Test-only inference (failures are KEPT as rows, never dropped)
for p in P_LIST:
    for e in entries[p]:
        d = e["data"]; cs = "-".join(sorted(d["elements"]))
        if assign[cs] != "test":
            continue
        uid = f"{d['mat_id']}@P{p:03d}"
        if uid in done:
            continue
        st = e["structure"]
        cell = np.array(st["lattice"]["matrix"], dtype=float)
        pos = np.array([s["xyz"] for s in st["sites"]], dtype=float)
        Z = [atomic_numbers[s["species"][0]["element"]] for s in st["sites"]]
        Fd = np.array([s["properties"]["forces"] for s in st["sites"]], dtype=float)
        V = abs(np.linalg.det(cell)); nat = len(Z)
        Ed = float(d["energy_total"]) - p * GPA * V
        Sd = -(np.array(d["stress"]) / 10.0) * GPA
        base = dict(uid=uid, mat_id=d["mat_id"], chemsys=cs, p=float(p), natoms=nat, E_dft=Ed,
                    P_dft=float(-np.trace(Sd) / 3 / GPA), vol_pa=V / nat)
        t = time.perf_counter()
        try:
            atoms = Atoms(numbers=Z, positions=pos, cell=cell, pbc=True); atoms.calc = calc
            E = atoms.get_potential_energy(); F = atoms.get_forces(); S = voigt_to_matrix(atoms.get_stress())
            if not (np.isfinite(E) and np.isfinite(F).all() and np.isfinite(S).all()):
                raise FloatingPointError("Non-finite model output.")
            dF = F - Fd
            rows.append(dict(base, status="ok", error=None, E_pred=float(E), dE_pa=float((E - Ed) / nat),
                             F_rmse=float(np.sqrt((dF ** 2).mean())), F_maxerr=float(np.linalg.norm(dF, axis=1).max()),
                             P_pred=float(-np.trace(S) / 3 / GPA),
                             dSdev_F=float(np.linalg.norm(dev(S) - dev(Sd)) / GPA),
                             dS_F=float(np.linalg.norm(S - Sd) / GPA), t_s=float(time.perf_counter() - t)))
        except Exception as ex:
            rows.append(dict(base, status="failed", error=f"{type(ex).__name__}: {ex}"[:300], E_pred=np.nan,
                             dE_pa=np.nan, F_rmse=np.nan, F_maxerr=np.nan, P_pred=np.nan, dSdev_F=np.nan,
                             dS_F=np.nan, t_s=float(time.perf_counter() - t)))
            session["n_failed_new"] += 1
            torch.cuda.empty_cache()
    # checkpoint after every pressure
    if rows:
        new_df = pd.DataFrame(rows)
        if os.path.exists(OUT):
            new_df = pd.concat([pd.read_parquet(OUT), new_df], ignore_index=True)
        new_df.to_parquet(OUT, index=False)
        session["n_new"] += len(rows); rows = []
    session.update(last_pressure_done=p, elapsed_s=time.time() - t0,
                   gpu_mem_peak_MB=torch.cuda.max_memory_allocated() / 2**20)
    json.dump(meta, open(META_PATH, "w"), indent=2)
    print(f"P={p} GPa done | new {session['n_new']} | failed {session['n_failed_new']} | {time.time()-t0:.0f}s", flush=True)

# %% 11. Final metadata
session.update(interrupted=False, end=time.strftime("%Y-%m-%dT%H:%M:%S"), elapsed_total_s=time.time() - t0)
df = pd.read_parquet(OUT)
meta.update(n_total=len(df), n_success_total=int((df.status == "ok").sum()),
            n_failed_total=int((df.status == "failed").sum()),
            failed_by_pressure=df[df.status == "failed"].groupby("p").size().to_dict(),
            rows_by_pressure=df.groupby("p").size().to_dict(), output_file=OUT)
json.dump(meta, open(META_PATH, "w"), indent=2, default=str)
print(json.dumps({k: v for k, v in meta.items() if k != "sessions"}, indent=2, default=str))
assert len(df) == 25480, f"Expected 25,480 test rows, got {len(df)} (rerun to resume)"
print("\nDONE. Download BOTH files from the Output panel:\n ", OUT, "\n ", META_PATH)
