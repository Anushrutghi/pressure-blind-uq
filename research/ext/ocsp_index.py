"""Index OpenCSP directly from the tar (no extraction). DFT labels and geometry only; no model is involved."""
import tarfile, io, re, pickle, numpy as np, pandas as pd
from research.ext.common import ROOT, EXT
def main():
    R = {}; T = tarfile.open(ROOT / "data/raw/opencsp/opencsp.tar"); G = {}
    for m in T:
        if not m.isfile(): continue
        d, f = m.name.rsplit("/", 1)
        if f.endswith(".npy"): G.setdefault(d, {})[f] = np.load(io.BytesIO(T.extractfile(m).read()), allow_pickle=False)
        elif f.endswith(".raw"): R.setdefault(d, {})[f] = T.extractfile(m).read().decode()
    rows = []
    for d, g in G.items():
        r = R.get(d.rsplit("/", 1)[0], {})
        if "energy.npy" not in g or "type_map.raw" not in r: print("skip", d, sorted(g), sorted(r), len(g.get("energy.npy", []))); continue
        tm = np.array(r["type_map.raw"].split()); t = g["real_atom_types.npy"]; n = t.shape[1]; V = np.abs(np.linalg.det(g["box.npy"].reshape(-1, 3, 3).astype(float)))
        P = np.trace(g["virial.npy"].reshape(-1, 3, 3).astype(float), axis1=1, axis2=2) / 3 / V * 160.21766208
        for i in range(len(t)):
            el, c = np.unique(tm[t[i]], return_counts=True); rows.append((d, i, n, "-".join(el), "".join(f"{e}{k}" for e, k in zip(el, c // np.gcd.reduce(c))), float(np.ravel(g["energy.npy"])[i]), P[i], V[i] / n, float(np.abs(g["force.npy"][i]).max())))
    df = pd.DataFrame(rows, columns=["dir", "i", "n", "chemsys", "formula", "E", "P", "vol_pa", "fmax"]); df.to_parquet(EXT / "sets/ocsp_index.parquet"); return df
if __name__ == "__main__":
    df = main(); print(len(df)); df["src"] = df.dir.str.replace(r"\d+", "#", regex=True).str.split("/").str[:2].str.join("/")
    print(df.groupby("src").agg(N=("n", "size"), n=("n", "mean"), P05=("P", lambda x: x.quantile(.05)), P50=("P", "median"), P95=("P", lambda x: x.quantile(.95)), f50=("fmax", "median"), cs=("chemsys", "nunique")).sort_values("N", ascending=False).head(50).to_string())
    print(df[["n", "P", "vol_pa", "fmax"]].describe(percentiles=[.01, .05, .5, .95, .99]).to_string()); print("chemsys", df.chemsys.nunique(), "formulas", df.formula.nunique(), df.chemsys.str.count("-").add(1).value_counts().to_dict())
