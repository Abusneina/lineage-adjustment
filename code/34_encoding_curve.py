#!/usr/bin/env python3
"""
Step 34: the lineage encoding curve.

The scan encodes lineage as a one-hot over Oncotree lineage (32 groups). A post
hoc analysis used Oncotree primary disease with groups below 15 models folded
back. Rather than choose, this reports the whole curve: the same test at six
levels of granularity, from the published encoding to primary disease with no
fold-back at all.

Levels: lineage, then primary disease with the fold-back threshold at 50, 30,
15, 5 and 1 models. Threshold 1 means no fold-back.

Writes out/encoding_curve.parquet (every pair at every level) and
out/encoding_curve.json (the summary).
"""
import json
import numpy as np
import pandas as pd

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT = 20261224, 5, 1000
MIN_MODELS, ZERO_MARGIN, EQUIV_MARGIN, RIDGE = 150, 0.01, 0.02, 1e-6
LEVELS = [("lineage", None), ("disease_fold50", 50), ("disease_fold30", 30),
          ("disease_fold15", 15), ("disease_fold5", 5), ("disease_nofold", 1)]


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


def boot_lo_hi(y, p_b, p_f, rng):
    n = len(y); S = rng.integers(0, n, (BOOT, n)); ys = y[S]
    tot = ((ys - ys.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    num = (((ys - p_b[S]) ** 2).sum(axis=1) - ((ys - p_f[S]) ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(tot > 0, num / tot, np.nan)
    return np.nanpercentile(b, [2.5, 97.5])


def encoding(md, threshold):
    """Lineage, or primary disease with small groups folded back into lineage."""
    if threshold is None:
        return md["OncotreeLineage"].astype(str).to_numpy()
    d = md["OncotreePrimaryDisease"].fillna("unknown").astype(str)
    counts = d.value_counts()
    small = set(counts[counts < threshold].index)
    lin = md["OncotreeLineage"].astype(str)
    return np.array([l if x in small else x for x, l in zip(d, lin)])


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
    if i % 40 == 0: log(f"  {i}/{len(scan)} pairs, {len(rows)} fits")
    did = name2id.get(s.drug)
    gene = s.target_gene
    sub = resp[(resp.dataset == s.platform)]
    sub = sub[sub.DRUG_NAME == s.drug] if "DRUG_NAME" in resp.columns else \
        sub[sub.DRUG_ID == did]
    if not len(sub) or gene not in expr.columns: continue
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    ids = [m for m in ser.index if m in expr.index and m in meta.index
           and np.isfinite(expr.at[m, gene])]
    if len(ids) < MIN_MODELS: continue
    md = meta.loc[ids]
    y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
    x = expr.loc[ids, gene].to_numpy(float)
    xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
    folds = rng.permutation(len(ids)) % FOLDS
    for name, thr in LEVELS:
        g = encoding(md, thr)
        L = pd.get_dummies(pd.Series(g)).to_numpy(float)
        base = np.hstack([np.ones((len(ids), 1)), L])
        full = np.hstack([base, xz])
        p_b, p_f = ofold_pred(base, y, folds), ofold_pred(full, y, folds)
        inc = r2(y, p_f) - r2(y, p_b)
        lo, hi = boot_lo_hi(y, p_b, p_f, rng)
        rows.append({"drug": s.drug, "target_gene": gene, "platform": s.platform,
                     "scan_verdict": s.verdict, "level": name,
                     "groups": int(L.shape[1]), "n": len(ids),
                     "increment": float(inc), "ci_lo": float(lo), "ci_hi": float(hi),
                     "survives": bool(lo > ZERO_MARGIN),
                     "lineage_r2": float(r2(y, p_b))})

df = pd.DataFrame(rows)
df.to_parquet(f"{OUT}/encoding_curve.parquet", index=False)
fam = scan[(scan.claimed_direction) & (scan.p_raw < 0.01)]
famkey = set(zip(fam.drug, fam.target_gene, fam.platform))
df["in_family"] = [(d, g, p) in famkey for d, g, p in
                   zip(df.drug, df.target_gene, df.platform)]
summ = {"bootstrap": BOOT, "pairs_fitted": int(df.drug.nunique()),
        "rows": int(len(df)), "levels": {}}
for name, _ in LEVELS:
    d = df[df.level == name]
    summ["levels"][name] = {
        "median_groups": float(d.groups.median()),
        "survivors_all": int(d.survives.sum()),
        "survivors_family": int((d.survives & d.in_family).sum()),
        "median_increment": float(d.increment.median()),
        "median_half_width": float(((d.ci_hi - d.ci_lo) / 2).median()),
        "median_lineage_r2": float(d.lineage_r2.median())}
json.dump(summ, open(f"{OUT}/encoding_curve.json", "w"), indent=1)
log(json.dumps(summ, indent=1))
