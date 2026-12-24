#!/usr/bin/env python3
"""
Step 43: dependency check, run exactly as code/42's plan specifies.

For every pair, the lineage-adjusted increment from adding the target's Chronos
dependency score to a lineage-only model of drug response, computed the way the
scan computes the expression increment. Plus, per target, the Spearman
correlation between expression and dependency across the shared models.

Floor: 300 models carrying a dependency score, an expression value and a
response. Pairs below the floor are reported as not tested.
Changes no classification in Table 1.

Writes out/dependency_check.{parquet,json} and out/dependency_corr.parquet
"""
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT, RIDGE = 20261224, 5, 2000, 1e-6
FLOOR, ZERO_MARGIN = 300, 0.01


def log(m): print(m, flush=True)


def ofold_r2(X, y, folds):
    p = np.zeros_like(y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        p[te] = X[te] @ np.linalg.solve(A, Xt.T @ y[tr])
    return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


rng = np.random.default_rng(SEED)
chro = pd.read_parquet(f"{DATA}/chronos_target_genes_subset.parquet").set_index("ModelID")
expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
if "ModelID" in expr.columns: expr = expr.set_index("ModelID")
expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
meta = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease"]].copy()
meta["bad"] = meta.OncotreeLineage.eq("Fibroblast") | meta.OncotreePrimaryDisease\
    .fillna("").str.contains("Engineered|Non-Cancerous", case=False, regex=True)
meta = meta[~meta.bad & meta.OncotreeLineage.notna()]
scan = pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
cmap = pd.read_parquet(f"{DATA}/prism_gdsc_compound_map.parquet")
name2id = dict(zip(cmap.DRUG_NAME, cmap.DRUG_ID))

# per-target expression vs dependency, reported per gene with its model count
cr = []
for g in sorted(set(scan.target_gene)):
    if g not in chro.columns or g not in expr.columns: continue
    ids = [m for m in chro.index if m in expr.index
           and np.isfinite(chro.at[m, g]) and np.isfinite(expr.at[m, g])]
    if len(ids) < 50: continue
    rho, p = spearmanr(expr.loc[ids, g].to_numpy(float), chro.loc[ids, g].to_numpy(float))
    cr.append({"target_gene": g, "n_models": len(ids), "spearman_rho": float(rho),
               "p_value": float(p),
               "chronos_na_frac": float(chro[g].isna().mean())})
pd.DataFrame(cr).to_parquet(f"{OUT}/dependency_corr.parquet", index=False)
log(f"per-target correlations: {len(cr)} genes")

rows = []
for i, s in enumerate(scan.itertuples(), 1):
    if i % 25 == 0: log(f"  {i}/{len(scan)} pairs, {len(rows)} recorded")
    rec = {"drug": s.drug, "target_gene": s.target_gene, "platform": s.platform,
           "scan_verdict": s.verdict, "scan_increment": s.increment}
    sub = resp[resp.dataset == s.platform]
    sub = sub[sub.DRUG_NAME == s.drug] if "DRUG_NAME" in resp.columns \
        else sub[sub.DRUG_ID == name2id.get(s.drug)]
    if not len(sub) or s.target_gene not in chro.columns:
        rec.update({"n_models": 0, "tested": False}); rows.append(rec); continue
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    ids = [m for m in ser.index if m in chro.index and m in meta.index
           and np.isfinite(chro.at[m, s.target_gene])]
    n = len(ids)
    rec["n_models"] = n
    rec["chronos_na_frac"] = float(chro[s.target_gene].isna().mean())
    if n < FLOOR:
        rec["tested"] = False; rows.append(rec); continue
    rec["tested"] = True
    y0 = ser[ids].to_numpy(float); y0 = (y0 - y0.mean()) / y0.std()
    d0 = chro.loc[ids, s.target_gene].to_numpy(float)
    L0 = pd.get_dummies(meta.loc[ids, "OncotreeLineage"]).to_numpy(float)
    base0 = np.hstack([np.ones((n, 1)), L0])
    full0 = np.hstack([base0, ((d0 - d0.mean()) / d0.std()).reshape(-1, 1)])
    folds = rng.permutation(n) % FOLDS
    rec["dep_increment"] = float(ofold_r2(full0, y0, folds) - ofold_r2(base0, y0, folds))
    draws = np.empty(BOOT)
    for b in range(BOOT):
        idx = rng.integers(0, n, n)
        yb = y0[idx]
        if yb.std() < 1e-9: draws[b] = np.nan; continue
        fb = folds[idx]
        draws[b] = ofold_r2(full0[idx], yb, fb) - ofold_r2(base0[idx], yb, fb)
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    rec["dep_ci_lo"] = float(lo); rec["dep_ci_hi"] = float(hi)
    rec["corroborated"] = bool(lo > ZERO_MARGIN)
    rows.append(rec)

df = pd.DataFrame(rows)
df.to_parquet(f"{OUT}/dependency_check.parquet", index=False)
fam = scan[(scan.claimed_direction) & (scan.p_raw < 0.01)]
famkey = set(zip(fam.drug, fam.target_gene, fam.platform))
df["in_family"] = [(a, b, c) in famkey for a, b, c in zip(df.drug, df.target_gene, df.platform)]
surv = df[df.scan_verdict == "survives"]
mask = df[df.scan_verdict == "lineage_masked"]
summ = {"bootstrap": BOOT, "floor": FLOOR,
        "genes_with_chronos": int(chro.shape[1]),
        "genes_clearing_floor": int(df[df.tested].target_gene.nunique()),
        "pairs": int(len(df)), "pairs_tested": int(df.tested.sum()),
        "pairs_below_floor": int((~df.tested).sum()),
        "survivors_tested": int(surv.tested.sum()),
        "survivors_corroborated": int(surv.corroborated.fillna(False).sum()),
        "masked_tested": int(mask.tested.sum()),
        "masked_corroborated": int(mask.corroborated.fillna(False).sum()),
        "family_tested": int(df[df.in_family].tested.sum()),
        "family_corroborated": int(df[df.in_family].corroborated.fillna(False).sum()),
        "all_corroborated": int(df.corroborated.fillna(False).sum()),
        "survivor_detail": surv[["drug", "target_gene", "platform", "n_models",
                                 "scan_increment", "dep_increment", "dep_ci_lo",
                                 "dep_ci_hi", "corroborated"]].to_dict("records")}
json.dump(summ, open(f"{OUT}/dependency_check.json", "w"), indent=1, default=str)
log(json.dumps({k: v for k, v in summ.items() if k != "survivor_detail"}, indent=1))
