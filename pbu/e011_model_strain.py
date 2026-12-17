"""E011: compression strain from MACE-MP-0's own relaxations vs native uncertainty. Protocol: research/protocols/protocol-E011.md.

  manifest           seeded sample (written before any relaxation)
  run W N            relax worker W of N (checkpointed per material)
  analyse            primary G_N, G_L and secondary S1-S5
"""
import sys, json, time, pickle
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr

from . import ROOT

D = ROOT / "research/results/e011"; MAN = D / "manifest.csv"
P_SEQ = [0, 50, 100, 150]; P_EVAL = [50.0, 100.0, 150.0]
SEED, SEED_BOOT, N_PER, N_BOOT = 20261220, 20261221, 120, 2000
GPA = 1 / 160.21766208
LAN = {"La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
CKPT = Path.home() / ".cache/mace/20231203mace128L1_epoch199model"


def _test():
    from .stage2 import load
    t = load("mace_mp_0_medium", "test"); t = t[t.dE_pa.notna()].copy()
    t["lan"] = t.chemsys.map(lambda c: bool(LAN & set(c.split("-"))))
    return t


def manifest():
    assert not MAN.exists(), "manifest already exists"
    t = _test(); ok = t[t.p.isin([float(p) for p in P_SEQ])].groupby("mat_id").p.nunique()
    m = t[t.mat_id.isin(ok[ok == 4].index)].drop_duplicates("mat_id")[["mat_id", "chemsys", "lan"]]
    rng = np.random.default_rng(SEED); m = m.iloc[rng.permutation(len(m))].drop_duplicates("chemsys")
    out = pd.concat([m[~m.lan].head(N_PER), m[m.lan].head(N_PER)])
    D.mkdir(parents=True, exist_ok=True); out.to_csv(MAN, index=False); print("manifest", out.lan.value_counts().to_dict())


def run(w, n):
    from mace.calculators import mace_mp
    from ase.filters import FrechetCellFilter
    from ase.optimize import FIRE
    import torch; torch.set_num_threads(2)
    man = pd.read_csv(MAN); mats = list(man.mat_id)[w::n]
    recs = {r.mat_id: r for r in pickle.load(open(ROOT / "data/processed/alex_pressure_records.pkl", "rb")) if r.p_target_gpa == 0 and r.mat_id in set(mats)}
    out = D / f"relax_w{w}.jsonl"; done = set()
    if out.exists():
        done = {json.loads(l)["mat_id"] for l in open(out)}
    calc = mace_mp(model=str(CKPT), device="cpu", default_dtype="float32")
    for i, m in enumerate(mats):
        if m in done:
            continue
        at = recs[m].to_atoms(); at.calc = calc; row = dict(mat_id=m, natoms=len(at)); t0 = time.time()
        for P in P_SEQ:
            try:
                opt = FIRE(FrechetCellFilter(at, scalar_pressure=P * GPA), logfile=None)
                conv = bool(opt.run(fmax=0.02, steps=300))
                row[f"V{P}"] = at.get_volume() / len(at); row[f"steps{P}"] = opt.nsteps; row[f"conv{P}"] = conv
                row[f"E{P}"] = float(at.get_potential_energy()) / len(at)
            except Exception as ex:
                row[f"err{P}"] = f"{type(ex).__name__}: {ex}"[:200]; break
        row["sec"] = time.time() - t0
        with open(out, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(w, i + 1, len(mats), m, round(row["sec"]), flush=True)


def _B(d, col, P):
    s = d[d.p == P]; return spearmanr(np.nan_to_num(s[col].to_numpy(float), posinf=1e300), s.e)[0]


def analyse():
    man = pd.read_csv(MAN)
    rel = pd.concat([pd.read_json(f, lines=True) for f in sorted(D.glob("relax_w*.jsonl"))])
    t = _test(); t = t[t.mat_id.isin(man.mat_id) & t.p.isin(P_EVAL + [0.0])].copy(); t["e"] = t.dE_pa.abs()
    v0 = t[t.p == 0].set_index("mat_id").vol_pa; t["S_d"] = 1 - t.vol_pa / t.mat_id.map(v0)
    t = t[t.p.isin(P_EVAL)].merge(rel, on="mat_id", how="inner")
    t["S_m"] = [1 - r[f"V{int(r.p)}"] / r["V0"] for _, r in t.iterrows()]
    t["conv"] = [bool(r[f"conv{int(r.p)}"]) and bool(r["conv0"]) for _, r in t.iterrows()]
    for c in ("S_m", "u_lat_max"):
        t["r_" + c] = t.groupby("p")[c].rank(pct=True)
    t["comb"] = (t.r_S_m + t.r_u_lat_max) / 2
    res = dict(protocol="research/protocols/protocol-E011.md", n_relaxed=len(rel), n_rows=len(t))

    def G(d, a, b):
        return float(np.mean([_B(d, a, P) - _B(d, b, P) for P in P_EVAL]))

    def boot(d, f):
        mats = d.mat_id.unique(); rng = np.random.default_rng(SEED_BOOT); g = {m: x for m, x in d.groupby("mat_id")}; v = []
        for _ in range(N_BOOT):
            pick = rng.choice(mats, len(mats)); v.append(f(pd.concat([g[m] for m in pick])))
        return [float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))]

    for s, lv in (("N", False), ("L", True)):
        d = t[t.lan == lv]; pt = G(d, "S_m", "u_lat_max"); lo, hi = boot(d, lambda x: G(x, "S_m", "u_lat_max"))
        verdict = "model strain better" if lo > 0 else ("u better" if hi < 0 else "inconclusive")
        dc = d[d.conv]
        res[s] = dict(n_materials=int(d.mat_id.nunique()), G=pt, ci95=[lo, hi], verdict=verdict,
                      B={k: {str(P): _B(d, k, P) for P in P_EVAL} for k in ("S_m", "S_d", "u_lat_max", "comb")},
                      S1_Sd_minus_Sm=G(d, "S_d", "S_m"), S1_ci95=boot(d, lambda x: G(x, "S_d", "S_m")),
                      S2_rho_Sm_Sd={str(P): float(spearmanr(d[d.p == P].S_m, d[d.p == P].S_d)[0]) for P in P_EVAL},
                      S3=dict(conv_rate=float(d.conv.mean()), collapsed=int((d.S_m > 0.6).sum()),
                              collapsed_mean_e_meV=float(d[d.S_m > 0.6].e.mean() * 1000) if (d.S_m > 0.6).any() else None),
                      S4_G_converged=G(dc, "S_m", "u_lat_max") if dc.mat_id.nunique() > 20 else None,
                      S5={str(P): _B(d, "comb", P) - max(_B(d, "S_m", P), _B(d, "u_lat_max", P)) for P in P_EVAL})
        print(s, json.dumps(res[s], indent=1))
    json.dump(res, open(ROOT / "research/results/E011_model_strain.json", "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "manifest": manifest()
    elif a == "run": run(int(sys.argv[2]), int(sys.argv[3]))
    elif a == "analyse": analyse()
