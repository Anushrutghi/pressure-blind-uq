"""E010 (user name "E007 confirmation"): prospective, hypothesis-informed replication under an independent DFT reference.
Frozen protocol: research/protocols/protocol-E007.md. Do not change after the protocol commit.

  run      MACE-MP-0 (float64, CPU) on the manifest rows (WBM-MatPES, v6 calibration chemsys); identical scoring code
           path to E005 (pbu/wbm_external.py). Checkpoints: research/results/e010/part_*.parquet.
  analyse  primary family H1-N, H1-L, H3, H2-N, H2-L and secondary S1–S6 exactly as specified in the protocol.
           --input lets the code be exercised on E005 test-chemsys data (code check only; output to --out).

Usage: PYTHONPATH=. python -m pbu.e010_confirm run
       PYTHONPATH=. python -m pbu.e010_confirm analyse [--input PARQUET --out JSON]
"""
import argparse, json, platform, time, hashlib
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr

from . import ROOT, registry

MAN = ROOT / "research/e010/manifest.csv"
OUTD = ROOT / "research/results/e010"
P_ALL = [25.0, 50.0, 75.0, 100.0, 125.0, 150.0]
SEED = 20261217
N_BOOT = 2000
ALPHA_FAMILY = 0.05
N_PRIMARY = 5
ALPHA_EACH = ALPHA_FAMILY / N_PRIMARY          # 0.01, one-sided, Bonferroni
MIN_CELL = 300
LAN_Z = set(range(57, 72))


# ----------------------------------------------------------------------------- run
def run():
    """Scoring code identical to pbu/wbm_external.py:run (E005), restricted to the manifest rows."""
    import torch
    from sklearn.neighbors import NearestNeighbors
    from pymatgen.core import Structure
    from pymatgen.io.ase import AseAtomsAdaptor
    from .wbm_external import entries, GPA_TO_EV_A3
    from .latent import OUT as LAT, K_NN, _fit_heads, _calc
    from .signal import delta, PRIMARY
    from .reference import load_q_reference
    man = pd.read_csv(MAN); keys = set(man.key)
    rows = [r for r in entries() if f"{r['mat_id']}@{int(r['p'])}" in keys]
    assert len(rows) == len(man) == 19239, (len(rows), len(man))
    assert all(r["split"] == "calibration" for r in rows)
    OUTD.mkdir(parents=True, exist_ok=True)
    done = set()
    for f in OUTD.glob("part_*.parquet"):
        done |= set(pd.read_parquet(f, columns=["key"]).key)
    ref = np.load(LAT / "mace_ref.npz")
    nn_by_Z = {z: NearestNeighbors(n_neighbors=K_NN).fit(ref["desc"][ref["Z"] == z])
               for z in np.unique(ref["Z"]) if (ref["Z"] == z).sum() >= K_NN}
    heads = _fit_heads(ref["struct_desc"], ref["e_pa"])
    q = load_q_reference("mptrj", PRIMARY["q_percentile"], PRIMARY["radius_A"], PRIMARY["min_pair_samples"])
    calc = _calc(); buf = []; t0 = time.time()
    part = len(list(OUTD.glob("part_*.parquet")))
    print("E010 scoring", len(rows), "already done", len(done), flush=True)
    for k, r in enumerate(rows, 1):
        key = f"{r['mat_id']}@{int(r['p'])}"
        if key in done:
            continue
        out = dict(key=key, mat_id=r["mat_id"], chemsys=r["chemsys"], p=r["p"], natoms=r["nsites"], H_dft=r["H_dft"], status="ok", error=None)
        try:
            at = AseAtomsAdaptor.get_atoms(Structure.from_dict(r["struct"])); at.calc = calc
            E = at.get_potential_energy(); V = at.get_volume()
            out.update(E_pred=float(E), vol=float(V), H_pred=float(E + r["p"] * GPA_TO_EV_A3 * V))
            d = calc.get_descriptors(at, invariants_only=True); Z = at.numbers
            ua = np.full(len(d), np.inf)
            for z in np.unique(Z):
                if z in nn_by_Z:
                    ua[Z == z] = nn_by_Z[z].kneighbors(d[Z == z])[0].mean(axis=1)
            with torch.no_grad():
                pr = np.array([h(torch.tensor(d.mean(0)[None], dtype=torch.float32)).item() for h in heads])
            out.update(u_lat_max=float(ua.max()), v_seed=float(pr.var()))
            out["delta_max_mptrj"] = float(delta(at, q, PRIMARY)[1])
        except Exception as ex:   # never drop silently
            out.update(status="failed", error=f"{type(ex).__name__}: {ex}"[:300])
        buf.append(out)
        if len(buf) >= 1000:
            pd.DataFrame(buf).to_parquet(OUTD / f"part_{part:03d}.parquet", index=False); part += 1; buf = []
            print(f"{k}/{len(rows)} {time.time()-t0:.0f}s", flush=True)
    if buf:
        pd.DataFrame(buf).to_parquet(OUTD / f"part_{part:03d}.parquet", index=False)
    df = pd.concat([pd.read_parquet(f) for f in sorted(OUTD.glob("part_*.parquet"))])
    dst = OUTD / "e010_mace.parquet"; df.to_parquet(dst, index=False)
    registry.log("run", stage=5, task="v7_E010_confirmation_run", model="mace_mp_0_medium", split_id="wbm_calibration_chemsys",
                 n_structures=len(df), n_failed=int((df.status == "failed").sum()), output=str(dst.relative_to(ROOT)),
                 runtime_s=time.time() - t0, status="ok", note="E010 (user alias E007); protocol research/protocols/protocol-E007.md")
    print("done", len(df), "failed", int((df.status == "failed").sum()), flush=True)


# ----------------------------------------------------------------------------- analysis helpers
def _sp(s, e):
    m = np.isfinite(e) & ~np.isnan(s)
    if m.sum() < 3:
        return np.nan
    return float(spearmanr(np.nan_to_num(s[m], posinf=1e300), e[m])[0])


def _B(df, col, lab, P):
    return np.array([_sp(df[col].to_numpy(float)[df.p.to_numpy() == p], df[lab].to_numpy(float)[df.p.to_numpy() == p]) for p in P])


def _trend(P, B):
    return float(spearmanr(P, B)[0])


def _boot_ix(groups, n, seed):
    rng = np.random.default_rng(seed); u = np.unique(groups)
    idx = {k: np.flatnonzero(groups == k) for k in u}
    for _ in range(n):
        yield np.concatenate([idx[k] for k in rng.choice(u, len(u))])


def _classify(point, lo, hi, trend=None):
    """lo/hi are the one-sided decision bounds (ALPHA_EACH each side)."""
    if hi < 0 and (trend is None or trend < 0):
        return "negative_established"
    if lo > 0 and (trend is None or trend > 0):
        return "positive_established"
    return "inconclusive"


def _lookup(alex_test, w):
    """Per-element x pressure mean |ΔE| (MACE vs Alexandria) on the Alexandria TEST split (chemsys-disjoint from E010);
    score = mean over the structure's unique elements; unseen element -> pressure mean."""
    rows = [(p, el, e) for cs, p, e in zip(alex_test.chemsys, alex_test.p, alex_test.dE_pa.abs()) for el in cs.split("-")]
    t = pd.DataFrame(rows, columns=["p", "el", "e"]).groupby(["p", "el"]).e.mean().to_dict()
    pm = alex_test.groupby("p").dE_pa.apply(lambda x: x.abs().mean()).to_dict()
    return np.array([np.mean([t.get((p, el), pm[p]) for el in cs.split("-")]) for cs, p in zip(w.chemsys, w.p)])


def prepare(path):
    from pymatgen.core import Element
    w = pd.read_parquet(path)
    n_total = len(w); n_failed = int((w.status != "ok").sum())
    w = w[w.status == "ok"].copy()
    w["e"] = ((w.H_pred - w.H_dft) / w.natoms).abs()
    w["e_signed"] = (w.H_pred - w.H_dft) / w.natoms
    w["lan"] = [bool({Element(x).Z for x in cs.split("-")} & LAN_Z) for cs in w.chemsys]
    w["vol_pa"] = w.vol / w.natoms
    v25 = w[w.p == 25.0].set_index("mat_id").vol_pa
    w["strain25"] = 1 - w.vol_pa / w.mat_id.map(v25)
    e25 = w[w.p == 25.0].set_index("mat_id").e_signed
    w["d25"] = (w.e_signed - w.mat_id.map(e25)).abs()
    from .stage2 import load
    at = load("mace_mp_0_medium", "test"); at = at[at.dE_pa.notna()]
    w["lookup"] = _lookup(at, w)
    n_nan_u = int(w.u_lat_max.isna().sum()); n_inf_u = int(np.isinf(w.u_lat_max).sum())
    return w.reset_index(drop=True), dict(n_total=n_total, n_failed=n_failed, n_used=len(w), n_u_nan=n_nan_u, n_u_inf=n_inf_u)


def analyse(path, out_path):
    w, meta = prepare(path)
    P = P_ALL; strata = {"N": ~w.lan, "L": w.lan, "A": w.lan | ~w.lan}
    res = dict(meta=meta, constants=dict(seed=SEED, n_boot=N_BOOT, alpha_each_one_sided=ALPHA_EACH, n_primary=N_PRIMARY,
                                          pressures=P, min_cell=MIN_CELL))
    cells = {s: {str(p): int(((w.p == p) & m).sum()) for p in P} for s, m in strata.items()}
    res["cell_counts"] = cells
    res["cells_below_min"] = [(s, p) for s in cells for p, n in cells[s].items() if n < MIN_CELL]

    g = w.chemsys.to_numpy()
    q_lo, q_hi = 100 * ALPHA_EACH, 100 * (1 - ALPHA_EACH)

    def stats_fn(d):
        o = {}
        for s in ("N", "L", "A"):
            ds = d[strata_fn(d, s)]
            Bu = _B(ds, "u_lat_max", "e", P); Bl = _B(ds, "lookup", "e", P)
            o[s] = dict(Bu=Bu, Bl=Bl, delta=Bu[-1] - Bu[0], gap=float(np.nanmean(Bl - Bu)))
        o["H3"] = o["L"]["delta"] - o["N"]["delta"]
        return o

    def strata_fn(d, s):
        return (~d.lan) if s == "N" else d.lan if s == "L" else np.ones(len(d), bool)

    point = stats_fn(w)
    boots = [stats_fn(w.iloc[ix]) for ix in _boot_ix(g, N_BOOT, SEED)]

    def ci(f):
        v = np.array([f(b) for b in boots], float)
        return dict(decision_lo=float(np.nanpercentile(v, q_lo)), decision_hi=float(np.nanpercentile(v, q_hi)),
                    ci95=[float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))],
                    p_one_sided_lt0=float(np.mean(v >= 0)), p_one_sided_gt0=float(np.mean(v <= 0)))

    prim = {}
    for s, name in (("N", "H1-N"), ("L", "H1-L")):
        tr = _trend(P, point[s]["Bu"]); c = ci(lambda b: b[s]["delta"])
        prim[name] = dict(B_u_lat=dict(zip(map(str, P), point[s]["Bu"].tolist())), delta_B150_minus_B25=float(point[s]["delta"]),
                          trend=tr, **c, verdict=_classify(point[s]["delta"], c["decision_lo"], c["decision_hi"], tr))
    c = ci(lambda b: b["H3"])
    prim["H3"] = dict(delta_L_minus_delta_N=float(point["H3"]), **c, verdict=_classify(point["H3"], c["decision_lo"], c["decision_hi"]))
    for s, name in (("N", "H2-N"), ("L", "H2-L")):
        c = ci(lambda b: b[s]["gap"])
        prim[name] = dict(B_lookup=dict(zip(map(str, P), point[s]["Bl"].tolist())), mean_gap_lookup_minus_u=float(point[s]["gap"]),
                          **c, verdict=_classify(point[s]["gap"], c["decision_lo"], c["decision_hi"]))
    res["primary"] = prim

    # ------------------------------------------------------------- secondary (95% CI, 2000 resamples, same seed + 1)
    def sec_ci(fn):
        pt = fn(w); v = np.array([fn(w.iloc[ix]) for ix in _boot_ix(g, N_BOOT, SEED + 1)], float)
        return dict(point=float(pt), ci95=[float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))])
    P50 = P[1:]
    sec = {}
    for s in ("N", "L", "A"):
        f = lambda d, s=s: d[strata_fn(d, s)]
        ws = f(w); B1 = _B(ws[ws.d25.notna() & (ws.p >= 50)], "u_lat_max", "d25", P50)
        sec[f"S1_{s}"] = dict(B_u_lat_d25=dict(zip(map(str, P50), B1.tolist())), trend=_trend(P50, B1),
                              delta_B150_minus_B50=sec_ci(lambda d: (lambda x: x[-1] - x[0])(_B(f(d)[f(d).d25.notna() & (f(d).p >= 50)], "u_lat_max", "d25", P50))))
        Bs = _B(ws[ws.strain25.notna() & (ws.p >= 50)], "strain25", "e", P50); Bu = _B(ws[ws.p >= 50], "u_lat_max", "e", P50)
        sec[f"S2_{s}"] = dict(B_strain25=dict(zip(map(str, P50), Bs.tolist())), B_u_lat=dict(zip(map(str, P50), Bu.tolist())),
                              mean_gap_strain_minus_u=sec_ci(lambda d: float(np.nanmean(_B(f(d)[f(d).strain25.notna() & (f(d).p >= 50)], "strain25", "e", P50)
                                                                                       - _B(f(d)[f(d).p >= 50], "u_lat_max", "e", P50)))))
        sec[f"S3_{s}"] = dict(B_v_seed=dict(zip(map(str, P), _B(ws, "v_seed", "e", P).tolist())))
    a = point["A"]; sec["S4_A_rule"] = dict(delta=float(a["delta"]), trend=_trend(P, a["Bu"]),
                                           ci95=sec_ci(lambda d: (lambda x: x[-1] - x[0])(_B(d, "u_lat_max", "e", P)))["ci95"])
    wt = w[w.e <= 10.0]; res["S5_excluded_gt10eV"] = int((w.e > 10).sum())
    sens = {}
    for s in ("N", "L"):
        ds = wt[(~wt.lan) if s == "N" else wt.lan]; Bu = _B(ds, "u_lat_max", "e", P); Bl = _B(ds, "lookup", "e", P)
        sens[s] = dict(delta_u=float(Bu[-1] - Bu[0]), trend_u=_trend(P, Bu), gap_lookup_minus_u=float(np.nanmean(Bl - Bu)))
    sec["S5_sensitivity_le10eV"] = sens
    # S6 agreement with Alexandria (same materials, calibration split)
    from .stage2 import load
    ac = load("mace_mp_0_medium", "calibration")[["uid", "dE_pa"]].rename(columns={"dE_pa": "dE_alex"})
    w["uid"] = [f"{m}@P{int(p):03d}" for m, p in zip(w.mat_id, w.p)]
    wm = w.merge(ac, on="uid", how="left")
    sec["S6_agreement"] = {s: {str(p): dict(n=int(((wm.p == p) & strata_fn(wm, s) & wm.dE_alex.notna()).sum()),
                                            spearman_signed=_sp(wm.e_signed[(wm.p == p) & strata_fn(wm, s) & wm.dE_alex.notna()].to_numpy(),
                                                                wm.dE_alex[(wm.p == p) & strata_fn(wm, s) & wm.dE_alex.notna()].to_numpy()))
                               for p in P} for s in ("N", "L")}
    res["secondary"] = sec
    res["software"] = _versions()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out_path, "w"), indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x))
    for k, v in prim.items():
        print(k, v["verdict"], {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items() if not isinstance(vv, dict)})
    print("written", out_path)


def _versions():
    from importlib.metadata import version
    out = {"python": platform.python_version(), "platform": platform.platform()}
    for m in ("torch", "mace-torch", "numpy", "scipy", "pandas", "pymatgen", "ase", "scikit-learn"):
        try:
            out[m] = version(m)
        except Exception as ex:
            out[m] = f"unavailable: {ex}"
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run", "analyse"])
    ap.add_argument("--input", default=str(OUTD / "e010_mace.parquet")); ap.add_argument("--out", default=str(ROOT / "research/results/E010_confirmation.json"))
    a = ap.parse_args()
    run() if a.cmd == "run" else analyse(a.input, a.out)
