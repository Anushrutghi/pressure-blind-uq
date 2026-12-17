# %% [markdown]
# # Stage 0 — Kaggle T4 compute benchmark (Gate 4)
#
# **Purpose:** measure what a single T4 can do before fixing dataset sizes.
# This is NOT a scientific experiment. Structures are synthetic (ASE prototypes, isotropically
# scaled) and no DFT labels are used.
#
# Measures:
# 1. model load time, inference time per 1k structures (GPU), peak GPU memory vs. atom count
# 2. CPU fallback speed
# 3. stress-sign unit test (definitions.md §8): compressed cells must give P > 0, and P must
#    increase as volume decreases
# 4. head-retraining cost for K = 5 seeds on frozen descriptors (V^seed feasibility)
# 5. descriptor storage per atom
#
# **Kaggle settings:** Accelerator = GPU T4 x1 (or x2), Internet = ON (needed for pip and
# the model download).
# **Output:** `/kaggle/working/stage0_benchmark.json`. Paste its contents into
# `audit/compute_benchmark.md`.

# %%
import subprocess, sys, os
if os.path.isdir("/kaggle/working"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "mace-torch"], check=False)

# %%
import json, time, platform, os
import numpy as np
import torch
from ase.build import bulk

OUT = os.environ.get("BENCH_OUT") or ("/kaggle/working/stage0_benchmark.json" if os.path.isdir("/kaggle/working") else "stage0_benchmark.json")
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
rng = np.random.default_rng(0)
results = {
    "hardware": {
        "device": DEVICE,
        "gpu": torch.cuda.get_device_name(0) if DEVICE == "cuda" else None,
        "n_gpus": torch.cuda.device_count(),
        "python": platform.python_version(),
        "torch": torch.__version__,
    },
    "errors": [],
}

# %% [markdown]
# ## 1. Synthetic structure set (500 structures, varied size and compression)

# %%
def prototypes():
    elems = ["Al", "Cu", "Si", "Fe", "Mg", "Ti", "Ni", "C", "Na", "K", "W", "Mo",
             "Ag", "Au", "Pt", "Pd", "Ge", "Li", "Ca", "V", "Cr", "Nb", "Ta", "Zr"]
    out = []
    for e in elems:
        try:
            out.append((e, bulk(e)))
        except Exception as ex:
            results["errors"].append(f"bulk({e}): {ex}")
    binaries = [
        ("NaCl", "rocksalt", dict(a=5.64)), ("MgO", "rocksalt", dict(a=4.21)),
        ("KCl", "rocksalt", dict(a=6.29)), ("LiF", "rocksalt", dict(a=4.03)),
        ("GaAs", "zincblende", dict(a=5.65)), ("ZnS", "zincblende", dict(a=5.41)),
        ("ZnO", "wurtzite", dict(a=3.25, c=5.21)), ("GaN", "wurtzite", dict(a=3.19, c=5.19)),
    ]
    for name, cs, kw in binaries:
        try:
            out.append((name, bulk(name, cs, **kw)))
        except Exception as ex:
            results["errors"].append(f"bulk({name}): {ex}")
    return out

PROTOS = prototypes()

def make_set(n=500):
    structs = []
    for _ in range(n):
        name, base = PROTOS[rng.integers(len(PROTOS))]
        rep = tuple(int(x) for x in rng.integers(1, 4, size=3))
        a = base.repeat(rep)
        vscale = rng.uniform(0.6, 1.0)  # V/V0
        a.set_cell(a.cell * vscale ** (1 / 3), scale_atoms=True)
        a.rattle(stdev=0.01, seed=int(rng.integers(1e9)))
        a.info["proto"], a.info["vscale"] = name, vscale
        structs.append(a)
    return structs

STRUCTS = make_set(int(os.environ.get("N_STRUCTS", 500)))
results["set"] = {"n": len(STRUCTS),
                  "atoms_min": int(min(len(a) for a in STRUCTS)),
                  "atoms_max": int(max(len(a) for a in STRUCTS)),
                  "atoms_mean": float(np.mean([len(a) for a in STRUCTS]))}
print(results["set"])

# %% [markdown]
# ## 2. Model load and GPU inference

# %%
from mace.calculators import mace_mp

t0 = time.perf_counter()
calc = mace_mp(model="medium", device=DEVICE, default_dtype="float32")
results["load_time_s"] = time.perf_counter() - t0

def run(calc, structs, device):
    times, natoms, mems = [], [], []
    for a in structs:
        a = a.copy(); a.calc = calc
        if device == "cuda":
            torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize()
        t = time.perf_counter()
        a.get_potential_energy(); a.get_forces(); a.get_stress()
        if device == "cuda":
            torch.cuda.synchronize()
            mems.append(torch.cuda.max_memory_allocated() / 2**20)
        times.append(time.perf_counter() - t); natoms.append(len(a))
    return np.array(times), np.array(natoms), np.array(mems)

run(calc, STRUCTS[:5], DEVICE)  # warm-up
t, n, m = run(calc, STRUCTS, DEVICE)
results["gpu_inference"] = {
    "s_per_1k_structures": float(t.mean() * 1000),
    "ms_per_atom": float((t / n).mean() * 1000),
    "peak_mem_MB_max": float(m.max()) if len(m) else None,
    "peak_mem_MB_by_natoms": ({int(k): float(m[n == k].max()) for k in np.unique(n)[::4]}
                              if len(m) else None),
}
print(results["gpu_inference"])

# %% [markdown]
# ## 3. CPU fallback (20 structures)

# %%
try:
    calc_cpu = mace_mp(model="medium", device="cpu", default_dtype="float32")
    tc, nc, _ = run(calc_cpu, STRUCTS[:20], "cpu")
    results["cpu_inference"] = {"s_per_1k_structures": float(tc.mean() * 1000),
                                "ms_per_atom": float((tc / nc).mean() * 1000)}
except Exception as ex:
    results["errors"].append(f"cpu: {ex}")
print(results.get("cpu_inference"))

# %% [markdown]
# ## 4. Stress-sign unit test (definitions.md §8)
# For each prototype, scan V/V0 = 1.05 → 0.85. Pass if P(0.85 V0) > 0 and P increases
# monotonically as volume decreases. ASE convention: P = −Tr(σ)/3.

# %%
def pressure_GPa(a):
    s = a.get_stress(voigt=False)        # eV/Å^3, ASE convention (tension positive)
    return float(-np.trace(s) / 3 * 160.21766208)

sign_rows = []
for name, base in PROTOS:
    ps = []
    for vs in [1.05, 1.0, 0.95, 0.90, 0.85]:
        a = base.repeat((2, 2, 2)); a.set_cell(a.cell * vs ** (1 / 3), scale_atoms=True)
        a.calc = calc; ps.append(pressure_GPa(a))
    mono = all(ps[i] < ps[i + 1] for i in range(len(ps) - 1))
    sign_rows.append({"proto": name, "P_GPa": [round(p, 2) for p in ps],
                      "monotonic": mono, "P_compressed_positive": ps[-1] > 0})
results["stress_sign_test"] = {
    "pass_fraction": float(np.mean([r["monotonic"] and r["P_compressed_positive"] for r in sign_rows])),
    "rows": sign_rows,
}
print("stress-sign pass fraction:", results["stress_sign_test"]["pass_fraction"])
for r in sign_rows:
    if not (r["monotonic"] and r["P_compressed_positive"]):
        print("  FAIL", r)

# %% [markdown]
# ## 5. Head-retraining cost (V^seed feasibility) and descriptor storage
# Frozen MACE invariant descriptors → per-structure mean → K = 5 small MLP heads.
# The target is the model's own energy, used ONLY for timing (no scientific meaning).

# %%
try:
    t0 = time.perf_counter()
    D, Y = [], []
    for a in STRUCTS:
        a = a.copy(); a.calc = calc
        d = calc.get_descriptors(a, invariants_only=True)
        D.append(d.mean(axis=0)); Y.append(a.get_potential_energy() / len(a))
    desc_time = time.perf_counter() - t0
    D = torch.tensor(np.array(D), dtype=torch.float32, device=DEVICE)
    Y = torch.tensor(np.array(Y), dtype=torch.float32, device=DEVICE)[:, None]
    head_times = []
    for seed in range(5):
        torch.manual_seed(seed)
        head = torch.nn.Sequential(torch.nn.Linear(D.shape[1], 64), torch.nn.SiLU(),
                                   torch.nn.Linear(64, 1)).to(DEVICE)
        opt = torch.optim.Adam(head.parameters(), 1e-3)
        t = time.perf_counter()
        for _ in range(2000):
            opt.zero_grad(); loss = ((head(D) - Y) ** 2).mean(); loss.backward(); opt.step()
        if DEVICE == "cuda":
            torch.cuda.synchronize()
        head_times.append(time.perf_counter() - t)
    natoms_total = sum(len(a) for a in STRUCTS)
    results["head_retraining"] = {
        "descriptor_dim": int(D.shape[1]),
        "descriptor_extract_s_per_1k_structures": desc_time / len(STRUCTS) * 1000,
        "head_train_s_each_2000_steps": float(np.mean(head_times)),
        "K": 5,
        "per_atom_descriptor_bytes_float32": int(D.shape[1] * 4),
        "storage_MB_per_1M_atoms": D.shape[1] * 4 * 1e6 / 2**20,
        "natoms_in_set": natoms_total,
    }
except Exception as ex:
    results["errors"].append(f"head_retraining: {ex}")
print(results.get("head_retraining"))

# %% [markdown]
# ## 6. Extrapolation and save

# %%
gi = results["gpu_inference"]
results["extrapolation"] = {
    "gpu_hours_100k_structures_one_model": gi["s_per_1k_structures"] * 100 / 3600,
    "gpu_hours_100k_x6_models_assuming_similar_cost": gi["s_per_1k_structures"] * 100 * 6 / 3600,
    "note": "Synthetic cells average ~{:.0f} atoms; rescale by ms_per_atom for the real dataset's size distribution. Other models (ORB, MatterSim, SevenNet) must be benchmarked separately before final sizing.".format(results["set"]["atoms_mean"]),
}
results["registry_line"] = {
    "event": "stage0_t4_benchmark", "model": "mace_mp medium",
    "status": "ok" if not results["errors"] else "partial", "timestamp": time.time(),
}
with open(OUT, "w") as f:
    json.dump(results, f, indent=2)
print(json.dumps({k: v for k, v in results.items() if k != "stress_sign_test"}, indent=2))
print("saved:", OUT)
