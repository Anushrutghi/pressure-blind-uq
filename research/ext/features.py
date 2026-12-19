"""Label-free composition features. V_ref: per-element atomic volumes by NNLS on the 5,000 MPtrj reference frames (near-ambient)."""
import pickle, json, numpy as np
from scipy.optimize import nnls
from research.ext.common import EXT
def comp(nums_list, Z=np.arange(1, 119)):
    M = np.zeros((len(nums_list), 119))
    for i, n in enumerate(nums_list): np.add.at(M[i], np.asarray(n, int), 1.0)
    return M
def vref():
    f = EXT / "results/vref_mptrj.json"
    if f.exists(): return np.array(json.load(open(f))["v"])
    r = pickle.load(open(EXT / "sets/mptrj_ref.pkl", "rb")); M = comp([x["numbers"] for x in r]); V = np.array([abs(np.linalg.det(x["cell"])) for x in r]); n = M.sum(1)
    v = nnls(M / n[:, None], V / n)[0]; v[M.sum(0) == 0] = np.nan; v[v == 0] = np.nan
    json.dump(dict(note="A^3/atom, NNLS on MPtrj reference frames; NaN = element absent or zero", v=v.tolist()), open(f, "w")); return v
def S_comp(nums_list, vol_pa):
    """1 - V/V_ref(composition). Elements without a reference use the median element volume."""
    v = vref(); v = np.where(np.isnan(v), np.nanmedian(v), v); M = comp(nums_list); return 1 - np.asarray(vol_pa) / ((M @ v) / M.sum(1))
