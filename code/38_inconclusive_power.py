#!/usr/bin/env python3
"""
Step 38: what the inconclusive class would need.

Each inconclusive pair has an interval that spans the zero margin. Two cases
sit inside that class and the paper does not separate them:

  underpowered   the increment is above the margin but the interval is too wide
  flat           the increment itself is at or below the margin, so more data
                 would settle the pair as having no increment rather than one

For the underpowered pairs, the model count at which the interval would exclude
the margin is computed by scaling the half width as the inverse square root of
the sample size, which is checked empirically on a subsample.

Writes out/inconclusive_power.{parquet,json}
"""
import json
import numpy as np
import pandas as pd

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT, RIDGE = 20261224, 5, 2000, 1e-6
ZERO_MARGIN = 0.01
CHECK_PAIRS = 24


def log(m): print(m, flush=True)


def ofold_pred(X, y, folds):
    p = np.zeros_like(y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        p[te] = X[te] @ np.linalg.solve(A, Xt.T @ y[tr])
    return p


def r2(y, p): return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def half_width(y, p_b, p_f, rng):
    n = len(y); S = rng.integers(0, n, (BOOT, n)); ys = y[S]
    tot = ((ys - ys.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    num = (((ys - p_b[S]) ** 2).sum(axis=1) - ((ys - p_f[S]) ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(tot > 0, num / tot, np.nan)
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    return (hi - lo) / 2


rng = np.random.default_rng(SEED)
scan = pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
scan["half_width"] = (scan.ci_hi - scan.ci_lo) / 2
fam = (scan.claimed_direction) & (scan.p_raw < 0.01)
scan["in_family"] = fam

inc = scan[scan.verdict == "inconclusive"].copy()
inc["case"] = np.where(inc.increment > ZERO_MARGIN, "underpowered", "flat")
# n needed so that increment - half_width(n) > margin, half width scaling as 1/sqrt(n)
gap = inc.increment - ZERO_MARGIN
with np.errstate(divide="ignore", invalid="ignore"):
    need = inc.n_models * (inc.half_width / gap) ** 2
inc["models_needed"] = np.where(inc.case == "underpowered", np.ceil(need), np.nan)
inc.to_parquet(f"{OUT}/inconclusive_power.parquet", index=False)

# empirical check of the scaling on a sample of pairs
expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
if "ModelID" in expr.columns: expr = expr.set_index("ModelID")
expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
meta = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease"]].copy()
meta["bad"] = meta.OncotreeLineage.eq("Fibroblast") | meta.OncotreePrimaryDisease\
    .fillna("").str.contains("Engineered|Non-Cancerous", case=False, regex=True)
meta = meta[~meta.bad & meta.OncotreeLineage.notna()]
cmap = pd.read_parquet(f"{DATA}/prism_gdsc_compound_map.parquet")
name2id = dict(zip(cmap.DRUG_NAME, cmap.DRUG_ID))
ratios = []
sample = inc.sample(min(CHECK_PAIRS, len(inc)), random_state=1)
for k, s in enumerate(sample.itertuples(), 1):
    did = name2id.get(s.drug)
    sub = resp[(resp.dataset == s.platform)]
    sub = sub[sub.DRUG_NAME == s.drug] if "DRUG_NAME" in resp.columns else sub[sub.DRUG_ID == did]
    if not len(sub) or s.target_gene not in expr.columns: continue
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    ids = [m for m in ser.index if m in expr.index and m in meta.index
           and np.isfinite(expr.at[m, s.target_gene])]
    if len(ids) < 200: continue
    for frac in (1.0, 0.5):
        take = rng.permutation(len(ids))[:int(len(ids) * frac)]
        sel = [ids[i] for i in take]
        md = meta.loc[sel]
        y = ser[sel].to_numpy(float); y = (y - y.mean()) / y.std()
        x = expr.loc[sel, s.target_gene].to_numpy(float)
        L = pd.get_dummies(md.OncotreeLineage).to_numpy(float)
        base = np.hstack([np.ones((len(sel), 1)), L])
        full = np.hstack([base, ((x - x.mean()) / x.std()).reshape(-1, 1)])
        folds = rng.permutation(len(sel)) % FOLDS
        p_b, p_f = ofold_pred(base, y, folds), ofold_pred(full, y, folds)
        h = half_width(y, p_b, p_f, rng)
        if frac == 1.0: h_full = h
    ratios.append(h / h_full)
    if k % 6 == 0: log(f"  scaling check {k}/{len(sample)}")

summ = {
 "inconclusive_total": int(len(inc)),
 "inconclusive_in_family": int(inc.in_family.sum()),
 "underpowered": int((inc.case == "underpowered").sum()),
 "flat": int((inc.case == "flat").sum()),
 "underpowered_in_family": int(((inc.case == "underpowered") & inc.in_family).sum()),
 "flat_in_family": int(((inc.case == "flat") & inc.in_family).sum()),
 "median_models_now": float(inc.n_models.median()),
 "median_models_needed": float(np.nanmedian(inc.models_needed)),
 "needed_under_1000": int((inc.models_needed <= 1000).sum()),
 "needed_under_2000": int((inc.models_needed <= 2000).sum()),
 "needed_over_5000": int((inc.models_needed > 5000).sum()),
 "scaling_check": {"pairs": len(ratios),
                   "median_ratio_half_n": float(np.median(ratios)) if ratios else None,
                   "expected_if_inverse_sqrt": float(np.sqrt(2))},
 "panel_size": int(resp.ModelID.nunique()),
}
json.dump(summ, open(f"{OUT}/inconclusive_power.json", "w"), indent=1)
log(json.dumps(summ, indent=1))
log("\nunderpowered pairs, by models needed:")
up = inc[inc.case == "underpowered"].sort_values("models_needed")
log(up[["drug", "target_gene", "platform", "n_models", "increment", "ci_lo",
        "half_width", "models_needed", "in_family"]].to_string(index=False))
