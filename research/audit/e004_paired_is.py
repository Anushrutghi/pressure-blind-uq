"""Paired interval-score difference for the E004 transfer test (v8 review / v9 audit V13): pre-registered scale minus each
comparator, at unseen pressures 125-150 GPa (test), with a chemsys-grouped bootstrap (1,000; seed 20261224). Uses the tagged
E004 functions unchanged. Exploratory. Output: research/results/e004_paired_is.json"""
import json, numpy as np
from pbu import ROOT
from pbu.e004_extrap import frame as eframe, fit_scales, scale, ALPHA
from pbu.revision import _fz, MACE, ORB
from pbu.revision2 import conformal_q
SEL = {MACE: "dev_feat", ORB: "dev"}; fz = _fz(); out = {}
for model in (MACE, ORB):
    cal = eframe(model, "calibration", fz); val = eframe(model, "validation", fz); ev = eframe(model, "test", fz)
    cal_f = cal[cal.p <= 100]; val_f = val[val.p <= 100]; models, iso = fit_scales(cal_f)
    un = ev.p.to_numpy() > 100; e = ev.e.to_numpy()[un]; g = ev.chemsys.to_numpy()[un]; IS = {}
    for k in ("const", "iso_u", "nearest_bin", "lin_P", "feat", "feat_noP", "dev", "dev_feat"):
        vv = val_f[val_f.p == 100] if k == "nearest_bin" else val_f
        up = (conformal_q(vv.e.to_numpy() / scale(models, iso, vv, k)) * scale(models, iso, ev, k))[un]
        IS[k] = 1000 * (up + (1 / ALPHA) * np.clip(e - up, 0, None))
    cs = np.unique(g); idx = {c: np.flatnonzero(g == c) for c in cs}; rng = np.random.default_rng(20261224)
    boots = [np.concatenate([idx[c] for c in rng.choice(cs, len(cs))]) for _ in range(1000)]
    r = {}
    for k in IS:
        if k == SEL[model]: continue
        d = IS[SEL[model]] - IS[k]; bs = [d[b].mean() for b in boots]
        r[k] = dict(mean_diff_meV=float(d.mean()), ci95=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))])
    out[model] = dict(selected=SEL[model], vs=r)
json.dump(out, open(ROOT / "research/results/e004_paired_is.json", "w"), indent=1)
for m, v in out.items(): print(m, v["selected"], {k: (round(x["mean_diff_meV"]), [round(y) for y in x["ci95"]]) for k, x in v["vs"].items()})
