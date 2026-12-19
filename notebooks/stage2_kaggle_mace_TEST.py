# Stage 2 TEST: MACE-MP-0 single points + uncertainty on the TEST split (protocol v6). Kaggle GPU T4, Internet ON.
# LOCKED until the baseline freeze: paste the freeze SHA-256 (results/stage2/freeze.json) below.
FREEZE_SHA256 = "2f6cc31b5086d91c04c98027f582408d7884a8436afce4f7e8c49af379056556"
assert FREEZE_SHA256 != "FILL_AFTER_FREEZE" and len(FREEZE_SHA256) == 64, (
    "TEST SPLIT LOCKED: the baseline freeze has not happened. Do not run this script yet.")
#
# Same code, checkpoint, MPtrj sample and settings as the Stage 1 Kaggle run (archive kaggle_outputs/2026-12-16_mace_uncertainty).
# Before scoring test it re-scores 20 VALIDATION structures and asserts u_lat_max matches the frozen values (rel. 1e-6).
#
# Download ALL 3 outputs when it prints DONE:
#   mace_mp_0_medium__test__uncertainty.parquet
#   mace_mp_0_medium__test.parquet
#   mace_kaggle_run_meta_test.json

# %% 0. Install mace-torch 0.3.12 once (keeps numpy within what Kaggle's packages expect)
import subprocess, sys, os, importlib.util
if os.path.isdir("/kaggle/working") and importlib.util.find_spec("mace") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "mace-torch==0.3.12", "numpy>=2.1,<2.3"], check=False)
    ok = subprocess.run([sys.executable, "-c", "import numpy, scipy.signal, mace"], capture_output=True, text=True)
    if ok.returncode != 0:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--force-reinstall", "--no-deps", "numpy>=2.1,<2.3"], check=False)
        raise SystemExit("Installed mace-torch and repaired numpy. NOW RESTART THE KERNEL (Run -> Restart), then Run All again.\n" + ok.stderr[-500:])

# %% 1. Imports
import bz2, json, hashlib, time, glob, urllib.request
import numpy as np, pandas as pd, torch
from ase import Atoms
from ase.data import atomic_numbers
import mace
from mace.calculators import mace_mp
from sklearn.neighbors import NearestNeighbors
import pyarrow.parquet as pq

assert torch.cuda.is_available(), "CUDA GPU is required (Settings -> Accelerator -> GPU T4)."
assert mace.__version__ == "0.3.12", f"mace-torch must be 0.3.12 (pre-registered), got {mace.__version__}"
print("torch", torch.__version__, "| mace", mace.__version__, "| numpy", np.__version__, "|", torch.cuda.get_device_name(0))

# %% 2. Frozen constants
EXPECTED_SPLIT_SHA = "340d001c07af77a92f25e7965dc6abcc450745d09ed27b4f6a9ca2b3b083dffc"
EXPECTED_CKPT_SHA = "01bfe22100139f424713cf921144e5509cbe353d67aa9fa1be9c6e1e0ed35845"  # laptop ~/.cache/mace file
EXPECTED_MPTRJ_FRAMES = 1580395
EXPECTED_SAMPLE_SHA = "db7dd389ab3d9447e51af5c77ca246a638181358113410abc4b45d70825995f0"  # laptop sample
SEED, FRACS = 20261216, (0.4, 0.2, 0.4)
P_LIST = (0, 25, 50, 75, 100, 125, 150)
GPA = 1 / 160.21766208
N_REF, K_NN, K_HEADS = 5000, 5, 5
WORK = "/kaggle/working" if os.path.isdir("/kaggle/working") else "."
DATA = "/tmp/pbu_data"; os.makedirs(DATA, exist_ok=True)
ALEX = "https://alexandria.icams.rub.de/data/pbe/benchmarks/pressure"
HF = "https://huggingface.co/datasets/nimashoghi/mptrj/resolve/main/data"
SHARDS = ["test-00000-of-00001"] + [f"train-0000{i}-of-00008" for i in range(8)] + ["val-00000-of-00001"]
meta = {"mace_version": mace.__version__, "torch": torch.__version__, "numpy": np.__version__,
        "gpu": torch.cuda.get_device_name(0), "python": sys.version, "dtype": "float64", "t_start": time.strftime("%Y-%m-%dT%H:%M:%S")}

# %% 3. Alexandria pressure data + frozen split
entries = {}
for p in P_LIST:
    fn = os.path.join(DATA, f"P{p:03d}.json.bz2")
    if not os.path.exists(fn):
        urllib.request.urlretrieve(f"{ALEX}/P{p:03d}.json.bz2", fn)
    with bz2.open(fn, "rt") as fh:
        entries[p] = json.load(fh)["entries"]
systems = sorted({"-".join(sorted(e["data"]["elements"])) for p in P_LIST for e in entries[p]})
order = np.random.default_rng(SEED).permutation(len(systems))
n = len(systems); n_cal = int(round(FRACS[0] * n)); n_val = int(round(FRACS[1] * n))
assign = {}
for rank, idx in enumerate(order):
    assign[systems[idx]] = "calibration" if rank < n_cal else ("validation" if rank < n_cal + n_val else "test")
sha = hashlib.sha256(json.dumps(assign, sort_keys=True).encode()).hexdigest()
assert sha == EXPECTED_SPLIT_SHA, f"FROZEN SPLIT MISMATCH: {sha}"
print("Frozen split verified:", sha); meta["split_sha"] = sha


def records(split):
    """Same parsing as pbu/data.py: E = H - P*V, VASP kBar stress -> ASE eV/A^3 (tension-positive)."""
    out = []
    for p in P_LIST:
        for e in entries[p]:
            d = e["data"]; cs = "-".join(sorted(d["elements"]))
            if assign[cs] != split:
                continue
            st = e["structure"]
            cell = np.array(st["lattice"]["matrix"], dtype=float)
            pos = np.array([s["xyz"] for s in st["sites"]], dtype=float)
            Z = np.array([atomic_numbers[s["species"][0]["element"]] for s in st["sites"]], dtype=int)
            F = np.array([s["properties"]["forces"] for s in st["sites"]], dtype=float)
            V = abs(np.linalg.det(cell))
            Sd = -(np.array(d["stress"]) / 10.0) * GPA
            out.append(dict(uid=f"{d['mat_id']}@P{p:03d}", mat_id=d["mat_id"], chemsys=cs, p=float(p), Z=Z, pos=pos,
                            cell=cell, F=F, Sd=Sd, V=V, E_dft=float(d["energy_total"]) - p * GPA * V))
    return out

# %% 4. MACE calculator (same checkpoint, float64) on GPU
calc = mace_mp(model="medium", device="cuda", default_dtype="float64")
ck = [f for f in glob.glob(os.path.expanduser("~/.cache/mace/*")) if os.path.isfile(f)]
ck_sha = hashlib.sha256(open(ck[0], "rb").read()).hexdigest() if ck else "not-found"
print("checkpoint", ck, ck_sha)
assert ck_sha == EXPECTED_CKPT_SHA, f"CHECKPOINT MISMATCH: {ck_sha} (pre-registered laptop checkpoint differs)"
meta["checkpoint_sha256"] = ck_sha

# %% 5. MPtrj shards + identical 5,000-frame sample
for s in SHARDS:
    fn = os.path.join(DATA, f"{s}.parquet")
    if not os.path.exists(fn):
        print("downloading", s); urllib.request.urlretrieve(f"{HF}/{s}.parquet", fn)
paths = sorted(glob.glob(os.path.join(DATA, "*.parquet")))
sizes = [pq.ParquetFile(p).metadata.num_rows for p in paths]
assert sum(sizes) == EXPECTED_MPTRJ_FRAMES, f"MPtrj frame count {sum(sizes)} != {EXPECTED_MPTRJ_FRAMES}"
offsets = np.cumsum([0] + sizes)
pick = np.sort(np.random.default_rng(SEED).choice(offsets[-1], size=N_REF, replace=False))
frames = []
for k, p in enumerate(paths):
    sel = pick[(pick >= offsets[k]) & (pick < offsets[k + 1])] - offsets[k]
    if len(sel):
        frames.extend(pq.read_table(p, columns=["numbers", "positions", "cell", "energy", "num_atoms", "mp_id"]).take(sel).to_pylist())
meta["sample_index_sha256"] = hashlib.sha256(pick.tobytes()).hexdigest()
print("sample index sha256:", meta["sample_index_sha256"], "| frames", len(frames))
assert meta["sample_index_sha256"] == EXPECTED_SAMPLE_SHA, "MPtrj SAMPLE MISMATCH vs laptop"

# %% A. Latent reference
t0 = time.time()
desc, Zs, struct_desc, e_pa, ids = [], [], [], [], []
for k, f in enumerate(frames, 1):
    a = Atoms(numbers=f["numbers"], positions=np.array(f["positions"]), cell=np.array(f["cell"]).reshape(3, 3), pbc=True)
    d = calc.get_descriptors(a, invariants_only=True)
    desc.append(d); Zs.append(np.asarray(f["numbers"])); struct_desc.append(d.mean(axis=0))
    e_pa.append(f["energy"] / f["num_atoms"]); ids.append(f["mp_id"])
    if k % 500 == 0:
        print(f"reference {k}/{len(frames)} {time.time()-t0:.0f}s", flush=True)
ref = dict(desc=np.concatenate(desc), Z=np.concatenate(Zs), struct_desc=np.array(struct_desc), e_pa=np.array(e_pa), mp_id=np.array(ids))
np.savez_compressed(os.path.join(WORK, "mace_ref.npz"), **ref)
meta["reference_runtime_s"] = time.time() - t0

# %% B. u_lat + V_seed (heads fitted on CPU exactly as pbu/latent.py)
nn_by_Z = {z: NearestNeighbors(n_neighbors=K_NN).fit(ref["desc"][ref["Z"] == z])
           for z in np.unique(ref["Z"]) if (ref["Z"] == z).sum() >= K_NN}
# mace_mp(default_dtype="float64") switched torch's default dtype to float64. On the laptop the heads are built
# BEFORE MACE loads (float32 default), so build them under float32 here too, for identical heads.
_prev_dtype = torch.get_default_dtype(); torch.set_default_dtype(torch.float32)
X = torch.tensor(ref["struct_desc"], dtype=torch.float32); y = torch.tensor(ref["e_pa"], dtype=torch.float32)[:, None]
heads = []
for s in range(K_HEADS):
    torch.manual_seed(s)
    h = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 64), torch.nn.SiLU(), torch.nn.Linear(64, 1))
    opt = torch.optim.Adam(h.parameters(), 1e-3)
    for _ in range(2000):
        opt.zero_grad(); loss = ((h(X) - y) ** 2).mean(); loss.backward(); opt.step()
    heads.append(h.eval())
torch.set_default_dtype(_prev_dtype)


def score(split):
    t0, rows = time.time(), []
    recs = records(split)
    for k, r in enumerate(recs, 1):
        row = dict(uid=r["uid"], status="ok", error=None)
        try:
            d = calc.get_descriptors(Atoms(numbers=r["Z"], positions=r["pos"], cell=r["cell"], pbc=True), invariants_only=True)
            ua = np.full(len(d), np.inf); missing = []
            for z in np.unique(r["Z"]):
                m = r["Z"] == z
                if z in nn_by_Z:
                    ua[m] = nn_by_Z[z].kneighbors(d[m])[0].mean(axis=1)
                else:
                    missing.append(int(z))
            with torch.no_grad():
                preds = np.array([h(torch.tensor(d.mean(0)[None], dtype=torch.float32)).item() for h in heads])
            row.update(u_lat_max=float(ua.max()), u_lat_mean=float(ua[np.isfinite(ua)].mean()) if np.isfinite(ua).any() else np.inf,
                       u_lat_missing_elements=",".join(map(str, missing)) or None, v_seed=float(preds.var()), head_mean_e_pa=float(preds.mean()))
        except Exception as ex:   # never drop silently
            row.update(status="failed", error=f"{type(ex).__name__}: {ex}"[:300], u_lat_max=np.nan, u_lat_mean=np.nan,
                       u_lat_missing_elements=None, v_seed=np.nan, head_mean_e_pa=np.nan)
        rows.append(row)
        if k % 2000 == 0:
            print(f"score {split} {k}/{len(recs)} {time.time()-t0:.0f}s", flush=True)
    df = pd.DataFrame(rows)
    df.to_parquet(os.path.join(WORK, f"mace_mp_0_medium__{split}__uncertainty.parquet"), index=False)
    meta[f"score_{split}"] = dict(n=len(df), n_failed=int((df.status == "failed").sum()), runtime_s=time.time() - t0)



# %% B0. Reproducibility guard: u_lat_max on 20 validation structures must match the frozen Kaggle values
GUARD = {
 "agm001001919@P000": 0.5306546033808202,
 "agm001159298@P125": 6.689657973403196,
 "agm001221666@P075": 2.0737733299386107,
 "agm001352848@P025": 0.6937009401994969,
 "agm001841469@P150": 7.748332001846769,
 "agm002147375@P100": 2.8641104798731556,
 "agm002247473@P050": 0.9196010042676935,
 "agm002342582@P000": 0.5363436435940562,
 "agm003160659@P125": 6.677728899086437,
 "agm003192359@P075": 2.011888668826108,
 "agm003412085@P025": 0.9045188654399284,
 "agm003606654@P150": 3.198206659845911,
 "agm004748940@P100": 2.0696831734340466,
 "agm005016543@P050": 0.8401890323854285,
 "agm005185461@P000": 0.4797533403447879,
 "agm005205100@P125": 2.826867582899336,
 "agm005634251@P075": 2.304252803801765,
 "agm005753251@P025": 1.3697141758661204,
 "agm005848893@P150": 3.9107915354983795,
 "agm008032367@P100": 1.0590973360796643
}
_val = {r["uid"]: r for r in records("validation") if r["uid"] in GUARD}
assert len(_val) == len(GUARD), "guard structures not found"
_orig_records = records
records = lambda split: list(_val.values()) if split == "guard" else _orig_records(split)
score("guard")
_g = pd.read_parquet(os.path.join(WORK, "mace_mp_0_medium__guard__uncertainty.parquet")).set_index("uid")
_rel = max(abs(_g.loc[u, "u_lat_max"] - x) / abs(x) for u, x in GUARD.items())
print("guard max relative difference in u_lat_max:", _rel); meta["guard_max_rel_diff"] = float(_rel)
assert _rel < 1e-6, f"REPRODUCIBILITY GUARD FAILED ({_rel}); do not use this run, report it"
records = _orig_records

score("test")

# %% C. Test single points (same metrics as pbu/run_singlepoints.py)
def voigt_to_matrix(v):
    xx, yy, zz, yz, xz, xy = v
    return np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])


def dev(s):
    return s - np.trace(s) / 3 * np.eye(3)


t0, rows = time.time(), []
for r in records("test"):
    nat = len(r["Z"])
    base = dict(uid=r["uid"], mat_id=r["mat_id"], chemsys=r["chemsys"], p=r["p"], natoms=nat, E_dft=r["E_dft"],
                P_dft=float(-np.trace(r["Sd"]) / 3 / GPA), vol_pa=r["V"] / nat)
    t = time.perf_counter()
    try:
        a = Atoms(numbers=r["Z"], positions=r["pos"], cell=r["cell"], pbc=True); a.calc = calc
        E = a.get_potential_energy(); F = a.get_forces(); S = voigt_to_matrix(a.get_stress())
        if not (np.isfinite(E) and np.isfinite(F).all() and np.isfinite(S).all()):
            raise FloatingPointError("non-finite model output")
        dF = F - r["F"]
        rows.append(dict(base, status="ok", error=None, E_pred=float(E), dE_pa=float((E - r["E_dft"]) / nat),
                         F_rmse=float(np.sqrt((dF ** 2).mean())), F_maxerr=float(np.linalg.norm(dF, axis=1).max()),
                         P_pred=float(-np.trace(S) / 3 / GPA), dSdev_F=float(np.linalg.norm(dev(S) - dev(r["Sd"])) / GPA),
                         dS_F=float(np.linalg.norm(S - r["Sd"]) / GPA), t_s=time.perf_counter() - t))
    except Exception as ex:
        rows.append(dict(base, status="failed", error=f"{type(ex).__name__}: {ex}"[:300], E_pred=np.nan, dE_pa=np.nan,
                         F_rmse=np.nan, F_maxerr=np.nan, P_pred=np.nan, dSdev_F=np.nan, dS_F=np.nan, t_s=time.perf_counter() - t))
df = pd.DataFrame(rows)
df.to_parquet(os.path.join(WORK, "mace_mp_0_medium__test.parquet"), index=False)
meta["singlepoints_test"] = dict(n=len(df), n_failed=int((df.status == "failed").sum()), runtime_s=time.time() - t0)
assert len(df) == 25480, f"Expected 25,480 test rows, got {len(df)}"

meta["t_end"] = time.strftime("%Y-%m-%dT%H:%M:%S"); meta["gpu_mem_peak_MB"] = torch.cuda.max_memory_allocated() / 2**20
json.dump(meta, open(os.path.join(WORK, "mace_kaggle_run_meta_test.json"), "w"), indent=2, default=str)
print(json.dumps(meta, indent=2, default=str))
print("\nDONE. Download these 3 files from Output:\n  mace_mp_0_medium__test__uncertainty.parquet\n  mace_mp_0_medium__test.parquet\n  mace_kaggle_run_meta_test.json")
