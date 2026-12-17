"""Step 4 post-hoc validity correction (recorded as deviation D4.1 in research/STEP4_RESULTS.md).

Problem identified after the main step-4 run was launched, before this variant was computed: F2 = |P_pred - P_target|
is evaluated at the DFT-relaxed geometry. In a practical workflow the structure is relaxed with the model itself, where
P_pred = P_target by construction, so F2 is unavailable in practice. F1 (strain) can be obtained from the model's own
relaxation. This script repeats the incremental test with F1 only: M_F1, M_F1+u (and M_F1+u+LK for the label value).
Same data, splits, rank transform, models, bootstrap (1,000 grouped resamples) and seed as pbu/step4_info.py.
Run: PBU_LATENT_DIR=latent_kaggle PYTHONPATH=. .venv/bin/python -m pbu.step4_f1only
"""
import json
from . import ROOT
from . import step4_info as S
from .research_v7 import chem_prior

S.MODELS = {"M_u": ["u"], "M_F1": ["F1"], "M_F1+u": ["F1", "u"], "M_LK": ["LK"], "M_F1+u+LK": ["F1", "u", "LK"]}
S.INCS = {"u_beyond_F1": ("M_F1+u", "M_F1"), "F1_beyond_u": ("M_F1+u", "M_u"), "labels_beyond_F1+u": ("M_F1+u+LK", "M_F1+u")}


def main():
    res = dict(analysis_label="exploratory; post-hoc validity correction (deviation D4.1)", seed=S.SEED, n_boot=S.NB)
    for model in (S.MACE, S.ORB):
        ca, te = S.frame(model, "calibration"), S.frame(model, "test")
        ca["LK"] = S.lookup_cross(ca); te["LK"] = chem_prior(ca, te)
        R = {}
        for s, f in (("A", lambda d: d), ("N", lambda d: d[~d.lan]), ("L", lambda d: d[d.lan])):
            c_s, t_s = f(ca).copy(), f(te).copy()
            R[s] = dict(DE=S.incremental(c_s, t_s, f"F1only {model[:4]} {s}"))
            R[s]["coherence"] = {k: S.coherent(v) for k, v in R[s]["DE"]["increments"].items()}
        res[model] = R
    json.dump(res, open(ROOT / "research/results/STEP4_f1only.json", "w"), indent=1, default=float)
    print("written research/results/STEP4_f1only.json")


if __name__ == "__main__":
    main()
