"""Exploratory (post-hoc, after v8 review): robustness of the catastrophic-tail recall of MACE-MP-0 u_lat (test split, 25-150 GPa).
Output: research/results/tail_robustness.json. Run: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python research/audit/tail_robustness.py"""
import json, numpy as np, pandas as pd
from collections import Counter
from pymatgen.core import Element
from pbu import ROOT
from pbu.stage2 import load
from pbu.research_v7 import chem_prior

t = load('mace_mp_0_medium', 'test'); t = t[t.dE_pa.notna()].copy(); t['e'] = t.dE_pa.abs()
ca = load('mace_mp_0_medium', 'calibration'); ca = ca[ca.dE_pa.notna()]
v0 = t[t.p == 0].set_index('mat_id').vol_pa; t['strain'] = 1 - t.vol_pa / t.mat_id.map(v0); t['lookup'] = chem_prior(ca, t)
ref = np.load(ROOT / 'results/latent_kaggle/mace_ref.npz'); cnt = Counter(ref['Z'].tolist())
t['element_rarity'] = t.chemsys.map(lambda cs: -min(cnt.get(Element(x).Z, 0) for x in cs.split('-')))
t = t[t.p > 0]


def recall(d, col, thr, frac):
    hit = ev = 0
    for _, s in d.groupby('p'):
        k = int(frac * len(s)); x = np.nan_to_num(s[col].to_numpy(float), posinf=1e300); y = (s.e > thr).to_numpy()
        hit += y[np.argsort(-x, kind='stable')[:k]].sum(); ev += y.sum()
    return float(hit / ev) if ev else None


cols = ('u_lat_max', 'strain', 'lookup', 'delta_max_mptrj', 'element_rarity')
cat = t[t.e > 10]
out = dict(analysis_label='exploratory (post-hoc)', events_gt10eV=len(cat), materials=int(cat.mat_id.nunique()), chemsys=int(cat.chemsys.nunique()),
           n_inf_among_events=int(np.isinf(cat.u_lat_max).sum()),
           recall={c: {f'{thr}eV_top{int(f*100)}': recall(t, c, thr, f) for thr in (1, 5, 10) for f in (0.05, 0.1, 0.2)} for c in cols})
rng = np.random.default_rng(20261222); cs = t.chemsys.unique(); g = {c: x for c, x in t.groupby('chemsys')}; v = {c: [] for c in cols}
for _ in range(1000):
    d = pd.concat([g[c] for c in rng.choice(cs, len(cs))])
    for c in cols: v[c].append(recall(d, c, 10, 0.1))
out['ci95_10eV_top10'] = {c: [float(np.nanquantile(np.array(x, float), q)) for q in (0.025, 0.975)] for c, x in v.items()}
json.dump(out, open(ROOT / 'research/results/tail_robustness.json', 'w'), indent=1); print(json.dumps(out['ci95_10eV_top10']))
