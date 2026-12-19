# Stage 2: ORB-v3 on the TEST split (protocol v6). Derived from stage1_kaggle_orb_EXECUTED.py;
# only the split, output names and the row-count check differ. Run on Kaggle (GPU T4, Internet ON).
# Download BOTH outputs: orb_v3_conservative_inf_omat__test.parquet, orb_v3_run_meta_test.json


# %% TEST-SPLIT LOCK: Claude fills this in ONLY after the baseline freeze (registry event baseline_freeze).
FREEZE_SHA256 = "2f6cc31b5086d91c04c98027f582408d7884a8436afce4f7e8c49af379056556"
assert FREEZE_SHA256 != "FILL_AFTER_FREEZE" and len(FREEZE_SHA256) == 64, (
    "TEST SPLIT LOCKED: the baseline freeze has not happened. Do not run this script yet.")

# %% [markdown]
# Stage 1 Pilot: ORB-v3 Conservative Inf OMat
# TEST split only.
#
# Research: Pressure-Blind Uncertainty
# Protocol: v6
#
# Outputs:
# 1. orb_v3_conservative_inf_omat__test.parquet
# 2. orb_v3_run_meta_test.json
#
# Features:
# - Frozen chemical-system split verification
# - Test-only inference
# - Energy, forces, stress
# - ORB-v3 per-atom confidence head
# - Failure logging
# - Pressure-level checkpoints
# - Resume after interruption

# %% 1. Imports and environment

import sys
import os
import bz2
import json
import hashlib
import time
import urllib.request
import platform

import numpy as np
import pandas as pd
import torch

from ase import Atoms
from ase.data import atomic_numbers

from orb_models.forcefield import pretrained
from orb_models.forcefield.inference.calculator import ORBCalculator


assert torch.cuda.is_available(), "CUDA GPU is required."

device = "cuda"

print("Python:", sys.version)
print("PyTorch:", torch.__version__)
print("Platform:", platform.platform())
print("GPU:", torch.cuda.get_device_name(0))
print("GPU count:", torch.cuda.device_count())


# %% 2. Frozen protocol configuration

EXPECTED_SPLIT_SHA = (
    "340d001c07af77a92f25e7965dc6abcc"
    "450745d09ed27b4f6a9ca2b3b083dffc"
)

SEED = 20261216
FRACS = (0.4, 0.2, 0.4)

P_LIST = (0, 25, 50, 75, 100, 125, 150)

GPA = 1 / 160.21766208

WORK = (
    "/kaggle/working"
    if os.path.isdir("/kaggle/working")
    else "."
)

BASE = (
    "https://alexandria.icams.rub.de/"
    "data/pbe/benchmarks/pressure"
)

OUT = os.path.join(
    WORK,
    "orb_v3_conservative_inf_omat__test.parquet"
)

META_PATH = os.path.join(
    WORK,
    "orb_v3_run_meta_test.json"
)


# %% 3. Download benchmark data

entries = {}

for p in P_LIST:

    fn = os.path.join(WORK, f"P{p:03d}.json.bz2")

    if not os.path.exists(fn):
        print(f"Downloading pressure {p} GPa...")

        urllib.request.urlretrieve(
            f"{BASE}/P{p:03d}.json.bz2",
            fn
        )

    with bz2.open(fn, "rt") as fh:
        entries[p] = json.load(fh)["entries"]

    print(
        f"Pressure {p} GPa:",
        len(entries[p]),
        "structures"
    )


# %% 4. Rebuild and verify frozen split

systems = sorted({
    "-".join(sorted(e["data"]["elements"]))
    for p in P_LIST
    for e in entries[p]
})

order = np.random.default_rng(SEED).permutation(
    len(systems)
)

n = len(systems)

n_cal = int(round(FRACS[0] * n))
n_val = int(round(FRACS[1] * n))

assign = {}

for rank, idx in enumerate(order):

    system = systems[idx]

    if rank < n_cal:
        split = "calibration"

    elif rank < n_cal + n_val:
        split = "validation"

    else:
        split = "test"

    assign[system] = split


sha = hashlib.sha256(
    json.dumps(
        assign,
        sort_keys=True
    ).encode()
).hexdigest()

assert sha == EXPECTED_SPLIT_SHA, (
    f"FROZEN SPLIT MISMATCH: {sha}"
)

print("\nFrozen split verified:", sha)
print(
    "Calibration systems:",
    sum(v == "calibration" for v in assign.values())
)
print(
    "Validation systems:",
    sum(v == "validation" for v in assign.values())
)
print(
    "Test systems:",
    sum(v == "test" for v in assign.values())
)


# %% 5. Load pretrained ORB-v3 model

print("\nLoading ORB-v3...")

orbff, atoms_adapter = (
    pretrained.orb_v3_conservative_inf_omat(
        device=device,
        precision="float32-highest"
    )
)

calc = ORBCalculator(
    orbff,
    atoms_adapter=atoms_adapter,
    device=device
)

print("ORB-v3 loaded successfully.")


# %% 6. Helper functions

def voigt_to_matrix(v):

    xx, yy, zz, yz, xz, xy = v

    return np.array([
        [xx, xy, xz],
        [xy, yy, yz],
        [xz, yz, zz]
    ])


def dev(s):

    return (
        s
        + (-np.trace(s) / 3) * np.eye(3)
    )


def atomic_confidence(atoms_calculator, nat):

    """
    Extract ORB-v3's per-atom confidence head.

    Expected shape: (number_of_atoms, 50).

    Preserve the complete output for later analysis.
    """

    confidence = atoms_calculator.results.get(
        "confidence"
    )

    if confidence is None:
        raise RuntimeError(
            "ORB confidence output is missing."
        )

    confidence = np.asarray(confidence)

    if confidence.shape != (nat, 50):
        raise ValueError(
            f"Unexpected confidence shape: "
            f"{confidence.shape}"
        )

    if not np.isfinite(confidence).all():
        raise FloatingPointError(
            "Non-finite confidence output."
        )

    predicted_bins = np.argmax(
        confidence,
        axis=-1
    )

    return (
        confidence,
        predicted_bins
    )


# %% 7. Metadata and session logging

meta = {
    "model": "orb_v3_conservative_inf_omat",
    "orb_models_version": getattr(
        __import__("orb_models"),
        "__version__",
        "unknown"
    ),
    "split_sha": sha,
    "seed": SEED,
    "fractions": FRACS,
    "pressures_gpa": list(P_LIST),
    "device": device,
    "gpu_name": torch.cuda.get_device_name(0),
    "gpu_count": torch.cuda.device_count(),
    "gpu_mem_total_MB": (
        torch.cuda.get_device_properties(0).total_memory
        / 2**20
    ),
    "torch": torch.__version__,
    "python": sys.version,
    "precision": "float32-highest",
    "sessions": []
}

if os.path.exists(META_PATH):

    with open(META_PATH) as f:
        old = json.load(f)

    assert old.get("split_sha") == sha, (
        "Existing metadata has a different split hash."
    )

    meta["sessions"] = old.get("sessions", [])


session = {
    "start": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "n_new": 0,
    "n_failed_new": 0,
    "interrupted": True
}

meta["sessions"].append(session)

with open(META_PATH, "w") as f:
    json.dump(meta, f, indent=2)


# %% 8. Resume support

if os.path.exists(OUT):

    existing = pd.read_parquet(OUT)

    done = set(existing["uid"])

    print(
        "\nExisting structures:",
        len(done)
    )

else:

    done = set()

    print("\nStarting fresh inference.")


rows = []

t0 = time.time()

torch.cuda.reset_peak_memory_stats()


# %% 9. Run test-only inference

for p in P_LIST:

    print(f"\nStarting pressure: {p} GPa")

    for e in entries[p]:

        d = e["data"]

        cs = "-".join(
            sorted(d["elements"])
        )

        # Never evaluate calibration or validation systems.

        if assign[cs] != "test":
            continue

        uid = f"{d['mat_id']}@P{p:03d}"

        if uid in done:
            continue

        st = e["structure"]

        cell = np.array(
            st["lattice"]["matrix"],
            dtype=float
        )

        pos = np.array([
            s["xyz"]
            for s in st["sites"]
        ], dtype=float)

        Z = [
            atomic_numbers[
                s["species"][0]["element"]
            ]
            for s in st["sites"]
        ]

        Fd = np.array([
            s["properties"]["forces"]
            for s in st["sites"]
        ], dtype=float)

        V = abs(np.linalg.det(cell))

        nat = len(Z)

        Ed = (
            float(d["energy_total"])
            - p * GPA * V
        )

        Sd = (
            -(np.array(d["stress"]) / 10.0)
            * GPA
        )

        base = dict(
            uid=uid,
            mat_id=d["mat_id"],
            chemsys=cs,
            p=float(p),
            natoms=nat,
            E_dft=Ed,
            P_dft=float(
                -np.trace(Sd) / 3 / GPA
            ),
            vol_pa=V / nat
        )

        t = time.perf_counter()

        try:

            atoms = Atoms(
                numbers=Z,
                positions=pos,
                cell=cell,
                pbc=True
            )

            atoms.calc = calc

            # ORB predictions

            E = atoms.get_potential_energy()

            F = atoms.get_forces()

            S = voigt_to_matrix(
                atoms.get_stress()
            )

            # ORB-v3 confidence head

            confidence, confidence_bins = (
                atomic_confidence(
                    calc,
                    nat
                )
            )

            # Validate numerical outputs

            if not (
                np.isfinite(E)
                and np.isfinite(F).all()
                and np.isfinite(S).all()
            ):
                raise FloatingPointError(
                    "Non-finite model output."
                )

            dF = F - Fd

            # Preserve complete per-atom confidence distributions.

            confidence_json = json.dumps(
                confidence.tolist()
            )

            confidence_bins_json = json.dumps(
                confidence_bins.tolist()
            )

            rows.append(
                dict(
                    base,

                    status="ok",
                    error=None,

                    E_pred=float(E),
                    dE_pa=float(
                        (E - Ed) / nat
                    ),

                    F_rmse=float(
                        np.sqrt(
                            (dF ** 2).mean()
                        )
                    ),

                    F_maxerr=float(
                        np.linalg.norm(
                            dF,
                            axis=1
                        ).max()
                    ),

                    P_pred=float(
                        -np.trace(S) / 3 / GPA
                    ),

                    dSdev_F=float(
                        np.linalg.norm(
                            dev(S) - dev(Sd)
                        ) / GPA
                    ),

                    dS_F=float(
                        np.linalg.norm(
                            S - Sd
                        ) / GPA
                    ),

                    # Confidence-head data

                    confidence_per_atom=confidence_json,

                    confidence_predicted_bins=confidence_bins_json,

                    confidence_mean_predicted_bin=float(
                        confidence_bins.mean()
                    ),

                    confidence_max_predicted_bin=int(
                        confidence_bins.max()
                    ),

                    confidence_min_predicted_bin=int(
                        confidence_bins.min()
                    ),

                    t_s=float(
                        time.perf_counter() - t
                    )
                )
            )

        except Exception as ex:

            rows.append(
                dict(
                    base,

                    status="failed",

                    error=(
                        f"{type(ex).__name__}: {ex}"
                    )[:300],

                    E_pred=np.nan,
                    dE_pa=np.nan,
                    F_rmse=np.nan,
                    F_maxerr=np.nan,
                    P_pred=np.nan,
                    dSdev_F=np.nan,
                    dS_F=np.nan,

                    confidence_per_atom=None,
                    confidence_predicted_bins=None,
                    confidence_mean_predicted_bin=np.nan,
                    confidence_max_predicted_bin=np.nan,
                    confidence_min_predicted_bin=np.nan,

                    t_s=float(
                        time.perf_counter() - t
                    )
                )
            )

            session["n_failed_new"] += 1

            if torch.cuda.is_available():
                torch.cuda.empty_cache()


    # %% 10. Save checkpoint after every pressure

    if rows:

        new_df = pd.DataFrame(rows)

        if os.path.exists(OUT):

            old_df = pd.read_parquet(OUT)

            new_df = pd.concat(
                [old_df, new_df],
                ignore_index=True
            )

        new_df.to_parquet(
            OUT,
            index=False
        )

        session["n_new"] += len(rows)

        rows = []


    session.update(
        last_pressure_done=p,
        elapsed_s=time.time() - t0,
        gpu_mem_peak_MB=(
            torch.cuda.max_memory_allocated()
            / 2**20
        )
    )

    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    print(
        f"P={p} GPa complete | "
        f"New rows: {session['n_new']} | "
        f"Failed: {session['n_failed_new']} | "
        f"Elapsed: {time.time()-t0:.0f}s",
        flush=True
    )


# %% 11. Final metadata

session["interrupted"] = False

session["end"] = time.strftime(
    "%Y-%m-%dT%H:%M:%S"
)

session["elapsed_total_s"] = (
    time.time() - t0
)

df = pd.read_parquet(OUT)

meta["n_total"] = len(df)

meta["n_success_total"] = int(
    (df["status"] == "ok").sum()
)

meta["n_failed_total"] = int(
    (df["status"] == "failed").sum()
)

meta["failed_by_pressure"] = (
    df[df["status"] == "failed"]
    .groupby("p")
    .size()
    .to_dict()
)

meta["rows_by_pressure"] = (
    df.groupby("p")
    .size()
    .to_dict()
)

meta["output_file"] = OUT

assert len(df) == 25480, f"Expected 25,480 test rows, got {len(df)} (rerun to resume)"

with open(META_PATH, "w") as f:

    json.dump(
        meta,
        f,
        indent=2,
        default=str
    )


# %% 12. Final report

print("\n" + "=" * 55)

print("ORB-v3 CALIBRATION RUN FINISHED")

print("=" * 55)

print(
    json.dumps(
        meta,
        indent=2,
        default=str
    )
)

print("\nOutput files:")

print(OUT)

print(META_PATH)

print("\nDownload BOTH files from Kaggle Output.")
