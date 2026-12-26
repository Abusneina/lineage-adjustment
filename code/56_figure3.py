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
# the palette and type of figures 1 and 2
CHARCOAL="#2E2E34"; PURPLE="#5B4B8A"; AMBER="#D99E0B"; SLATE="#8A8A93"
LIGHT="#C9C9D1"
PLUM=PURPLE; GOLD=AMBER
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5, "axes.labelsize": 8.5, "axes.titlesize": 9,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.edgecolor": CHARCOAL, "axes.labelcolor": CHARCOAL,
    "text.color": CHARCOAL, "xtick.color": CHARCOAL, "ytick.color": CHARCOAL,
    "figure.dpi": 300, "savefig.dpi": 300,
})
fig,ax=plt.subplots(1,2,figsize=(7.62,3.96),dpi=300,gridspec_kw={"width_ratios":[1.05,1]})
a=ax[0]
a.text(-0.12,1.02,"A",transform=a.transAxes,fontweight="bold",fontsize=10,
       ha="right",va="bottom")
a.plot(range(6),[summ[L]["survivors_all"] for L in order],"o-",color=PLUM,lw=2,ms=6,label="All 482 pairs")
a.plot(range(6),[summ[L]["survivors_family"] for L in order],"s--",color=GOLD,lw=2,ms=6,label="157 claims")
for i,L in enumerate(order):
    a.annotate(f"{int(g[i])}",(i,summ[L]['survivors_all']),textcoords="offset points",
               xytext=((8,7) if i==4 else (0,8)),ha="center",fontsize=7.5,color=SLATE)
a.set_xticks(range(6)); a.set_xticklabels(labels,fontsize=8)
a.tick_params(axis="y",labelsize=8.5)
a.set_ylabel("Pairs meeting the survival condition",fontsize=9)
a.set_xlabel("Lineage encoding, coarse to fine",fontsize=9)
a.set_ylim(0,15.2); a.legend(frameon=False,fontsize=7.5,loc="upper right")
a.text(0.02,0.04,"Gray numbers: lineage groups in the design",
       transform=a.transAxes,ha="left",va="bottom",fontsize=6.8,color=SLATE)
a.spines[["top","right"]].set_visible(False)
a.grid(axis="y",alpha=0.25,lw=0.6)

b=ax[1]
b.text(-0.42,1.02,"B",transform=b.transAxes,fontweight="bold",fontsize=10,
       ha="right",va="bottom")
extra=set(zip(d[d.survives & ~d.was].drug,d[d.survives & ~d.was].target_gene))
shown=d[d.was | np.array([(a,b) in extra for a,b in zip(d.drug,d.target_gene)])]
piv=shown.pivot_table(index=["drug","target_gene"],columns="level",values="survives")[order]
piv=piv.sort_values(order,ascending=False)
b.imshow(piv.values.astype(float),aspect="auto",cmap=matplotlib.colors.ListedColormap([LIGHT,PURPLE]),vmin=0,vmax=1)
b.set_yticks(range(len(piv))); NICE={"PF-00299804":"Dacomitinib","ABT737":"ABT-737","Nutlin-3a (-)":"Nutlin-3a"}
mskd=set(zip(d[d.survives & ~d.was].drug,d[d.survives & ~d.was].target_gene))
b.set_yticklabels([f"{NICE.get(i[0],i[0])} / {i[1]}"+(" *" if i in mskd else "")
                   for i in piv.index],fontsize=7.5)
for t,i in zip(b.get_yticklabels(),piv.index):
    if i in mskd: t.set_color(AMBER)
b.set_xticks(range(6)); b.set_xticklabels(labels,fontsize=7)
b.set_xlabel("Lineage encoding, coarse to fine",fontsize=9)
for s in b.spines.values(): s.set_visible(False)
b.set_xticks(np.arange(-.5,6,1),minor=True); b.set_yticks(np.arange(-.5,len(piv),1),minor=True)
b.grid(which="minor",color="white",lw=1.5); b.tick_params(which="minor",length=0)
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figure3.png",dpi=300,bbox_inches="tight")
print(f"{OUT}/{STAMP}_figure3.png")
print(piv.astype(int).to_string())
