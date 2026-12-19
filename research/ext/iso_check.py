"""Calibration-split check of S_iso (definition fixed before OpenCSP is scored)."""
import numpy as np, pandas as pd, glob
from research.ext.common import *
z=pd.concat([pd.DataFrame({k:v for k,v in np.load(p).items()}) for p in sorted(glob.glob(str(EXT/"scores/iso_mace_medium__alex_cal_iso/part*.npz")))])
d=pd.read_parquet(ROOT/"results/singlepoints/mace_mp_0_medium__calibration.parquet"); v=d[d.p==0].set_index("mat_id").vol_pa; d["S"]=1-d.vol_pa/d.mat_id.map(v); d["e"]=(d.E_pred-d.E_dft).abs()/d.natoms
d=d.merge(z,on="uid").merge(pd.read_parquet(ROOT/"results/latent_kaggle/mace_mp_0_medium__calibration__uncertainty.parquet")[["uid","u_lat_max"]],on="uid")
print(len(d),"flags",d.flag.value_counts().to_dict(),"evals",d.k.mean())
for p,g in d.groupby("p"): print(p,len(g),"rho(S_iso,S_dft) %.2f  B(S_iso) %.2f  B(S_dft) %.2f  B(u) %.2f | F: S_iso %.2f S_dft %.2f u %.2f"%(rho(g.S_iso,g.S),rho(g.S_iso,g.e),rho(g.S,g.e),rho(g.u_lat_max,g.e),rho(g.S_iso,g.F_rmse),rho(g.S,g.F_rmse),rho(g.u_lat_max,g.F_rmse)),"median S_iso %.2f S_dft %.2f"%(g.S_iso.median(),g.S.median()))
