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


score("calibration")
score("validation")

# %% C. Validation single points (same metrics as pbu/run_singlepoints.py)
def voigt_to_matrix(v):
    xx, yy, zz, yz, xz, xy = v
    return np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]])


def dev(s):
    return s - np.trace(s) / 3 * np.eye(3)


t0, rows = time.time(), []
for r in records("validation"):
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
df.to_parquet(os.path.join(WORK, "mace_mp_0_medium__validation.parquet"), index=False)
meta["singlepoints_validation"] = dict(n=len(df), n_failed=int((df.status == "failed").sum()), runtime_s=time.time() - t0)
assert len(df) == 12796, f"Expected 12,796 validation rows, got {len(df)}"

meta["t_end"] = time.strftime("%Y-%m-%dT%H:%M:%S"); meta["gpu_mem_peak_MB"] = torch.cuda.max_memory_allocated() / 2**20
json.dump(meta, open(os.path.join(WORK, "mace_kaggle_run_meta.json"), "w"), indent=2, default=str)
print(json.dumps(meta, indent=2, default=str))
print("\nDONE. Download these 5 files from Output:\n  mace_ref.npz\n  mace_mp_0_medium__calibration__uncertainty.parquet\n"
      "  mace_mp_0_medium__validation__uncertainty.parquet\n  mace_mp_0_medium__validation.parquet\n  mace_kaggle_run_meta.json")

