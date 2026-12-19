"""Index of OMat24-1M test and val splits (labels and composition only; no model). Run: python -m research.ext.omat_index"""
import glob, json, zlib, lmdb, numpy as np, pandas as pd
from ase.data import chemical_symbols as CS
from research.ext.common import ROOT, EXT
R = []
for f in sorted(glob.glob(str(ROOT / "data/raw/omat24_1M/test/rattled*/*.aselmdb")) + glob.glob(str(ROOT / "data/raw/omat24_1M/val/rattled*/*.aselmdb"))):
    with lmdb.open(f, readonly=True, lock=False, subdir=False).begin() as t:
        for k, v in t.cursor():
            if not k.isdigit(): continue
            r = json.loads(zlib.decompress(v)); s = r["stress"]; s = np.asarray(s, float); z = r["numbers"]; R.append((f.split("omat24_1M/")[1], k.decode(), len(z), "-".join(sorted({CS[q] for q in z})), r["energy"], -s[:3].sum() / 3 * 160.21766208 if s.ndim == 1 else -np.trace(s) / 3 * 160.21766208, float(np.sqrt((np.asarray(r["forces"]) ** 2).mean()))))
d = pd.DataFrame(R, columns=["file", "key", "n", "chemsys", "E", "P", "frms"]); d.to_parquet(EXT / "sets/omat_index.parquet"); print(len(d), d.chemsys.nunique(), d.P.describe(percentiles=[.5, .9, .99]).to_dict())
ax = set(json.load(open(ROOT / "configs/splits_v6.json"))["assignment"]); q = d[~d.chemsys.isin(ax) & (d.n <= 40)]; q = q.assign(b=pd.cut(q.P, [-10, 0, 10, 20, 40, 150], labels=False)); print(q.groupby("b").agg(N=("n", "size"), cs=("chemsys", "nunique"), n=("n", "mean"), f=("frms", "median")))
