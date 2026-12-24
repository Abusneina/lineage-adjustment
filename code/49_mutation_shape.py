#!/usr/bin/env python3
"""
Step 49: the mutation claim shape, run to the plan in code/47.

Marker: a binary indicator per model for the target gene, from DepMap's own
damaging matrix, and separately from the hotspot matrix for the 34 genes that
have a hotspot column. A non-zero count is treated as mutated and 1 and 2 are
treated alike; both are choices of this analysis and are stated as such. The
damaging call is DepMap's classification, not one re-derived here: the
per-variant consequences live in OmicsSomaticMutations.csv, which is not held.

Kept separate from the expression scan: its own denominator, its own counts,
and no classification in Table 1 changes.

Writes out/mutation_shape.{parquet,json}
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT, RIDGE = 20261224, 5, 2000, 1e-6
ZERO_MARGIN, EQUIV_MARGIN, MIN_STRATUM = 0.01, 0.02, 15
MIN_GROUP = 15          # mutant and wild-type models each


def log(m): print(m, flush=True)


def ofold_r2(X, y, folds):
    p = np.zeros_like(y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        p[te] = X[te] @ np.linalg.solve(A, Xt.T @ y[tr])
    return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def classify(lo, hi, raw_as_claimed, within_as_claimed):
    if lo > ZERO_MARGIN: return "survives"
    if lo > 0 and not raw_as_claimed and within_as_claimed: return "lineage_masked"
    if raw_as_claimed and hi < EQUIV_MARGIN: return "lineage_explained"
    if not raw_as_claimed and lo <= 0: return "no_association"
    return "inconclusive"


rng = np.random.default_rng(SEED)
mut = pd.read_parquet(f"{DATA}/mutation_target_genes_subset.parquet")
mut = mut.drop(columns=[c for c in mut.columns if c.startswith("Unnamed: 0")])
mut = mut[mut.IsDefaultEntryForModel.astype(str).str.strip().str.lower()
          .isin(["yes", "true", "1"])].drop_duplicates("ModelID").set_index("ModelID")
expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
if "ModelID" in expr.columns: expr = expr.set_index("ModelID")
resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
meta_all = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease"]].copy()
meta_all["bad"] = meta_all.OncotreeLineage.eq("Fibroblast") | meta_all.OncotreePrimaryDisease\
    .fillna("").str.contains("Engineered|Non-Cancerous", case=False, regex=True)
meta_all = meta_all[~meta_all.bad & meta_all.OncotreeLineage.notna()]
scan = pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
cmap = pd.read_parquet(f"{DATA}/prism_gdsc_compound_map.parquet")
name2id = dict(zip(cmap.DRUG_NAME, cmap.DRUG_ID))
hotspot_genes = sorted(c[:-8] for c in mut.columns if c.endswith("_hotspot"))
log(f"models with a default entry: {len(mut)}; hotspot genes: {len(hotspot_genes)}")

rows = []
for i, s in enumerate(scan.itertuples(), 1):
    if i % 50 == 0: log(f"  {i}/{len(scan)} pairs, {len(rows)} recorded")
    sub = resp[resp.dataset == s.platform]
    sub = sub[sub.DRUG_NAME == s.drug] if "DRUG_NAME" in resp.columns \
        else sub[sub.DRUG_ID == name2id.get(s.drug)]
    if not len(sub): continue
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    for flag in ("damaging", "hotspot"):
        col = f"{s.target_gene}_{flag}"
        rec = {"drug": s.drug, "target_gene": s.target_gene, "platform": s.platform,
               "flag": flag, "scan_verdict": s.verdict}
        if col not in mut.columns:
            rec.update({"tested": False, "reason": "no column in the release"})
            rows.append(rec); continue
        ids = [m for m in ser.index if m in mut.index and m in meta_all.index
               and np.isfinite(mut.at[m, col])]
        n = len(ids)
        x = (mut.loc[ids, col].to_numpy(float) > 0).astype(float)
        n_mut = int(x.sum())
        rec.update({"n_models": n, "n_mutant": n_mut, "n_wildtype": n - n_mut})
        if n_mut < MIN_GROUP or (n - n_mut) < MIN_GROUP:
            rec.update({"tested": False, "reason": "too few models in one group"})
            rows.append(rec); continue
        rec["tested"] = True
        y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
        meta = meta_all.loc[ids]
        L = pd.get_dummies(meta.OncotreeLineage).to_numpy(float)
        base = np.hstack([np.ones((n, 1)), L])
        full = np.hstack([base, ((x - x.mean()) / x.std()).reshape(-1, 1)])
        folds = rng.permutation(n) % FOLDS
        inc = ofold_r2(full, y, folds) - ofold_r2(base, y, folds)
        draws = np.empty(BOOT)
        for b in range(BOOT):
            idx = rng.integers(0, n, n)
            yb, xb = y[idx], x[idx]
            if yb.std() < 1e-9 or xb.std() < 1e-9: draws[b] = np.nan; continue
            draws[b] = ofold_r2(full[idx], yb, folds[idx]) - ofold_r2(base[idx], yb, folds[idx])
        lo, hi = np.nanpercentile(draws, [2.5, 97.5])
        rho, prho = stats.spearmanr(x, y)
        pos = {m: j for j, m in enumerate(ids)}
        strata = {}
        for lin, grp in meta.groupby("OncotreeLineage", observed=True):
            sel = np.array([pos[m] for m in grp.index])
            if sel.size >= MIN_STRATUM and x[sel].std() > 1e-9:
                rr, pp = stats.spearmanr(x[sel], y[sel])
                strata[str(lin)] = (int(sel.size), float(rr))
        pooled = (sum(v[0] * v[1] for v in strata.values())
                  / sum(v[0] for v in strata.values())) if strata else float("nan")
        raw_as_claimed = (prho < 0.01) and (rho < 0)
        within_as_claimed = pooled < 0 if np.isfinite(pooled) else False
        rec.update({"increment": float(inc), "ci_lo": float(lo), "ci_hi": float(hi),
                    "spearman_raw": float(rho), "p_raw": float(prho),
                    "within_lineage_spearman": float(pooled),
                    "verdict": classify(lo, hi, raw_as_claimed, within_as_claimed),
                    "in_claim_family": bool(raw_as_claimed)})
        rows.append(rec)

df = pd.DataFrame(rows)
df.to_parquet(f"{OUT}/mutation_shape.parquet", index=False)
summ = {"bootstrap": BOOT, "min_group": MIN_GROUP,
        "models_default_entry": int(len(mut)),
        "hotspot_genes_in_release": len(hotspot_genes),
        "hotspot_gene_list": hotspot_genes}
for flag in ("damaging", "hotspot"):
    f = df[df.flag == flag]
    t = f[f.tested == True]
    summ[flag] = {"pairs_considered": int(len(f)), "pairs_tested": int(len(t)),
                  "no_column": int((f.reason == "no column in the release").sum()),
                  "too_few": int((f.reason == "too few models in one group").sum()),
                  "distinct_genes_tested": int(t.target_gene.nunique()),
                  "claim_family": int(t.in_claim_family.sum()),
                  "verdicts": t.verdict.value_counts().to_dict(),
                  "family_verdicts": t[t.in_claim_family].verdict.value_counts().to_dict()}
json.dump(summ, open(f"{OUT}/mutation_shape.json", "w"), indent=1, default=str)
log(json.dumps({k: v for k, v in summ.items() if k != "hotspot_gene_list"}, indent=1))
