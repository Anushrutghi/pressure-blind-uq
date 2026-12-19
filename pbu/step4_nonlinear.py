"""Post-hoc sensitivity (after v8 review, major issue "linear rank model may understate a tail-valued score"):
repeat the strain-only incremental test (pbu/step4_f1only.py) with gradient-boosted trees instead of linear/logistic models.
Same data, splits, rank transform, bootstrap (1,000 grouped resamples) and seed. MACE-MP-0 only. Exploratory.
Run: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python -m pbu.step4_nonlinear
"""
import json
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from . import ROOT
from . import step4_info as S
from .research_v7 import chem_prior

S.LinearRegression = lambda: HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, random_state=0)
S.LogisticRegression = lambda max_iter=1000: HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, random_state=0)
S.MODELS = {"M_u": ["u"], "M_F1": ["F1"], "M_F1+u": ["F1", "u"], "M_LK": ["LK"], "M_F1+u+LK": ["F1", "u", "LK"]}
S.INCS = {"u_beyond_F1": ("M_F1+u", "M_F1"), "F1_beyond_u": ("M_F1+u", "M_u"), "labels_beyond_F1+u": ("M_F1+u+LK", "M_F1+u")}


def main():
    res = dict(analysis_label="exploratory; post-hoc nonlinear sensitivity of D4.1", seed=S.SEED, n_boot=S.NB)
    model = S.MACE
    ca, te = S.frame(model, "calibration"), S.frame(model, "test")
    ca["LK"] = S.lookup_cross(ca); te["LK"] = chem_prior(ca, te)
    R = {}
    for s, f in (("A", lambda d: d), ("N", lambda d: d[~d.lan]), ("L", lambda d: d[d.lan])):
        R[s] = dict(DE=S.incremental(f(ca).copy(), f(te).copy(), f"nonlinear mace {s}"))
    res[model] = R
    json.dump(res, open(ROOT / "research/results/STEP4_nonlinear.json", "w"), indent=1, default=float)
    print("written")


if __name__ == "__main__":
    main()
