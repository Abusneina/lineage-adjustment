import os, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT=f"/mnt/project-files/paperb/build/out"; STAMP=os.environ["STAMP"]
d=pd.read_parquet(f"{OUT}/encoding_curve.parquet")
summ=json.load(open(f"{OUT}/encoding_curve.json"))["levels"]
scan=pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
surv=set(zip(scan[scan.verdict=="survives"].drug,scan[scan.verdict=="survives"].target_gene,
             scan[scan.verdict=="survives"].platform))
d["was"]= [(a,b,c) in surv for a,b,c in zip(d.drug,d.target_gene,d.platform)]
order=["lineage","disease_fold50","disease_fold30","disease_fold15","disease_fold5","disease_nofold"]
labels=["lineage","disease,\nfold 50","disease,\nfold 30","disease,\nfold 15","disease,\nfold 5","disease,\nno fold"]
g=[summ[L]["median_groups"] for L in order]
PLUM="#6B216B"; GOLD="#C8860D"; SLATE="#4A4A55"
fig,ax=plt.subplots(1,2,figsize=(10.2,4.1),dpi=300,gridspec_kw={"width_ratios":[1.05,1]})
a=ax[0]
a.plot(range(6),[summ[L]["survivors_all"] for L in order],"o-",color=PLUM,lw=2,ms=6,label="all 482 pairs")
a.plot(range(6),[summ[L]["survivors_family"] for L in order],"s--",color=GOLD,lw=2,ms=6,label="157-claim family")
for i,L in enumerate(order):
    a.annotate(f"{int(g[i])}",(i,summ[L]['survivors_all']),textcoords="offset points",
               xytext=(0,9),ha="center",fontsize=7,color=SLATE)
a.set_xticks(range(6)); a.set_xticklabels(labels,fontsize=8)
a.set_ylabel("pairs classified as surviving"); a.set_xlabel("lineage encoding, coarse to fine")
a.set_ylim(0,14); a.legend(frameon=False,fontsize=8,loc="upper right")
a.spines[["top","right"]].set_visible(False)
a.grid(axis="y",alpha=0.25,lw=0.6)

b=ax[1]
piv=d[d.was].pivot_table(index=["drug","target_gene"],columns="level",values="survives")[order]
piv=piv.sort_values(order,ascending=False)
b.imshow(piv.values.astype(float),aspect="auto",cmap=matplotlib.colors.ListedColormap(["#EDE6EF",PLUM]),vmin=0,vmax=1)
b.set_yticks(range(len(piv))); b.set_yticklabels([f"{i[0]} / {i[1]}" for i in piv.index],fontsize=7)
b.set_xticks(range(6)); b.set_xticklabels(labels,fontsize=7)
b.set_xlabel("lineage encoding, coarse to fine")
for s in b.spines.values(): s.set_visible(False)
b.set_xticks(np.arange(-.5,6,1),minor=True); b.set_yticks(np.arange(-.5,len(piv),1),minor=True)
b.grid(which="minor",color="white",lw=1.5); b.tick_params(which="minor",length=0)
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figureS6.png",dpi=300,bbox_inches="tight")
print(f"{OUT}/{STAMP}_figureS6.png")
print(piv.astype(int).to_string())
