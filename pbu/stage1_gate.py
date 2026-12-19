"""Stage 1 gate (pre-registered in limitations_log.md, 2026-12-16). CALIBRATION split only.

B(b) = Spearman(u, |ΔE/atom|) within pressure bin b.
PASS for (model, u, experiment) iff Spearman_b(b, B(b)) < 0 AND B(150)-B(0) < 0 with a
grouped-bootstrap (chemsys, 2000) 95% CI excluding 0.
Stage 1 passes iff >= 1 model passes on BOTH E2 and E1 for >= 1 of its pre-registered u.

Usage: python -m pbu.stage1_gate
Output: results/pilot/stage1_gate.json, results/pilot/stage1_blindness_by_pressure.csv
"""
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import ROOT, registry

SP = ROOT / "results" / "singlepoints"
P_BINS = [0.0, 25.0, 50.0, 75.0, 100.0, 125.0, 150.0]
N_BOOT = 2000


def _orb_conf(df):
    k = np.arange(50)

    def red(js):
        if js is None:
            return np.nan
        p = np.array(json.loads(js))
        return float((p @ k).max())
    return df.confidence_per_atom.map(red)


def load_model_tables():
    tabs = {}
    mace = SP / "mace_mp_0_medium__calibration.parquet"
    import os
    lat_dir = os.environ.get("PBU_LATENT_DIR", "latent")   # "latent" (laptop) or "latent_kaggle"
    lat = ROOT / "results" / lat_dir / "mace_mp_0_medium__calibration__uncertainty.parquet"
    if mace.exists() and lat.exists():
        d = pd.read_parquet(mace).merge(pd.read_parquet(lat)[["uid", "u_lat_max", "v_seed"]], on="uid", how="left")
        tabs["mace_mp_0_medium"] = (d, ["u_lat_max", "v_seed"])
    orb = SP / "orb_v3_conservative_inf_omat__calibration.parquet"
    if orb.exists():
        d = pd.read_parquet(orb)
        d["u_orbconf"] = _orb_conf(d)
        tabs["orb_v3_conservative_inf_omat"] = (d.drop(columns=["confidence_per_atom", "confidence_predicted_bins"]), ["u_orbconf"])
    return tabs


def add_offset_corrected(d):
    """Secondary label (user decision b): per-element reference corrections fitted on calibration 0 GPa ok rows only."""
    from .data import load_records
    comp = {}
    for r in load_records():
        z, c = np.unique(r.numbers, return_counts=True)
        comp[r.uid] = dict(zip(z.tolist(), (c / c.sum()).tolist()))
    els = sorted({z for v in comp.values() for z in v})
    X = np.array([[comp[u].get(z, 0.0) for z in els] for u in d.uid])
    fit = (d.p == 0.0).to_numpy() & (d.get("status", "ok") == "ok").to_numpy() & np.isfinite(d.dE_pa.to_numpy())
    mu, *_ = np.linalg.lstsq(X[fit], d.dE_pa.to_numpy()[fit], rcond=None)
    d = d.copy()
    d["dE_pa_ref"] = d.dE_pa.to_numpy() - X @ mu
    return d, dict(zip(els, mu.tolist()))


def _B(u, err):
    m = np.isfinite(err) & ~np.isnan(u)
    if m.sum() < 10:
        return np.nan
    return float(spearmanr(u[m], err[m]).statistic)


def evaluate(d, ucol, label, ecol="dE_pa"):
    d = d.copy()
    d["abs_err"] = d[ecol].abs()
    d["status"] = d.get("status", "ok")
    res = {"n_total": int(len(d)), "n_model_failed": int((d.status == "failed").sum()),
           "n_u_missing": int(d[ucol].isna().sum())}
    B = {p: _B(d.loc[d.p == p, ucol].to_numpy(float), d.loc[d.p == p, "abs_err"].to_numpy(float)) for p in P_BINS}
    res["B_by_pressure"] = B
    bs = [b for b in P_BINS if np.isfinite(B[b])]
    res["trend_spearman"] = float(spearmanr(bs, [B[b] for b in bs]).statistic) if len(bs) >= 3 else np.nan
    res["B150_minus_B0"] = B[150.0] - B[0.0]
    # grouped bootstrap by chemsys
    d0, d150 = d[d.p == 0.0], d[d.p == 150.0]
    cs = np.array(sorted(set(d0.chemsys) | set(d150.chemsys)))
    # Same resamples as the original pandas version (same rng, same group order, same row order), on index arrays.
    u0, e0 = d0[ucol].to_numpy(float), d0.abs_err.to_numpy(float)
    u150, e150 = d150[ucol].to_numpy(float), d150.abs_err.to_numpy(float)
    i0 = {c: np.flatnonzero(d0.chemsys.to_numpy() == c) for c in d0.chemsys.unique()}
    i150 = {c: np.flatnonzero(d150.chemsys.to_numpy() == c) for c in d150.chemsys.unique()}
    rng = np.random.default_rng(0); diffs = []
    for _ in range(N_BOOT):
        pick = rng.choice(cs, size=len(cs), replace=True)
        a = np.concatenate([i0[c] for c in pick if c in i0]); b = np.concatenate([i150[c] for c in pick if c in i150])
        diffs.append(_B(u150[b], e150[b]) - _B(u0[a], e0[a]))
    lo, hi = np.nanpercentile(diffs, [2.5, 97.5])
    res["B150_minus_B0_CI95"] = [float(lo), float(hi)]
    res["PASS"] = bool(res["trend_spearman"] < 0 and hi < 0)
    res["experiment"] = label
    return res


def main():
    tabs = load_model_tables()
    e1_path = ROOT / "results" / "e1" / "e1_flags__calibration.parquet"
    e1 = pd.read_parquet(e1_path) if e1_path.exists() else None
    out, rows = {}, []
    mus = {}
    for model, (d, ucols) in tabs.items():
        d, mus[model] = add_offset_corrected(d)
        for u in ucols:
            for label, sub in [("E2", d)] + ([("E1", d.merge(e1[e1.e1_member][["uid"]], on="uid"))] if e1 is not None else []):
                for ecol, lab in (("dE_pa", "primary"), ("dE_pa_ref", "offset_corrected")):
                    r = evaluate(sub, u, label, ecol)
                    key = f"{model}|{u}|{label}" + ("" if lab == "primary" else "|offset_corrected")
                    out[key] = r
                    for p, b in r["B_by_pressure"].items():
                        rows.append(dict(model=model, u=u, experiment=label, label=lab, p=p, B=b))
                    print(model, u, label, lab, "PASS" if r["PASS"] else "fail", {k: round(v, 3) for k, v in r["B_by_pressure"].items()},
                          "trend", round(r["trend_spearman"], 3), "ΔB CI", np.round(r["B150_minus_B0_CI95"], 3))
    stage_pass = any(out.get(f"{m}|{u}|E2", {}).get("PASS") and out.get(f"{m}|{u}|E1", {}).get("PASS")
                     for m, (_, us) in tabs.items() for u in us)
    summary = {"stage1_pass": bool(stage_pass), "e1_available": e1 is not None, "models": list(tabs), "results": out,
               "note": "Calibration split only; gate decision, not confirmatory evidence. Verdict uses the primary label.",
               "offset_mu_eV_per_atom_by_Z": mus}
    (ROOT / "results" / "pilot").mkdir(parents=True, exist_ok=True)
    import os
    tag = "" if os.environ.get("PBU_LATENT_DIR", "latent") == "latent" else "__" + os.environ["PBU_LATENT_DIR"]
    summary["latent_source"] = os.environ.get("PBU_LATENT_DIR", "latent")
    (ROOT / "results" / "pilot" / f"stage1_gate{tag}.json").write_text(json.dumps(summary, indent=2, default=float))
    pd.DataFrame(rows).to_csv(ROOT / "results" / "pilot" / f"stage1_blindness_by_pressure{tag}.csv", index=False)
    registry.log("run", stage=1, task="stage1_gate", split_id="calibration", models=list(tabs), e1_available=e1 is not None,
                 latent_source=summary["latent_source"],
                 stage1_pass=bool(stage_pass), output="results/pilot/stage1_gate.json", status="ok")
    print("STAGE 1 GATE:", "PASS" if stage_pass else "FAIL", "(E1 available)" if e1 is not None else "(E1 not yet computed)")


if __name__ == "__main__":
    main()
