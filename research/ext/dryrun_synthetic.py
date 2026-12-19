"""SYNTHETIC software test of the E013/E014/E018 analysis code. Random scores; nothing is saved to results/."""
import sys, pickle, numpy as np, pandas as pd, tempfile, shutil
from pathlib import Path
import research.ext.common as C
tmp = Path(tempfile.mkdtemp()); (tmp / "results").mkdir(); real = C.EXT; (tmp / "sets").symlink_to(real / "sets")
for f in ("E014_manifest.csv", "vref_mptrj.json"): shutil.copy(real / "results" / f, tmp / "results" / f)
rng = np.random.default_rng(0)
def fake(m, s):
    r = pickle.load(open(real / f"sets/{s}.pkl", "rb")); n = np.array([len(x["numbers"]) for x in r]); base = pd.read_csv(real / "results/E014_manifest.csv", keep_default_na=False).set_index("uid").E.astype(float) if s == "ocsp" else pd.read_parquet(C.ROOT / "results/singlepoints/mace_mp_0_medium__test.parquet").set_index("uid").E_dft
    u = rng.gamma(2, 1, len(r)); u[:5] = np.inf
    return pd.DataFrame(dict(uid=[x["uid"] for x in r], E=base[[x["uid"] for x in r]].to_numpy() + n * rng.normal(0, .1, len(r)), n=n, u=u, u_mean=u, err="", P=rng.normal(50, 9, len(r)), F=[rng.normal(size=(k, 3)) for k in n]))
C.load_scores = fake; C.EXT = tmp; ob = C.boot_idx; C.boot_idx = lambda g, n, s: ob(g, min(n, 20), s)
w = sys.argv[1]
if w == "e013": import research.ext.e013_analyse
else:
    import research.ext.e014_analyse as A
    def fi(s): r = pickle.load(open(real / f"sets/{s}.pkl", "rb")); return pd.DataFrame(dict(uid=[x["uid"] for x in r], S_iso=rng.random(len(r)), P1=0., k=5., flag=0.))
    A.load_iso = fi; getattr(A, w)()
shutil.rmtree(tmp); print("SYNTHETIC DRY RUN OK", w)
