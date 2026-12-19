"""Independent re-computation of v9 headline numbers. Reads stored raw outputs only; imports nothing from pbu."""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr
LAN = set("La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu".split()); SP = "results/singlepoints/"
isl = lambda c: bool(LAN & set(c.split("-")))
def load(m, s):
    d = pd.read_parquet(f"{SP}{m}__{s}.parquet", columns=["uid","mat_id","chemsys","p","natoms","E_dft","E_pred","vol_pa","F_rmse","P_pred","P_dft","status"])
    d["e"] = (d.E_pred - d.E_dft).abs()/d.natoms; d["sgn"] = (d.E_pred - d.E_dft)/d.natoms; d["L"] = d.chemsys.map(isl)
    v0 = d[d.p==0].set_index("mat_id").vol_pa; d["S"] = 1 - d.vol_pa/d.mat_id.map(v0); return d
rho = lambda a,b: float(spearmanr(np.nan_to_num(a, posinf=1e300), b)[0])
out = {}
M = load("mace_mp_0_medium","test").merge(pd.read_parquet("results/latent_kaggle/mace_mp_0_medium__test__uncertainty.parquet")[["uid","u_lat_max","v_seed"]], on="uid")
assert len(M)==25480 and M.status.eq("ok").all() and M.uid.is_unique
out["n"] = dict(struct=len(M), mats=M.mat_id.nunique(), chemsys=M.chemsys.nunique(), L_frac=float(M.L.mean()))
for m in ["mace_mp_0_medium","orb_v3_conservative_inf_omat","mattersim_v1_5m"]:
    out["MAE_meV_"+m] = (load(m,"test").groupby("p").e.mean()*1000).round(1).to_dict()
out["B_u_all"] = {p: round(rho(g.u_lat_max,g.e),3) for p,g in M.groupby("p")}
for lab,f in (("N",False),("L",True)):
    out["B_u_"+lab] = {p: round(rho(g.u_lat_max,g.e),3) for p,g in M[M.L==f].groupby("p")}
    out["B_strain_"+lab] = {p: round(rho(g.S,g.e),3) for p,g in M[(M.L==f)&(M.p>0)].groupby("p")}
T = M[M.p>0].copy(); T["ru"]=T.groupby("p").u_lat_max.rank(pct=True); T["rs"]=T.groupby("p").S.rank(pct=True); c=T.e>10
out["catastrophic"]=dict(n=int(c.sum()), mats=int(T[c].mat_id.nunique()), chemsys=int(T[c].chemsys.nunique()), recall_u=float((T[c].ru>.9).mean()), recall_strain=float((T[c].rs>.9).mean()), precision_u=float(c[T.ru>.9].mean()),
   by_p=T[c].groupby("p").size().to_dict(), elements=pd.Series([e for s in T[c].drop_duplicates("mat_id").chemsys for e in s.split("-")]).value_counts().head(8).to_dict())
O = pd.read_parquet("results/singlepoints/orb_v3_conservative_inf_omat__test.parquet", columns=["p","E_dft","E_pred","natoms","F_rmse","confidence_mean_predicted_bin"])
O["e"]=(O.E_pred-O.E_dft).abs()/O.natoms
out["ORB_conf_E"]={p:round(rho(g.confidence_mean_predicted_bin,g.e),3) for p,g in O.groupby("p")}; out["ORB_conf_F"]={p:round(rho(g.confidence_mean_predicted_bin,g.F_rmse),3) for p,g in O.groupby("p")}
X = pd.read_parquet("research/results/e010/e010_mace.parquet"); X["e"]=(X.H_pred-X.H_dft).abs(); X["L"]=X.chemsys.map(isl)
for norm in ("total","per_atom"):
    e = X.e/(X.natoms if norm=="per_atom" else 1)
    out["E010_"+norm]={l:{p:round(rho(g.u_lat_max,e[g.index]),3) for p,g in X[X.L==f].groupby("p")} for l,f in (("N",False),("L",True))}
out["E010_Hdft_median"]=float(X.H_dft.median())
R=pd.concat([pd.read_json(f"research/results/e011/relax_w{i}.jsonl",lines=True) for i in (0,1)]).merge(M[["mat_id","L"]].drop_duplicates(),on="mat_id")
Q=M[M.p.isin([50,100,150])].merge(R.drop(columns=["L","natoms"]),on="mat_id"); Q["Sm"]=[1-r[f"V{int(r.p)}"]/r["V0"] for _,r in Q.iterrows()]
out["E011_G"]={l:float(np.mean([rho(g.Sm,g.e)-rho(g.u_lat_max,g.e) for _,g in Q[Q.L==f].groupby("p")])) for l,f in (("N",False),("L",True))}
out["E011_n"]=int(R.mat_id.nunique())
sp={s:set(pd.read_parquet(f"{SP}mace_mp_0_medium__{s}.parquet",columns=["chemsys"]).chemsys) for s in ("calibration","validation","test")}
out["split_chemsys_overlap"]=[len(sp["calibration"]&sp["test"]),len(sp["validation"]&sp["test"]),len(sp["calibration"]&sp["validation"])]
json.dump(out,open("research/ext/audit/independent_recompute.json","w"),indent=1,default=str)
for k,v in out.items(): print(k,v)
