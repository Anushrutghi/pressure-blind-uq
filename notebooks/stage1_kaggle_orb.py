# %% [markdown]
# # Stage 1 pilot — ORB-v3 (conservative-inf-omat) single points on the CALIBRATION split
#
# Self-contained Kaggle script (GPU T4, Internet ON). It:
# 1. downloads the Alexandria pressure benchmark (CC-BY-4.0),
# 2. rebuilds the frozen chemsys split (seed 20261216) and VERIFIES its hash against protocol v6,
# 3. runs ORB-v3 on calibration-split structures only (test split never touched),
# 4. writes /kaggle/working/orb_v3_conservative_inf_omat__calibration.parquet (same columns as
#    pbu.run_singlepoints, incl. status/error; failures are KEPT, never dropped) and
#    orb_v3_run_meta.json (GPU, memory, runtime, sessions, failures). Re-running resumes.
#    Copy both to results/singlepoints/ locally.

# %%
import subprocess, sys, os
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "orb-models", "pymatgen", "pyarrow"], check=False)

# %%
import bz2, json, hashlib, time, urllib.request
import numpy as np, pandas as pd, torch
from ase import Atoms
from ase.data import atomic_numbers

EXPECTED_SPLIT_SHA = "340d001c07af77a92f25e7965dc6abcc450745d09ed27b4f6a9ca2b3b083dffc"
SEED, FRACS = 20261216, (0.4, 0.2, 0.4)
P_LIST = (0, 25, 50, 75, 100, 125, 150)
GPA = 1 / 160.21766208
WORK = "/kaggle/working" if os.path.isdir("/kaggle/working") else "."
BASE = "https://alexandria.icams.rub.de/data/pbe/benchmarks/pressure"

# %%
entries = {}
for p in P_LIST:
    fn = f"{WORK}/P{p:03d}.json.bz2"
    if not os.path.exists(fn):
        urllib.request.urlretrieve(f"{BASE}/P{p:03d}.json.bz2", fn)
    with bz2.open(fn, "rt") as fh:
        entries[p] = json.load(fh)["entries"]

# %% Rebuild and verify the frozen split
systems = sorted({"-".join(sorted(e["data"]["elements"])) for p in P_LIST for e in entries[p]})
order = np.random.default_rng(SEED).permutation(len(systems))
n = len(systems); n_cal = int(round(FRACS[0] * n)); n_val = int(round(FRACS[1] * n))
assign = {}
for rank, idx in enumerate(order):
    assign[systems[idx]] = "calibration" if rank < n_cal else ("validation" if rank < n_cal + n_val else "test")
sha = hashlib.sha256(json.dumps(assign, sort_keys=True).encode()).hexdigest()
assert sha == EXPECTED_SPLIT_SHA, f"split mismatch {sha}"
print("split verified:", sha[:12])

# %% Model
from orb_models.forcefield import pretrained
from orb_models.forcefield.calculator import ORBCalculator
device = "cuda" if torch.cuda.is_available() else "cpu"
orbff = pretrained.orb_v3_conservative_inf_omat(device=device, precision="float32-highest")
calc = ORBCalculator(orbff, device=device)

# %% Run (calibration split only)
def voigt_to_matrix(v):
    xx, yy, zz, yz, xz, xy = v
    return np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])

def dev(s):
    return s + (-np.trace(s) / 3) * np.eye(3)

out = f"{WORK}/orb_v3_conservative_inf_omat__calibration.parquet"
meta_path = f"{WORK}/orb_v3_run_meta.json"
# --- compute logging (limitations_log: compute logging) ---------------------------------
meta = {"model": "orb_v3_conservative_inf_omat", "split_sha": sha,
        "device": device,
        "gpu_name": torch.cuda.get_device_name(0) if device == "cuda" else None,
        "gpu_count": torch.cuda.device_count(),
        "gpu_mem_total_MB": (torch.cuda.get_device_properties(0).total_memory / 2**20) if device == "cuda" else None,
        "torch": torch.__version__,
        "orb_models_version": getattr(__import__("orb_models"), "__version__", "?"),
        "kaggle_session_limit_note": "Kaggle GPU sessions: ~12 h max per session, ~30 GPU-h/week quota (check your account page)",
        "sessions": []}
if os.path.exists(meta_path):
    old = json.load(open(meta_path)); meta["sessions"] = old.get("sessions", [])
session = {"start": time.strftime("%Y-%m-%dT%H:%M:%S"), "n_new": 0, "n_failed_new": 0, "interrupted": True}
meta["sessions"].append(session)
json.dump(meta, open(meta_path, "w"), indent=2)

done = set(pd.read_parquet(out)["uid"]) if os.path.exists(out) else set()   # resume after a killed session
rows, t0 = [], time.time()
if device == "cuda":
    torch.cuda.reset_peak_memory_stats()
for p in P_LIST:
    for e in entries[p]:
        d = e["data"]; cs = "-".join(sorted(d["elements"]))
        if assign[cs] != "calibration":
            continue
        uid = f"{d['mat_id']}@P{p:03d}"
        if uid in done:
            continue
        st = e["structure"]
        cell = np.array(st["lattice"]["matrix"]); pos = np.array([s["xyz"] for s in st["sites"]])
        Z = [atomic_numbers[s["species"][0]["element"]] for s in st["sites"]]
        Fd = np.array([s["properties"]["forces"] for s in st["sites"]])
        V = abs(np.linalg.det(cell)); nat = len(Z)
        Ed = float(d["energy_total"]) - p * GPA * V
        Sd = -(np.array(d["stress"]) / 10.0) * GPA
        base = dict(uid=uid, mat_id=d["mat_id"], chemsys=cs, p=float(p), natoms=nat, E_dft=Ed,
                    P_dft=float(-np.trace(Sd) / 3 / GPA), vol_pa=V / nat)
        t = time.perf_counter()
        try:
            a = Atoms(numbers=Z, positions=pos, cell=cell, pbc=True); a.calc = calc
            E = a.get_potential_energy(); F = a.get_forces(); S = voigt_to_matrix(a.get_stress())
            if not (np.isfinite(E) and np.all(np.isfinite(F)) and np.all(np.isfinite(S))):
                raise FloatingPointError("non-finite model output")
            dF = F - Fd
            rows.append(dict(base, status="ok", error=None, E_pred=E, dE_pa=(E - Ed) / nat,
                             F_rmse=float(np.sqrt((dF ** 2).mean())), F_maxerr=float(np.linalg.norm(dF, axis=1).max()),
                             P_pred=float(-np.trace(S) / 3 / GPA),
                             dSdev_F=float(np.linalg.norm(dev(S) - dev(Sd)) / GPA), dS_F=float(np.linalg.norm(S - Sd) / GPA),
                             t_s=time.perf_counter() - t))
        except Exception as ex:          # never drop a structure silently
            rows.append(dict(base, status="failed", error=f"{type(ex).__name__}: {ex}"[:300], E_pred=np.nan,
                             dE_pa=np.nan, F_rmse=np.nan, F_maxerr=np.nan, P_pred=np.nan, dSdev_F=np.nan,
                             dS_F=np.nan, t_s=time.perf_counter() - t))
            session["n_failed_new"] += 1
            if device == "cuda":
                torch.cuda.empty_cache()
    if rows:
        df = pd.DataFrame(rows)
        if os.path.exists(out):
            df = pd.concat([pd.read_parquet(out), df], ignore_index=True)
        df.to_parquet(out, index=False)
        session["n_new"] += len(rows); rows = []
    session.update(last_pressure_done=p, elapsed_s=time.time() - t0,
                   gpu_mem_peak_MB=(torch.cuda.max_memory_allocated() / 2**20) if device == "cuda" else None)
    json.dump(meta, open(meta_path, "w"), indent=2)
    print(f"P={p} done, session rows {session['n_new']}, failed {session['n_failed_new']}, {time.time()-t0:.0f}s", flush=True)

session["interrupted"] = False
session["end"] = time.strftime("%Y-%m-%dT%H:%M:%S")
df = pd.read_parquet(out)
meta["n_total"] = len(df); meta["n_failed_total"] = int((df["status"] == "failed").sum())
meta["failed_by_pressure"] = df[df["status"] == "failed"].groupby("p").size().to_dict()
json.dump(meta, open(meta_path, "w"), indent=2, default=str)
print(json.dumps(meta, indent=2, default=str))
print("Download BOTH files:", out, meta_path)
