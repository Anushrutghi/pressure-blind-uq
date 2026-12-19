"""Pre-planned sensitivity (limitations_log, provenance entry): ORB-v3 results excluding the benchmark materials that
appear as sources in OMat24 (val subsets; a lower bound on training overlap). Frozen coefficients; nothing refit.
Run: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python -m pbu.sensitivity_overlap
"""
import json
import numpy as np
from scipy.stats import spearmanr
from . import ROOT, registry
from . import stage2
from .stage2 import load, auroc, _c_score, OUT

M = "orb_v3_conservative_inf_omat"


def main():
    ov = set(json.loads((ROOT / "audit/results/omat24_val_overlap.json").read_text())["overlap_mat_ids"])
    tr = ROOT / "audit/results/omat24_train_overlap.json"
    if SOURCE in ("train_sample", "union"):
        t = set(json.loads(tr.read_text())["overlap_train_sample_ids"])
        ov = t if SOURCE == "train_sample" else ov | t
    fz = json.loads((OUT / "freeze.json").read_text()); cfz = fz["C_T1"][M]; best = fz["best_baseline"][M]
    out = {"overlap_source": SOURCE, "n_overlap_materials": len(ov)}
    # gate (calibration): B(P) for u_orbconf, all vs excluding overlap
    cal = load(M, "calibration"); cal = cal[cal.fabs.notna()]
    for tag, d in (("all", cal), ("excl_overlap", cal[~cal.mat_id.isin(ov)])):
        B = {float(p): float(spearmanr(g.u_orbconf, g.dE_pa.abs()).statistic) for p, g in d.groupby("p")}
        out[f"gate_B_{tag}"] = B; out[f"gate_n_{tag}"] = int(len(d))
    # R2 (test)
    t = load(M, "test"); t = t[t.fabs.notna()].reset_index(drop=True)
    for tag, d in (("all", t), ("excl_overlap", t[~t.mat_id.isin(ov)].reset_index(drop=True))):
        y = d.fabs.to_numpy(); C = _c_score(d, cfz); Bv = d[best].to_numpy(float)
        g = d.chemsys.to_numpy(); uq = np.unique(g); idx = {k: np.flatnonzero(g == k) for k in uq}
        rng = np.random.default_rng(0); diffs = []
        for _ in range(2000):
            pk = np.concatenate([idx[k] for k in rng.choice(uq, len(uq))]); diffs.append(auroc(y[pk], C[pk]) - auroc(y[pk], Bv[pk]))
        out[f"r2_{tag}"] = dict(n=int(len(d)), auroc_base=auroc(y, Bv), auroc_C=auroc(y, C), delta=auroc(y, C) - auroc(y, Bv),
                                ci=[float(np.nanpercentile(diffs, 2.5)), float(np.nanpercentile(diffs, 97.5))],
                                per_pressure={float(p): [auroc(gg.fabs.to_numpy(), gg[best].to_numpy(float)),
                                                         auroc(gg.fabs.to_numpy(), _c_score(gg, cfz))] for p, gg in d.groupby("p")})
    t["seen"] = t.mat_id.isin(ov)
    out["error_seen_vs_unseen_test"] = {float(p): dict(
        mae_seen_meV=1000 * float(g[g.seen].dE_pa.abs().mean()), mae_unseen_meV=1000 * float(g[~g.seen].dE_pa.abs().mean()),
        median_seen_meV=1000 * float(g[g.seen].dE_pa.median()), median_unseen_meV=1000 * float(g[~g.seen].dE_pa.median()),
        n_seen=int(g.seen.sum()), n_unseen=int((~g.seen).sum())) for p, g in t.groupby("p")}
    (OUT / f"sensitivity_omat24_overlap{'' if SOURCE == 'val' else '_' + SOURCE}.json").write_text(json.dumps(out, indent=2))
    registry.log("run", stage=3, task="sensitivity_omat24_overlap", model=M, split_id="calibration+test",
                 output=f"results/stage2/sensitivity_omat24_overlap_{SOURCE}.json", note="pre-planned in limitations_log provenance entry", status="ok")
    print(json.dumps({k: v for k, v in out.items() if "per_pressure" not in str(v)[:20]}, indent=1)[:3000])


if __name__ == "__main__":
    import sys
    SOURCE = sys.argv[1] if len(sys.argv) > 1 else "val"
    main()
