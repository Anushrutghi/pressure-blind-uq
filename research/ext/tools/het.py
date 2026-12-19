import sys; sys.path.insert(0,'.')
import pickle,numpy as np,pandas as pd
from research.ext.common import *; from research.ext.features import comp; from research.ext.e014_analyse import fit_offsets
P=lambda n:{r["uid"]:r["numbers"] for r in pickle.load(open(EXT/f"sets/{n}.pkl","rb"))}
# OpenCSP: label-permutation control, strata, error relation
M=pd.read_csv(EXT/"results/E014_manifest.csv",keep_default_na=False).set_index("uid"); n=P("ocsp"); c,g=load_scores("chgnet","ocsp").set_index("uid"),load_scores("mace_medium","ocsp").set_index("uid"); s,l=(load_scores(f"mace_{q}","ocsp").set_index("uid") for q in("small","large"))
def al(y):
    o=[u for u in M.index[M.set=="offset"] if u in y.index and np.isfinite(y[u])]; C=comp([n[u] for u in o]); ok=(C>0).sum(0)>=5; k=(C[:,~ok]==0).all(1); w=np.zeros(119); w[ok]=fit_offsets((C/C.sum(1,keepdims=True))[k][:,ok],y[o].to_numpy()[k],"huber"); D=comp([n[u] for u in T.uid]); return T.uid.map(y).to_numpy()-D@w/D.sum(1)
T=pd.read_parquet(EXT/"results/E014_test_rows.parquet"); E=M.E.astype(float)/M.n
eM,eC=al(g.E/g.n-E.reindex(g.index)),al(c.E/c.n-E.reindex(c.index)); d=al(c.E/c.n-g.E/g.n); dS,dL=al(s.E/s.n-g.E/g.n),al(l.E/l.n-g.E/g.n)
T["u0"]=np.isinf(T.u); B=lambda v,e,m=None:round(float(np.mean([rho(v[(T.bin==b)&(True if m is None else m)],e[(T.bin==b)&(True if m is None else m)]) for b in range(5)])),3)
print("n",len(T),"median |e| MACE",np.nanmedian(abs(eM)),"CHGNet",np.nanmedian(abs(eC))); print("my e vs stored e",np.nanmax(abs(abs(eM)-T.e)))
cov=~T.u0.to_numpy()
for nm,v in(("CHGNet",d),("small",dS),("large",dL)): print(nm,"disagreement vs MACE-medium error: all",B(abs(v),abs(eM)),"covered",B(abs(v),abs(eM),cov),"| median size",round(np.nanmedian(abs(v)),3))
print("CHGNet disagreement vs CHGNet error covered",B(abs(d),abs(eC),cov)); print("signed error corr MACE-CHGNet",rho(eM[cov],eC[cov]),"MACE-small",rho(eM[cov],al(s.E/s.n-E.reindex(s.index))[cov]),"MACE-large",rho(eM[cov],al(l.E/l.n-E.reindex(l.index))[cov]))
print("mean signed: MACE",np.nanmean(eM[cov]),"CHGNet",np.nanmean(eC[cov])); sv=cov&(abs(eM)>1); print("severe",sv.sum(),"CHGNet also >1:",(abs(eC)[sv]>1).mean(),"MACE sign",np.mean(eM[sv]>0),"CHG sign",np.mean(eC[sv]>0))
print("by bin covered",[round(rho(abs(d)[cov&(T.bin==b)],abs(eM)[cov&(T.bin==b)]),2) for b in range(5)])
# Alexandria: same comparison
a=pd.read_parquet(ROOT/"results/singlepoints/mace_mp_0_medium__test.parquet",columns=["uid","chemsys","p","natoms","E_dft","E_pred"]); 
for m in("chgnet","mace_small","mace_large"): a=a.merge(load_scores(m,"alex_test")[["uid","E"]].rename(columns={"E":m}),on="uid")
a=a[a.p>0]; N=a.natoms; a["e"]=(a.E_pred-a.E_dft).abs()/N; a["het"]=(a.chgnet-a.E_pred).abs()/N; a["ens"]=np.std([a.E_pred/N,a.mace_small/N,a.mace_large/N],axis=0,ddof=1)
f=lambda s:round(float(np.mean([rho(x[s],x.e) for _,x in a.groupby("p")])),3); r=lambda s,t:round(float(np.mean([((x.e>x.e.quantile(.95))&(x[s]>=x[s].quantile(.9))).sum()/(x.e>x.e.quantile(.95)).sum() for _,x in a.groupby("p")])),3)
print("Alexandria",len(a),"het",f("het"),"ens",f("ens"),"| worst5% recall at 10%: het",r("het",0),"ens",r("ens",0))
