#!/usr/bin/env python3
"""
Step 40: a nested interval over all 482 pairs, for the supplement only.

The scan's interval resamples cell lines with the fold assignment held fixed.
Section 3.5 reports fold variability separately, and the post hoc pooled
interval combines the two for the 157-claim family. This runs the fully nested
version over every pair: inside each bootstrap draw the fold assignment is
redrawn, so one interval carries both sources.

The scan's own classifications are NOT changed. They stay on the frozen fold
assignment, as preregistered. This is reported as a sensitivity analysis.

Writes out/nested_interval.{parquet,json}
"""
import json
import numpy as np
import pandas as pd

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT, RIDGE = 20261224, 5, 500, 1e-6
MIN_MODELS, ZERO_MARGIN, EQUIV_MARGIN = 150, 0.01, 0.02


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

rows = []
for i, s in enumerate(scan.itertuples(), 1):
    if i % 25 == 0: log(f"  {i}/{len(scan)} pairs, {len(rows)} fitted")
    sub = resp[resp.dataset == s.platform]
    sub = sub[sub.DRUG_NAME == s.drug] if "DRUG_NAME" in resp.columns \
        else sub[sub.DRUG_ID == name2id.get(s.drug)]
    if not len(sub) or s.target_gene not in expr.columns: continue
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    ids = [m for m in ser.index if m in expr.index and m in meta.index
           and np.isfinite(expr.at[m, s.target_gene])]
    if len(ids) < MIN_MODELS: continue
    n = len(ids)
    y0 = ser[ids].to_numpy(float); y0 = (y0 - y0.mean()) / y0.std()
    x0 = expr.loc[ids, s.target_gene].to_numpy(float)
    L0 = pd.get_dummies(meta.loc[ids, "OncotreeLineage"]).to_numpy(float)
    base0 = np.hstack([np.ones((n, 1)), L0])
    full0 = np.hstack([base0, ((x0 - x0.mean()) / x0.std()).reshape(-1, 1)])
    draws = np.empty(BOOT)
    for b in range(BOOT):
        idx = rng.integers(0, n, n)                 # resample cell lines
        folds = rng.permutation(n) % FOLDS          # and redraw the folds
        yb = y0[idx]
        if yb.std() < 1e-9: draws[b] = np.nan; continue
        draws[b] = ofold_r2(full0[idx], yb, folds) - ofold_r2(base0[idx], yb, folds)
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    rows.append({"drug": s.drug, "target_gene": s.target_gene, "platform": s.platform,
                 "scan_verdict": s.verdict, "n": n,
                 "scan_increment": s.increment, "scan_ci_lo": s.ci_lo, "scan_ci_hi": s.ci_hi,
                 "nested_median": float(np.nanmedian(draws)),
                 "nested_ci_lo": float(lo), "nested_ci_hi": float(hi)})

df = pd.DataFrame(rows)
df["scan_half"] = (df.scan_ci_hi - df.scan_ci_lo) / 2
df["nested_half"] = (df.nested_ci_hi - df.nested_ci_lo) / 2
df["still_survives"] = df.nested_ci_lo > ZERO_MARGIN
df.to_parquet(f"{OUT}/nested_interval.parquet", index=False)
fam = scan[(scan.claimed_direction) & (scan.p_raw < 0.01)]
famkey = set(zip(fam.drug, fam.target_gene, fam.platform))
df["in_family"] = [(a, b, c) in famkey for a, b, c in zip(df.drug, df.target_gene, df.platform)]
surv = df[df.scan_verdict == "survives"]
summ = {"bootstrap": BOOT, "pairs": int(len(df)),
        "median_scan_half_width": float(df.scan_half.median()),
        "median_nested_half_width": float(df.nested_half.median()),
        "median_widening": float((df.nested_half / df.scan_half).median()),
        "survivors_scan": int(len(surv)),
        "survivors_still": int(surv.still_survives.sum()),
        "survivors_lost": surv[~surv.still_survives][
            ["drug", "target_gene", "platform", "scan_increment", "nested_ci_lo"]].to_dict("records"),
        "family_survivors_scan": int((surv.in_family).sum()),
        "family_survivors_still": int((surv.in_family & surv.still_survives).sum())}
json.dump(summ, open(f"{OUT}/nested_interval.json", "w"), indent=1)
log(json.dumps(summ, indent=1))
