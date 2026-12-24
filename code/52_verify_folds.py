#!/usr/bin/env python3
"""Verify that the registered scan's frozen fold assignment can be reproduced."""
import numpy as np, pandas as pd
ROOT="/mnt/project-files/paperb/build"; DATA,OUT=f"{ROOT}/data",f"{ROOT}/out"
SEED_SCAN, FOLDS, BOOT, RIDGE = 20261223, 5, 2000, 1e-6

def ofold_pred(X,y,folds):
    p=np.zeros_like(y)
    for f in range(FOLDS):
        tr,te=folds!=f,folds==f; Xt=X[tr]
        A=Xt.T@Xt+RIDGE*np.eye(X.shape[1])
        p[te]=X[te]@np.linalg.solve(A,Xt.T@y[tr])
    return p
def r2(y,p): return 1.0-np.sum((y-p)**2)/np.sum((y-y.mean())**2)

expr=pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
if "ModelID" in expr.columns: expr=expr.set_index("ModelID")
expr.columns=[c.split(" (")[0].strip() for c in expr.columns]
resp=pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
at=pd.read_parquet(f"{DATA}/analysis_table.parquet")
meta_all=at.set_index("ModelID")[["OncotreeLineage","OncotreePrimaryDisease"]].copy()
meta_all["bad"]=meta_all.OncotreeLineage.eq("Fibroblast")|meta_all.OncotreePrimaryDisease\
    .fillna("").str.contains("Engineered|Non-Cancerous",case=False,regex=True)
meta_all=meta_all[~meta_all.bad&meta_all.OncotreeLineage.notna()]
scan=pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
cmap=pd.read_parquet(f"{DATA}/prism_gdsc_compound_map.parquet")
name2id=dict(zip(cmap.DRUG_NAME,cmap.DRUG_ID))

rng=np.random.default_rng(SEED_SCAN)
nbad=0; dmax=0.0; dinc=0.0; store={}
for s in scan.itertuples():
    n_stored=int(s.n_models)
    folds=rng.permutation(np.arange(n_stored)%FOLDS)
    for _ in range(BOOT): rng.integers(0,n_stored,n_stored)
    sub=resp[resp.dataset==s.platform]
    sub=sub[sub.DRUG_ID==int(s.drug_id)]
    ser=sub.groupby("ModelID")["LN_IC50"].mean()
    ids=[m for m in ser.index if m in expr.index and m in meta_all.index
         and np.isfinite(expr.at[m,s.target_gene])]
    if len(ids)!=n_stored:
        nbad+=1
        if nbad<=5: print(f"  n mismatch {s.drug}/{s.target_gene} {s.platform}: {len(ids)} vs {n_stored}")
        continue
    y=ser[ids].to_numpy(float); y=(y-y.mean())/y.std()
    x=expr.loc[ids,s.target_gene].to_numpy(float); xz=((x-x.mean())/x.std()).reshape(-1,1)
    L=pd.get_dummies(meta_all.loc[ids,"OncotreeLineage"]).to_numpy(float)
    one=np.ones((n_stored,1))
    r2l=r2(y,ofold_pred(np.hstack([one,L]),y,folds))
    inc=r2(y,ofold_pred(np.hstack([one,L,xz]),y,folds))-r2l
    dmax=max(dmax,abs(r2l-float(s.r2_lineage))); dinc=max(dinc,abs(inc-float(s.increment)))
    store[(s.drug,s.target_gene,s.platform)]=(ids,folds)
print(f"pairs with a model-count mismatch: {nbad} of {len(scan)}")
print(f"max |r2_lineage - stored|  {dmax:.3e}")
print(f"max |increment - stored|   {dinc:.3e}")
np.save(f"{OUT}/frozen_folds.npy",
        np.array([{"key":k,"ids":v[0],"folds":v[1]} for k,v in store.items()],dtype=object),
        allow_pickle=True)
print(f"stored fold assignments for {len(store)} pairs")
