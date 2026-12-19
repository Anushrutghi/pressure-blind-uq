"""Label-free isotropic model strain. Scale the cell at fixed fractional coordinates until the model's own pressure crosses zero:
S_iso = 1 - V/V0_iso. Uses only the input geometry and the model. Cells still under pressure at MAXX are flagged and use MAXX.
  python research/ext/iso.py <mace_model> <set> [--worker W N]  -> scores/iso_<model>__<set>/part_*.npz"""
import argparse, pickle, time, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import score
STEP, MAXX, MINX, CH = 1.04, 1.04 ** 12, 1.04 ** -6, 100
def solve(f, r):
    def P(x): return -np.trace(f(dict(numbers=r["numbers"], positions=r["positions"] * x, cell=r["cell"] * x))[2]) / 3
    x, p, k = 1.0, P(1.0), 1; p1 = p; up = p > 0
    while True:
        y = x * STEP if up else x / STEP
        if y > MAXX * 1.0001 or y < MINX * 0.9999: return x, p1, k, 1
        q = P(y); k += 1
        if (q <= 0) if up else (q > 0): return float(np.exp(np.log(x) + (np.log(y) - np.log(x)) * p / (p - q))), p1, k, 0      # linear interpolation in ln x
        x, p = y, q
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("model"); ap.add_argument("set"); ap.add_argument("--worker", nargs=2, type=int, default=[0, 1]); ap.add_argument("--threads", type=int, default=2); a = ap.parse_args()
    import torch; torch.set_num_threads(a.threads); rows = pickle.load(open(score.EXT / f"sets/{a.set}.pkl", "rb")); out = score.EXT / f"scores/iso_{a.model}__{a.set}"; out.mkdir(parents=True, exist_ok=True); f = score.model(a.model, False); t0 = time.time()
    for c in range(0, len(rows), CH):
        p = out / f"part_{c//CH:04d}.npz"
        if (c // CH) % a.worker[1] != a.worker[0] or p.exists(): continue
        R = []
        for r in rows[c:c + CH]:
            try: x, p1, k, fl = solve(f, r); R.append((1 - x ** -3, p1, k, fl))
            except Exception: R.append((np.nan, np.nan, 0, 2))
        R = np.array(R); t = out / f"tmp_{a.worker[0]}.npz"; np.savez(t, uid=np.array([r["uid"] for r in rows[c:c + CH]]), S_iso=R[:, 0], P1=R[:, 1], k=R[:, 2], flag=R[:, 3]); t.rename(p); print("iso", a.model, a.set, c + CH, "/", len(rows), f"{time.time()-t0:.0f}s", flush=True)
    print("DONE iso", a.model, a.set, flush=True)
