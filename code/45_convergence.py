#!/usr/bin/env python3
"""Step 45: convergence table over the five post hoc checks, surviving pairs."""
import json
import pandas as pd

OUT = "/mnt/project-files/paperb/build/out"
# ChEMBL audit outcome, read from code/33's run and recorded by hand there:
# confirmed / not_confirmed / not_checkable
CHEMBL = {("Crizotinib","ALK"):"confirmed", ("Linsitinib","IGF1R"):"confirmed",
          ("Navitoclax","BCL2"):"confirmed", ("Venetoclax","BCL2"):"confirmed",
          ("Olaparib","PARP1"):"confirmed", ("Rucaparib","PARP1"):"confirmed",
          ("Niraparib","PARP1"):"confirmed", ("Talazoparib","PARP1"):"confirmed",
          ("Sapitinib","ERBB2"):"confirmed", ("AZD8931","ERBB2"):"confirmed",
          ("PF-00299804","ERBB2"):"confirmed", ("Cetuximab","EGFR"):"confirmed",
          ("ABT737","BCL2"):"not_checkable", ("Nutlin-3a (-)","MDM2"):"not_checkable",
          ("BAY AKT1","AKT3"):"not_checkable"}

sc = pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
surv = sc[sc.verdict == "survives"][["drug","target_gene","platform","increment"]].copy()
enc = pd.read_parquet(f"{OUT}/encoding_curve.parquet")
ni = pd.read_parquet(f"{OUT}/nested_interval.parquet")
dep = pd.read_parquet(f"{OUT}/dependency_check.parquet")
pr = pd.read_parquet(f"{OUT}/prism_replication.parquet")
K = ["drug","target_gene","platform"]

def key(r): return (r.drug, r.target_gene, r.platform)

rows = []
for s in surv.itertuples():
    k = key(s)
    e = enc[(enc.drug==s.drug)&(enc.target_gene==s.target_gene)&(enc.platform==s.platform)]
    if len(e) == 0:
        enc_v = "not tested"
    else:
        n_hold = int(e.survives.sum())
        enc_v = "holds (6 of 6)" if n_hold == 6 else (f"fails ({n_hold} of 6)" if n_hold else "fails (0 of 6)")
    n = ni[(ni.drug==s.drug)&(ni.target_gene==s.target_gene)&(ni.platform==s.platform)]
    ni_v = "not tested" if not len(n) else ("holds" if bool(n.still_survives.iloc[0]) else "fails")
    dp = dep[(dep.drug==s.drug)&(dep.target_gene==s.target_gene)&(dep.platform==s.platform)]
    if not len(dp) or not bool(dp.tested.iloc[0]):
        dep_v = "not tested"
    else:
        dep_v = "corroborated" if bool(dp.corroborated.iloc[0]) else "no corroboration"
    p = pr[(pr.drug==s.drug)&(pr.target_gene==s.target_gene)&(pr.platform==s.platform)]
    if not len(p) or pd.isna(p.prism_outcome.iloc[0]) or p.prism_outcome.iloc[0] == "not_tested":
        prism_v = "not tested"
    else:
        prism_v = {"replicated":"replicates","not_replicated":"fails",
                   "inconclusive_in_prism":"inconclusive"}.get(p.prism_outcome.iloc[0],
                                                               p.prism_outcome.iloc[0])
    ch = CHEMBL.get((s.drug, s.target_gene), "not_checkable")
    ch_v = {"confirmed":"confirmed","not_confirmed":"not confirmed",
            "not_checkable":"not checkable"}[ch]
    # the three panel-internal statistical checks
    stat = [enc_v.startswith("holds"), ni_v == "holds", dep_v == "corroborated"]
    stat_tested = [enc_v != "not tested", ni_v != "not tested", dep_v != "not tested"]
    passed, tested = sum(stat), sum(stat_tested)
    failed = sum([enc_v.startswith("fails"), ni_v == "fails",
                  dep_v == "no corroboration", prism_v == "fails"])
    rows.append({"pair": f"{s.drug} / {s.target_gene}", "platform": s.platform,
                 "increment": round(float(s.increment), 3),
                 "encoding": enc_v, "nested": ni_v, "dependency": dep_v,
                 "prism": prism_v, "chembl": ch_v,
                 "passed": passed, "testable": tested, "failed_any": failed})

df = pd.DataFrame(rows).sort_values(["passed","increment"], ascending=[False, False])
df.to_parquet(f"{OUT}/convergence.parquet", index=False)
json.dump(df.to_dict("records"), open(f"{OUT}/convergence.json","w"), indent=1)
print(df.to_string(index=False))
