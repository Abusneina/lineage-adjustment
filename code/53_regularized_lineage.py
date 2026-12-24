#!/usr/bin/env python3
"""
Step 53: the regularized lineage analysis, run exactly as the pre-analysis note
of 24 December 2026 specifies, after that note was filed as an amendment to the
OSF registration.

Design      intercept + Oncotree primary disease one-hot, no fold-back, every
            group present gets its own column, + standardized expression.
Penalty     L2 on the disease block alone. The intercept and the expression
            term carry only the 1e-6 numerical ridge used throughout.
Selection   inside each outer training fold, an inner 5-fold cross-validation
            over 10 values spaced logarithmically from 1e-3 to 1e3, choosing the
            lowest inner mean squared error. No value sees the outer fold.
Unchanged   five outer folds on the registered scan's frozen fold assignment
            (reproduced and verified in code/52), pooled out-of-fold R-squared,
            2000 paired bootstrap draws, seed 20261224, zero margin 0.01,
            equivalence margin 0.02, the same order of evaluation.
Scope       all 482 pairs, the 157-claim family reported separately.

Writes out/regularized_lineage.{parquet,json}
"""
import json
import numpy as np
import pandas as pd

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, INNER, BOOT, RIDGE = 20261224, 5, 5, 2000, 1e-6
ZERO_MARGIN, EQUIV_MARGIN = 0.01, 0.02
GRID = np.logspace(-3, 3, 10)


def log(m): print(m, flush=True)


def solve(X, y, pen):
    return np.linalg.solve(X.T @ X + np.diag(pen), X.T @ y)


def pick_lambda(X, y, pen_template, inner_folds):
    """Lowest inner mean squared error over the grid. pen_template marks the
    penalized columns with 1 and the unpenalized ones with 0."""
    best, best_mse = GRID[0], np.inf
    for lam in GRID:
        pen = np.where(pen_template > 0, lam, RIDGE)
        se, cnt = 0.0, 0
        for f in range(INNER):
            tr, te = inner_folds != f, inner_folds == f
            if tr.sum() < X.shape[1] + 1 or te.sum() == 0: continue
            b = solve(X[tr], y[tr], pen)
            se += float(np.sum((y[te] - X[te] @ b) ** 2)); cnt += int(te.sum())
        if cnt and se / cnt < best_mse: best_mse, best = se / cnt, lam
    return best


def ofold_pred_penalized(X, y, folds, pen_template, rng_inner):
    """Out-of-fold predictions with the penalty chosen inside each training fold."""
    p = np.zeros_like(y); chosen = []
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        ytr, Xtr = y[tr], X[tr]
        inner = rng_inner.permutation(np.arange(Xtr.shape[0]) % INNER)
        lam = pick_lambda(Xtr, ytr, pen_template, inner)
        chosen.append(lam)
        p[te] = X[te] @ solve(Xtr, ytr, np.where(pen_template > 0, lam, RIDGE))
    return p, chosen


def r2(y, p): return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def classify(lo, hi, raw_as_claimed, within_as_claimed):
    if lo > ZERO_MARGIN: return "survives"
    if lo > 0 and not raw_as_claimed and within_as_claimed: return "lineage_masked"
    if raw_as_claimed and hi < EQUIV_MARGIN: return "lineage_explained"
    if not raw_as_claimed and lo <= 0: return "no_association"
    return "inconclusive"


frozen = {tuple(d["key"]): (d["ids"], d["folds"])
          for d in np.load(f"{OUT}/frozen_folds.npy", allow_pickle=True)}
log(f"frozen fold assignments loaded for {len(frozen)} pairs")
expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
if "ModelID" in expr.columns: expr = expr.set_index("ModelID")
expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
meta_all = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease"]]
scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
audit = pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
aud = {(r.drug, r.target_gene, r.platform): r for r in audit.itertuples()}

rng = np.random.default_rng(SEED)
rows = []
for i, s in enumerate(scan.itertuples(), 1):
    if i % 25 == 0: log(f"  {i}/{len(scan)} pairs")
    key = (s.drug, s.target_gene, s.platform)
    ids, folds = frozen[key]
    n = len(ids)
    a = aud[key]
    sub = resp[(resp.dataset == s.platform) & (resp.DRUG_ID == int(s.drug_id))]
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
    x = expr.loc[ids, s.target_gene].to_numpy(float)
    xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
    D = pd.get_dummies(meta_all.loc[ids, "OncotreePrimaryDisease"]).to_numpy(float)
    one = np.ones((n, 1))
    base = np.hstack([one, D])
    full = np.hstack([one, D, xz])
    pen_base = np.r_[0.0, np.ones(D.shape[1])]
    pen_full = np.r_[0.0, np.ones(D.shape[1]), 0.0]
    p_b, lam_b = ofold_pred_penalized(base, y, folds, pen_base, rng)
    p_f, lam_f = ofold_pred_penalized(full, y, folds, pen_full, rng)
    r2b, r2f = r2(y, p_b), r2(y, p_f)
    inc = r2f - r2b
    draws = np.empty(BOOT)
    for b in range(BOOT):
        sel = rng.integers(0, n, n)
        ys = y[sel]
        tot = np.sum((ys - ys.mean()) ** 2)
        draws[b] = (np.nan if tot <= 0 else
                    (np.sum((ys - p_b[sel]) ** 2) - np.sum((ys - p_f[sel]) ** 2)) / tot)
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    rows.append({"drug": s.drug, "target_gene": s.target_gene, "platform": s.platform,
                 "n": n, "disease_groups": int(D.shape[1]),
                 "scan_verdict": a.verdict, "scan_increment": float(s.increment),
                 "scan_ci_lo": float(s.ci_lo), "scan_ci_hi": float(s.ci_hi),
                 "reg_r2_lineage": float(r2b), "increment": float(inc),
                 "ci_lo": float(lo), "ci_hi": float(hi),
                 "lambda_median": float(np.median(lam_f)),
                 "lambda_max": float(np.max(lam_f)),
                 "lambda_at_grid_top": bool(np.median(lam_f) >= GRID[-1]),
                 "verdict": classify(lo, hi, bool(a.claimed_direction and a.p_raw < 0.01),
                                     bool(a.within_lineage_spearman < 0)),
                 "in_family": bool(a.claimed_direction and a.p_raw < 0.01)})

df = pd.DataFrame(rows)
df["scan_half"] = (df.scan_ci_hi - df.scan_ci_lo) / 2
df["reg_half"] = (df.ci_hi - df.ci_lo) / 2
df.to_parquet(f"{OUT}/regularized_lineage.parquet", index=False)

fine = pd.read_parquet(f"{OUT}/posthoc_finer_encoding.parquet")
changed = df[df.verdict != df.scan_verdict]
summ = {"grid": [float(g) for g in GRID], "bootstrap": BOOT, "seed": SEED,
        "pairs": int(len(df)), "family": int(df.in_family.sum()),
        "median_disease_groups": float(df.disease_groups.median()),
        "verdicts_482": df.verdict.value_counts().to_dict(),
        "verdicts_family": df[df.in_family].verdict.value_counts().to_dict(),
        "survivors_482": int((df.verdict == "survives").sum()),
        "survivors_family": int(((df.verdict == "survives") & df.in_family).sum()),
        "median_increment_registered": float(df.scan_increment.median()),
        "median_increment_regularized": float(df.increment.median()),
        "median_half_registered": float(df.scan_half.median()),
        "median_half_regularized": float(df.reg_half.median()),
        "lambda_median_of_medians": float(df.lambda_median.median()),
        "pairs_at_grid_top": int(df.lambda_at_grid_top.sum()),
        "lambda_distribution": {str(round(float(g), 4)):
                                int((df.lambda_median == g).sum()) for g in GRID},
        "changed_count": int(len(changed)),
        "changed": changed[["drug", "target_gene", "platform", "scan_verdict", "verdict",
                            "scan_increment", "increment", "ci_lo", "lambda_median",
                            "in_family"]].to_dict("records"),
        "survivors": df[df.verdict == "survives"][
            ["drug", "target_gene", "platform", "increment", "ci_lo", "lambda_median",
             "scan_verdict", "in_family"]].to_dict("records")}
json.dump(summ, open(f"{OUT}/regularized_lineage.json", "w"), indent=1, default=str)
log(json.dumps({k: v for k, v in summ.items()
                if k not in ("changed", "survivors", "grid")}, indent=1))
