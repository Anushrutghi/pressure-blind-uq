"""E022: calibration under shift (exploratory, stored predictions). 90% split-conformal intervals on |energy error| of MACE-MP-0 medium.
Run: python -m research.ext.e022_calibration"""
import json, numpy as np, pandas as pd, warnings
from sklearn.isotonic import IsotonicRegression
from research.ext.common import *
warnings.filterwarnings("ignore"); A = .1; res = {"label": "exploratory"}
def alex(s):
    d = pd.read_parquet(ROOT / f"results/singlepoints/mace_mp_0_medium__{s}.parquet").merge(pd.read_parquet(ROOT / f"results/latent_kaggle/mace_mp_0_medium__{s}__uncertainty.parquet")[["uid", "u_lat_max"]], on="uid"); d["e"] = (d.E_pred - d.E_dft).abs() / d.natoms; d["u"] = d.u_lat_max; d["L"] = d.chemsys.map(is_lan); d["g"] = d.p; return d[["uid", "chemsys", "e", "u", "L", "g"]].dropna(subset=["e"])
def ocsp():
    M = pd.read_csv(EXT / "results/E014_manifest.csv", keep_default_na=False); t = pd.read_parquet(EXT / "results/E014_test_rows.parquet")[["uid", "chemsys", "e", "u", "L", "bin", "u_ens"]].rename(columns={"u_ens": "ens"}); q = pd.read_parquet(EXT / "results/E019_rows.parquet")[["uid", "chemsys", "e", "u", "L", "bin", "ens"]]
    for d in (t, q): d["g"] = d.bin * 25.; d["flag"] = np.isinf(d.u)          # bins matched to 0, 25, ..., 100 GPa of Alexandria
    return t, q
def qhat(x): n = len(x); k = int(np.ceil((n + 1) * (1 - A))); return np.inf if k > n else np.sort(x)[k - 1]
class Cal:
    """scale: None = constant width; else column whose isotonic map to |error| scales the interval (fitted on half of the data)."""
    def __init__(s, d, groups=(), scale=None):
        s.gr, s.scale = list(groups), scale; c = d
        if scale:
            f = np.random.default_rng(7).random(len(d)) < .5; v = np.nan_to_num(d[scale].to_numpy(float), posinf=1e9); s.iso = IsotonicRegression(out_of_bounds="clip").fit(v[f], np.minimum(d.e[f], d.e[f].quantile(.99))); c = d[~f]
        w = c.e / s.sc(c); s.q = {k: qhat(x.to_numpy()) for k, x in w.groupby([c[g] for g in s.gr])} if s.gr else qhat(w.to_numpy())
    def sc(s, d): return np.maximum(s.iso.predict(np.nan_to_num(d[s.scale].to_numpy(float), posinf=1e9)), 1e-3) if s.scale else np.ones(len(d))
    def width(s, d):
        if not s.gr: return s.q * s.sc(d)
        K = list(zip(*[d[g] for g in s.gr])) if len(s.gr) > 1 else list(d[s.gr[0]]); return np.array([s.q.get(k, s.q.get((k,), np.nan)) for k in K]) * s.sc(d)
def ev(d, w, sub=("g", "L")):
    c = d.e.to_numpy() <= w; IS = 2 * w + 2 / A * np.maximum(d.e - w, 0); G = [c[(x)].mean() for x in d.reset_index(drop=True).groupby(list(sub)).indices.values() if len(x) >= 50]; b = [c[i].mean() for i in boot_idx(d.chemsys, 300, 1)]
    return dict(coverage=float(c.mean()), ci95=ci(b), worst_subgroup=float(min(G)), median_halfwidth=float(np.median(w)), mean_IS=float(IS.mean()), median_IS=float(IS.median()), n=len(d))
ca, va, te = alex("calibration"), alex("validation"), alex("test"); ca = pd.concat([ca, va]); SCH = {"global": (), "pressure": ("g",), "chemistry": ("L",), "pressure x chemistry": ("g", "L")}
res["alexandria"] = {f"{k} | {s or 'constant'}": ev(te, Cal(ca, g, s).width(te)) for k, g in SCH.items() for s in (None, "u")}
wb = ROOT / "research/results/wbm/wbm_test_mace.parquet"
t14, t19 = ocsp(); low = ca[ca.g <= 100]
res["alexandria -> OpenCSP (E019)"] = {f"{k} | {s or 'constant'}": ev(t19, Cal(low, g, s).width(t19)) for k, g in SCH.items() for s in (None, "u")}
res["OpenCSP E014 -> E019 (new systems)"] = {f"{k} | {s or 'constant'}": ev(t19, Cal(t14, g, s).width(t19)) for k, g in {**SCH, "missing element": ("flag",)}.items() for s in (None, "u", "ens")}
R = {}
for n in (50, 100, 200, 500, 1000):                            # local recalibration with n labels drawn from E019; evaluated on the rest
    v = {s or "constant": [] for s in (None, "ens")}
    for r in range(100):
        p = np.random.default_rng(1000 + r).permutation(len(t19)); a, b = t19.iloc[p[:n]], t19.iloc[p[n:]]
        for s in v:
            z = np.ones(len(t19)) if s == "constant" else np.maximum(Cal(t14, (), "ens").sc(t19), 1e-3); w = qhat((a.e / z[p[:n]]).to_numpy()) * z[p[n:]]; v[s].append(((b.e.to_numpy() <= w).mean(), np.median(w)))
    R[n] = {s: dict(mean_coverage=float(np.mean([x[0] for x in q])), p5=float(np.quantile([x[0] for x in q], .05)), median_halfwidth=float(np.median([x[1] for x in q]))) for s, q in v.items()}
res["local recalibration"] = R
def stream(g, seed):
    r = np.random.default_rng(seed); a, b = te[te.g <= 100].sample(2500, random_state=seed), t19.sample(2500, random_state=seed); e = np.r_[a.e, b.e]; c = np.sort(low.e.to_numpy()); al, hit = A, []
    for x in e: w = c[-1] * 10 if al <= 0 else 0. if al >= 1 else np.quantile(c, 1 - al); h = x <= w; hit.append(h); al += g * (A - (not h))
    return np.array(hit, float)
res["sequential switch Alexandria -> OpenCSP"] = {str(g): (lambda H: dict(before=float(H[:, :2500].mean()), first_200_after=float(H[:, 2500:2700].mean()), rest=float(H[:, 2700:].mean())))(np.array([stream(g, s) for s in range(20)])) for g in (0., .005, .02, .05)}
json.dump(res, open(EXT / "results/E022.json", "w"), indent=1, default=float)
for k, v in res.items():
    if isinstance(v, dict): print("\n##", k); print(pd.DataFrame(v).T.map(lambda x: np.round(x, 3) if isinstance(x, (float, list)) else x).to_string())
