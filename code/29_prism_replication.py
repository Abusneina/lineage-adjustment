#!/usr/bin/env python3
"""
Step 29: replication of the scan in PRISM Repurposing 24Q2 primary screen.

The rule was fixed in out/2026-12-24_1615_PRISM_replication_rule.docx before
any PRISM response value was read. Procedure identical to the frozen scan,
except the model floor, set to 100 in advance because PRISM shares only 541
of the 975 panel models.

Inputs (read only):
  data/prism_primary_shared_subset.parquet   279 compounds x 541 ACH models,
      single-dose log fold change, sha256 c2ad73e9...b79891
  data/prism_gdsc_compound_map.parquet       GDSC name to Broad id, by name
  data/expression_target_genes_subset.parquet
  data/analysis_table.parquet
  out/review_audit_scan_with_q.parquet       the frozen scan with q values
Writes out/prism_replication.parquet and out/prism_replication.json
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT = 20261224, 5, 2000
MIN_MODELS_PRISM = 100          # fixed in the rule file, before any value read
MIN_STRATUM = 15
ZERO_MARGIN, EQUIV_MARGIN, RIDGE = 0.01, 0.02, 1e-6


def log(m):
    print(m, flush=True)


def ofold_pred(X, y, folds):
    p = np.zeros_like(y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        p[te] = X[te] @ np.linalg.solve(A, Xt.T @ y[tr])
    return p


def r2(y, p):
    return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def boot_ci(y, p_base, p_full, rng, boot=BOOT):
    n = len(y)
    S = rng.integers(0, n, (boot, n))
    ys = y[S]
    tot = ((ys - ys.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    num = (((ys - p_base[S]) ** 2).sum(axis=1)
           - ((ys - p_full[S]) ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(tot > 0, num / tot, np.nan)
    return np.nanpercentile(b, [2.5, 97.5])


def outcome(lo, hi):
    """The four categories fixed in the rule file."""
    if lo > ZERO_MARGIN:
        return "replicated"
    if hi < EQUIV_MARGIN:
        return "not_replicated"
    return "inconclusive_in_prism"


def main():
    rng = np.random.default_rng(SEED)
    expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
    if "ModelID" in expr.columns:
        expr = expr.set_index("ModelID")
    expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
    at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
    meta = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease"]].copy()
    meta["is_fibroblast"] = meta["OncotreeLineage"].eq("Fibroblast")
    meta["is_engineered"] = meta["OncotreePrimaryDisease"].fillna("").str.contains(
        "Engineered|Non-Cancerous", case=False, regex=True)

    pr = pd.read_parquet(f"{DATA}/prism_primary_shared_subset.parquet")
    pr["broad_id_base"] = pr["broad_id"].str.replace("^BRD:", "", regex=True)
    pr = pr.drop(columns=["broad_id"]).set_index("broad_id_base")
    cmap = pd.read_parquet(f"{DATA}/prism_gdsc_compound_map.parquet")
    name2brd = dict(zip(cmap["DRUG_NAME"], cmap["broad_id_base"]))
    scan = pd.read_parquet(f"{OUT}/review_audit_scan_with_q.parquet")
    log(f"PRISM matrix {pr.shape[0]} compounds x {pr.shape[1]} models; "
        f"scan {len(scan)} pairs; map {len(cmap)} names")

    rows, done = [], 0
    for _, s in scan.iterrows():
        done += 1
        if done % 50 == 0:
            log(f"  {done}/{len(scan)} pairs considered, {len(rows)} fitted")
        brd = name2brd.get(s["drug"])
        gene = s["target_gene"]
        rec = {"drug": s["drug"], "target_gene": gene, "platform": s["platform"],
               "scan_verdict": s["verdict"], "scan_increment": s["increment"],
               "scan_ci_lo": s["ci_lo"], "scan_ci_hi": s["ci_hi"],
               "scan_n": s["n_models"], "broad_id_base": brd}
        if brd is None or brd not in pr.index or gene not in expr.columns:
            rec.update(prism_outcome="not_tested",
                       reason="compound unmatched" if brd is None else
                              ("compound absent from the primary matrix"
                               if brd not in pr.index else "gene not in the subset"))
            rows.append(rec)
            continue
        ser = pr.loc[brd]
        if isinstance(ser, pd.DataFrame):
            ser = ser.mean(axis=0)
        ser = ser.dropna()
        ids = [m for m in ser.index if m in expr.index and m in meta.index]
        md = meta.loc[ids]
        md = md[~md["is_fibroblast"] & ~md["is_engineered"]
                & md["OncotreeLineage"].notna()]
        ids = [m for m in md.index if np.isfinite(expr.at[m, gene])]
        rec["prism_n"] = len(ids)
        if len(ids) < MIN_MODELS_PRISM:
            rec.update(prism_outcome="not_tested",
                       reason=f"only {len(ids)} shared models, floor is {MIN_MODELS_PRISM}")
            rows.append(rec)
            continue
        md = md.loc[ids]
        y = ser[ids].to_numpy(dtype=float)
        y = (y - y.mean()) / y.std()
        x = expr.loc[ids, gene].to_numpy(dtype=float)
        L = pd.get_dummies(md["OncotreeLineage"]).to_numpy(float)
        n = len(ids)
        folds = rng.permutation(n) % FOLDS
        base = np.hstack([np.ones((n, 1)), L])
        full = np.hstack([base, ((x - x.mean()) / x.std()).reshape(-1, 1)])
        p_b, p_f = ofold_pred(base, y, folds), ofold_pred(full, y, folds)
        inc = r2(y, p_f) - r2(y, p_b)
        lo, hi = boot_ci(y, p_b, p_f, rng)
        rho, pval = stats.spearmanr(x, y)
        rec.update(prism_increment=float(inc), prism_ci_lo=float(lo),
                   prism_ci_hi=float(hi), prism_spearman=float(rho),
                   prism_p=float(pval), prism_outcome=outcome(lo, hi), reason="")
        rows.append(rec)

    df = pd.DataFrame(rows)
    df.to_parquet(f"{OUT}/prism_replication.parquet", index=False)

    fam = scan[(scan.claimed_direction) & (scan.p_raw < 0.01)]
    fam_key = set(zip(fam.drug, fam.target_gene, fam.platform))
    df["in_family"] = [ (d, g, p) in fam_key for d, g, p in
                        zip(df.drug, df.target_gene, df.platform) ]
    summ = {
        "seed": SEED, "bootstrap": BOOT, "model_floor": MIN_MODELS_PRISM,
        "matrix_sha256": "c2ad73e932bddad5d1cd065757fc32a63402bb6db2f3fc49756e367a63b79891",
        "pairs_considered": int(len(df)),
        "pairs_tested": int((df.prism_outcome != "not_tested").sum()),
        "outcomes_all": df.prism_outcome.value_counts().to_dict(),
        "survivors": df[df.scan_verdict == "survives"][
            ["drug", "target_gene", "platform", "scan_increment", "prism_n",
             "prism_increment", "prism_ci_lo", "prism_ci_hi", "prism_spearman",
             "prism_outcome", "reason"]].to_dict("records"),
        "family_outcomes": df[df.in_family].prism_outcome.value_counts().to_dict(),
        "family_tested": int((df.in_family & (df.prism_outcome != "not_tested")).sum()),
        "family_total": int(df.in_family.sum()),
    }
    with open(f"{OUT}/prism_replication.json", "w") as fh:
        json.dump(summ, fh, indent=1)
    log(json.dumps({k: v for k, v in summ.items() if k != "survivors"}, indent=1))
    for r in summ["survivors"]:
        log(f"  {r['drug']:<14} {r['target_gene']:<6} {r['platform']} "
            f"GDSC {r['scan_increment']:+.4f} | PRISM n={r.get('prism_n')} "
            f"inc={r.get('prism_increment')} "
            f"[{r.get('prism_ci_lo')}, {r.get('prism_ci_hi')}] "
            f"{r['prism_outcome']} {r['reason']}")


main()
