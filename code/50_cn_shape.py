#!/usr/bin/env python3
"""
Step 50: the copy number claim shape, run to the plan in code/47.

Provenance: cut from a locally archived copy of the 26Q3 download,
OmicsCNGeneWGS.csv, sha256 31cace66f202adaace306d975b5661c8b77ea82f07d2ed34045
eec9c7958fcd6. The release page could not be re-read today, so this is not a
fresh download and the methods say so.

Scale: values are relative linear copy number, not log2 ratios, running from
about 1e-06 to 213. No threshold is applied. The marker is log2(value + 1),
which puts it on the scale the release usually distributes and leaves it
continuous, as the scan treats expression.

Kept separate from the expression scan: its own denominator, its own counts,
and no classification in Table 1 changes.

Writes out/cn_shape.{parquet,json}
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT, RIDGE = 20261224, 5, 2000, 1e-6
ZERO_MARGIN, EQUIV_MARGIN, MIN_STRATUM, MIN_MODELS = 0.01, 0.02, 15, 150
OFFSET = 1.0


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
cn = pd.read_parquet(f"{DATA}/cn_target_genes_subset.parquet")
cn = cn.drop(columns=[c for c in cn.columns if c.startswith("Unnamed")])
# 80 model ids appear more than once with different sequencings and different
# values, so the default entry is taken rather than the first row.
cn = cn[cn.IsDefaultEntryForModel.astype(str).str.strip().str.lower()
        .isin(["yes", "true", "1"])].drop_duplicates("ModelID").set_index("ModelID")
genes = [c for c in cn.columns if str(cn[c].dtype) == "float64"]
log(f"copy number: {len(cn)} default-entry models, {len(genes)} genes")
raw = cn[genes].to_numpy(float)
log(f"  raw range {np.nanmin(raw):.3g} to {np.nanmax(raw):.2f}, "
    f"median {np.nanmedian(raw):.4f}, values over 50: {int((raw > 50).sum())}")

resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
meta_all = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease"]].copy()
meta_all["bad"] = meta_all.OncotreeLineage.eq("Fibroblast") | meta_all.OncotreePrimaryDisease\
    .fillna("").str.contains("Engineered|Non-Cancerous", case=False, regex=True)
meta_all = meta_all[~meta_all.bad & meta_all.OncotreeLineage.notna()]
scan = pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
cmap = pd.read_parquet(f"{DATA}/prism_gdsc_compound_map.parquet")
name2id = dict(zip(cmap.DRUG_NAME, cmap.DRUG_ID))

rows = []
for i, s in enumerate(scan.itertuples(), 1):
    if i % 50 == 0: log(f"  {i}/{len(scan)} pairs, {len(rows)} recorded")
    rec = {"drug": s.drug, "target_gene": s.target_gene, "platform": s.platform,
           "scan_verdict": s.verdict, "scan_increment": s.increment}
    sub = resp[resp.dataset == s.platform]
    sub = sub[sub.DRUG_NAME == s.drug] if "DRUG_NAME" in resp.columns \
        else sub[sub.DRUG_ID == name2id.get(s.drug)]
    if not len(sub) or s.target_gene not in cn.columns:
        rec.update({"n_models": 0, "tested": False,
                    "reason": "no column in the release" if len(sub) else "no response data"})
        rows.append(rec); continue
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    ids = [m for m in ser.index if m in cn.index and m in meta_all.index
           and np.isfinite(cn.at[m, s.target_gene])]
    n = len(ids)
    rec["n_models"] = n
    if n < MIN_MODELS:
        rec.update({"tested": False, "reason": "below the model floor"}); rows.append(rec); continue
    rec["tested"] = True
    y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
    x = np.log2(cn.loc[ids, s.target_gene].to_numpy(float) + OFFSET)
    rec["max_relative_cn"] = float(cn.loc[ids, s.target_gene].max())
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
            rr, _ = stats.spearmanr(x[sel], y[sel])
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
df.to_parquet(f"{OUT}/cn_shape.parquet", index=False)
t = df[df.tested == True]
summ = {"bootstrap": BOOT, "offset": OFFSET, "transform": "log2(relative copy number + 1)",
        "models_default_entry": int(len(cn)),
        "raw_min": float(np.nanmin(raw)), "raw_max": float(np.nanmax(raw)),
        "raw_median": float(np.nanmedian(raw)), "values_over_50": int((raw > 50).sum()),
        "pairs": int(len(df)), "pairs_tested": int(len(t)),
        "distinct_genes_tested": int(t.target_gene.nunique()),
        "claim_family": int(t.in_claim_family.sum()),
        "verdicts": t.verdict.value_counts().to_dict(),
        "family_verdicts": t[t.in_claim_family].verdict.value_counts().to_dict(),
        "survivors": t[t.verdict == "survives"][
            ["drug", "target_gene", "platform", "n_models", "increment", "ci_lo",
             "max_relative_cn", "scan_verdict"]].to_dict("records")}
json.dump(summ, open(f"{OUT}/cn_shape.json", "w"), indent=1, default=str)
log(json.dumps({k: v for k, v in summ.items() if k != "survivors"}, indent=1))
