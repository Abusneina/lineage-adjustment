#!/usr/bin/env python3
"""
Step 21: the post hoc analyses asked for in the review of 24 December 2026.

All of it is post hoc. Nothing here is covered by any preregistration, and no
part of it changes the frozen scan, which stays as deposited.

Inputs, all read-only:
  data/expression_target_genes_subset.parquet  model x target gene expression,
      log2(TPM+1), default entry per model, cut from
      OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv (DepMap 26Q3)
  data/gdsc_panel.parquet                      GDSC1 and GDSC2 fitted dose
      response, LN_IC50 per DepMap ModelID
  data/analysis_table.parquet                  lineage, primary disease and
      averaged growth rate per model
  out/biomarker_scan_drug_target.parquet       the frozen scan

Analyses:
  0  Reproduction check. The increment is recomputed for every pair of the
     frozen scan and compared with the deposited value. Fold assignment is
     drawn afresh, so agreement is expected to be close rather than exact.
  1  Permutation nulls, 400 draws each, for the two pairs the scan classified
     as surviving while meeting the masked condition: crizotinib against ALK
     and dacomitinib (PF-00299804) against ERBB2. Same two nulls as
     10_masked_hardening.py: the marker permuted freely, and the marker
     permuted within lineage.
  2  Covariate checks for the same two pairs: growth rate, then growth rate
     with the expression of the compound's other annotated targets.
  3  Leave-one-lineage-out jackknife for the same two pairs.
  4  An interval that carries both sources of variability: 60 fold
     assignments, 500 bootstrap draws within each, pooled.
  5  A finer lineage encoding, Oncotree primary disease, with any group below
     15 models folded back into its lineage, applied to all pairs of the scan.

Writes out/posthoc_results.json and out/posthoc_finer_encoding.parquet.
"""
import json
import os
import numpy as np
import pandas as pd
from scipy import stats

ROOT = "/mnt/project-files/paperb/build"
DATA = f"{ROOT}/data"
OUT = f"{ROOT}/out"
SEED = 20261224
FOLDS = 5
BOOT = 2000
N_NULL = 400
N_FOLD_ASSIGNMENTS = 60
BOOT_PER_ASSIGNMENT = 500
MIN_MODELS = 150
MIN_STRATUM = 15
ZERO_MARGIN = 0.01
EQUIV_MARGIN = 0.02
RIDGE = 1e-6

FOCUS = [("Crizotinib", "ALK"), ("PF-00299804", "ERBB2")]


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
    return b


def classify(lo, hi, raw_as_claimed, within_as_claimed):
    if lo > ZERO_MARGIN:
        return "survives"
    if lo > 0 and not raw_as_claimed and within_as_claimed:
        return "lineage_masked"
    if raw_as_claimed and hi < EQUIV_MARGIN:
        return "lineage_explained"
    if not raw_as_claimed and lo <= 0:
        return "no_association"
    return "inconclusive"


def pooled_within(x, y, lineage):
    strata = {}
    for lin in np.unique(lineage):
        sel = np.where(lineage == lin)[0]
        if sel.size >= MIN_STRATUM and x[sel].std() > 1e-9:
            rr, pp = stats.spearmanr(x[sel], y[sel])
            strata[str(lin)] = (int(sel.size), float(rr), float(pp))
    if not strata:
        return float("nan"), strata
    w = sum(v[0] for v in strata.values())
    return sum(v[0] * v[1] for v in strata.values()) / w, strata


class Panel:
    """Response, marker and model covariates for one drug and target gene."""

    def __init__(self, expr, resp, meta, drug_id, platform, gene):
        sub = resp[(resp["DRUG_ID"] == drug_id)
                   & (resp["dataset"] == platform)]
        ser = sub.groupby("ModelID")["LN_IC50"].mean()
        ids = [m for m in ser.index if m in expr.index and m in meta.index]
        md = meta.loc[ids]
        md = md[~md["is_fibroblast"] & ~md["is_engineered"]
                & md["OncotreeLineage"].notna()]
        ids = [m for m in md.index if np.isfinite(expr.at[m, gene])] \
            if gene in expr.columns else []
        self.ok = len(ids) >= MIN_MODELS
        if not self.ok:
            self.n = len(ids)
            return
        md = md.loc[ids]
        y = np.array([float(ser[m]) for m in ids])
        self.y = (y - y.mean()) / y.std()
        self.x = expr.loc[ids, gene].to_numpy(dtype=float)
        self.ids = ids
        self.meta = md
        self.lineage = md["OncotreeLineage"].to_numpy()
        self.L = pd.get_dummies(md["OncotreeLineage"]).to_numpy(float)
        gr = md["growth_rate"].to_numpy(dtype=float)
        self.growth_rate_missing = int(np.isnan(gr).sum())
        gr = np.where(np.isfinite(gr), gr, np.nanmean(gr))
        self.gr = ((gr - gr.mean()) / (gr.std() if gr.std() > 0 else 1.0))
        self.n = len(ids)

    def design(self, extra=None):
        one = np.ones((self.n, 1))
        cols = [one, self.L] + (extra or [])
        return np.hstack(cols)

    def z(self, v):
        return ((v - v.mean()) / v.std()).reshape(-1, 1)


def increment(panel, folds, rng, x=None, extra=None, boot=BOOT):
    x = panel.x if x is None else x
    base = panel.design(extra)
    full = np.hstack([base, panel.z(x)])
    p_b = ofold_pred(base, panel.y, folds)
    p_f = ofold_pred(full, panel.y, folds)
    inc = r2(panel.y, p_f) - r2(panel.y, p_b)
    draws = boot_ci(panel.y, p_b, p_f, rng, boot)
    lo, hi = np.nanpercentile(draws, [2.5, 97.5])
    return float(inc), float(lo), float(hi)


def main():
    rng = np.random.default_rng(SEED)
    expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
    if "ModelID" in expr.columns:
        expr = expr.set_index("ModelID")
    expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
    resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
    at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
    scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
    log(f"expression: {expr.shape[0]} models x {expr.shape[1]} genes")
    log(f"response: {len(resp):,} rows, {resp['ModelID'].nunique()} models")

    meta = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease",
                                    "C1_growth_rate"]].copy()
    meta = meta.rename(columns={"C1_growth_rate": "growth_rate"})
    meta["is_fibroblast"] = meta["OncotreeLineage"].eq("Fibroblast")
    meta["is_engineered"] = meta["OncotreePrimaryDisease"].fillna("").str.contains(
        "Engineered|Non-Cancerous", case=False, regex=True)

    res = {"seed": SEED, "folds": FOLDS, "bootstrap": BOOT,
           "null_draws": N_NULL,
           "note": ("Post hoc. No preregistration covers these analyses, and "
                    "the frozen scan is unchanged."),
           "inputs": {}}
    for f in ("expression_target_genes_subset.parquet", "gdsc_panel.parquet",
              "analysis_table.parquet"):
        p = f"{DATA}/{f}"
        if os.path.exists(p):
            res["inputs"][f] = {"bytes": os.path.getsize(p)}

    # ---------------------------------------------------------------- 0
    log("[0] reproduction check across the frozen scan")
    rows = []
    for k, r in enumerate(scan.itertuples(), 1):
        if r.target_gene not in expr.columns:
            continue
        pan = Panel(expr, resp, meta, int(r.drug_id), r.platform, r.target_gene)
        if not pan.ok:
            continue
        folds = rng.permutation(np.arange(pan.n) % FOLDS)
        inc, lo, hi = increment(pan, folds, rng, boot=400)
        rho, prho = stats.spearmanr(pan.x, pan.y)
        rows.append({"drug": r.drug, "target_gene": r.target_gene,
                     "n_frozen": int(r.n_models), "n_rebuilt": pan.n,
                     "increment_frozen": float(r.increment),
                     "increment_rebuilt": inc,
                     "spearman_frozen": float(r.spearman_raw),
                     "spearman_rebuilt": float(rho),
                     "verdict_frozen": r.verdict})
        if k % 100 == 0:
            log(f"   {k}/{len(scan)}")
    rep = pd.DataFrame(rows)
    rep.to_parquet(f"{OUT}/posthoc_reproduction.parquet")
    d_inc = (rep["increment_rebuilt"] - rep["increment_frozen"]).abs()
    d_rho = (rep["spearman_rebuilt"] - rep["spearman_frozen"]).abs()
    res["reproduction"] = {
        "pairs_rebuilt": int(len(rep)),
        "pairs_in_scan": int(len(scan)),
        "models_identical": int((rep["n_frozen"] == rep["n_rebuilt"]).sum()),
        "median_abs_difference_in_spearman": round(float(d_rho.median()), 5),
        "max_abs_difference_in_spearman": round(float(d_rho.max()), 5),
        "median_abs_difference_in_increment": round(float(d_inc.median()), 5),
        "pairs_with_increment_within_0.01": int((d_inc < 0.01).sum()),
        "correlation_of_increments": round(
            float(np.corrcoef(rep["increment_frozen"],
                              rep["increment_rebuilt"])[0, 1]), 4),
        "note": ("Fold assignment is drawn afresh, so the increment is "
                 "expected to agree closely rather than exactly. The "
                 "marginal correlation does not depend on folds and should "
                 "agree to rounding.")}
    log(f"   {res['reproduction']}")

    # ---------------------------------------------------------------- 1 to 4
    res["focus_pairs"] = []
    for drug, gene in FOCUS:
        row = scan[(scan["drug"] == drug) & (scan["target_gene"] == gene)]
        r = row.iloc[0]
        log(f"[1-4] {drug} / {gene}")
        pan = Panel(expr, resp, meta, int(r["drug_id"]), r["platform"], gene)
        if not pan.ok:
            res["focus_pairs"].append({"drug": drug, "target_gene": gene,
                                       "status": f"only {pan.n} models"})
            continue
        folds = rng.permutation(np.arange(pan.n) % FOLDS)
        inc, lo, hi = increment(pan, folds, rng)
        rho, prho = stats.spearmanr(pan.x, pan.y)
        pooled, strata = pooled_within(pan.x, pan.y, pan.lineage)
        raw_ok = (prho < 0.01) and (rho < 0)
        rec = {"drug": drug, "target_gene": gene, "n_models": pan.n,
               "growth_rate_missing": pan.growth_rate_missing,
               "marginal_spearman": round(float(rho), 4),
               "marginal_p": float(f"{prho:.3g}"),
               "within_lineage_spearman": round(float(pooled), 4),
               "increment": round(inc, 4), "ci": [round(lo, 4), round(hi, 4)],
               "classification": classify(lo, hi, raw_ok,
                                          pooled < 0 if np.isfinite(pooled)
                                          else False),
               "frozen_increment": round(float(r["increment"]), 4),
               "frozen_ci": [round(float(r["ci_lo"]), 4),
                             round(float(r["ci_hi"]), 4)]}

        # 1. the two nulls
        n_masked_A = n_masked_B = 0
        inc_A, inc_B = [], []
        strata_idx = [np.where(pan.lineage == l)[0]
                      for l in np.unique(pan.lineage)]
        for j in range(N_NULL):
            xa = rng.permutation(pan.x)
            ia, la, ha = increment(pan, folds, rng, x=xa, boot=200)
            ra, pa = stats.spearmanr(xa, pan.y)
            pw, _ = pooled_within(xa, pan.y, pan.lineage)
            va = classify(la, ha, (pa < 0.01) and (ra < 0),
                          pw < 0 if np.isfinite(pw) else False)
            n_masked_A += int(va == "lineage_masked")
            inc_A.append(ia)

            xb = pan.x.copy()
            for s in strata_idx:
                xb[s] = rng.permutation(xb[s])
            ib, lb, hb = increment(pan, folds, rng, x=xb, boot=200)
            rb, pb = stats.spearmanr(xb, pan.y)
            pwb, _ = pooled_within(xb, pan.y, pan.lineage)
            vb = classify(lb, hb, (pb < 0.01) and (rb < 0),
                          pwb < 0 if np.isfinite(pwb) else False)
            n_masked_B += int(vb == "lineage_masked")
            inc_B.append(ib)
            if (j + 1) % 100 == 0:
                log(f"   null draws {j + 1}/{N_NULL}")
        inc_B = np.array(inc_B)
        rec["null_free_permutation"] = {
            "draws": N_NULL, "masked_classifications": n_masked_A,
            "mean_increment": round(float(np.mean(inc_A)), 5),
            "draws_at_or_above_observed": int(np.sum(np.array(inc_A) >= inc))}
        rec["null_within_lineage_permutation"] = {
            "draws": N_NULL, "masked_classifications": n_masked_B,
            "mean_increment": round(float(inc_B.mean()), 5),
            "draws_at_or_above_observed": int(np.sum(inc_B >= inc)),
            "empirical_p": round(float((np.sum(inc_B >= inc) + 1)
                                       / (N_NULL + 1)), 5)}

        # 2. covariates
        others = [g for g in scan[scan["drug_id"] == r["drug_id"]]["target_gene"]
                  if g != gene and g in expr.columns]
        cov = {}
        inc_g, _, _ = increment(pan, folds, rng,
                                extra=[pan.gr.reshape(-1, 1)], boot=500)
        cov["plus_growth_rate"] = round(inc_g, 4)
        extra = [pan.gr.reshape(-1, 1)]
        used = []
        for g in others:
            v = expr.loc[pan.ids, g].to_numpy(dtype=float)
            if np.isfinite(v).all() and v.std() > 1e-9:
                extra.append(pan.z(v))
                used.append(g)
        if used:
            inc_o, _, _ = increment(pan, folds, rng, extra=extra, boot=500)
            cov["plus_growth_and_other_targets"] = round(inc_o, 4)
            cov["other_targets_used"] = used
        rec["covariate_checks"] = cov

        # 3. jackknife
        drops = []
        for lin in [l for l, (nn, _, _) in strata.items()]:
            keep = pan.lineage.astype(str) != lin
            if keep.sum() < MIN_MODELS:
                continue
            yk = pan.y[keep]
            yk = (yk - yk.mean()) / yk.std()
            xk = pan.x[keep]
            mk = pan.meta[keep]
            Lk = pd.get_dummies(mk["OncotreeLineage"]).to_numpy(float)
            onek = np.ones((int(keep.sum()), 1))
            fk = rng.permutation(np.arange(int(keep.sum())) % FOLDS)
            base = np.hstack([onek, Lk])
            full = np.hstack([base, ((xk - xk.mean())
                                     / xk.std()).reshape(-1, 1)])
            p_b = ofold_pred(base, yk, fk)
            p_f = ofold_pred(full, yk, fk)
            ik = r2(yk, p_f) - r2(yk, p_b)
            dl, dh = np.nanpercentile(boot_ci(yk, p_b, p_f, rng, 500),
                                      [2.5, 97.5])
            drops.append({"dropped": lin, "n_left": int(keep.sum()),
                          "increment": round(float(ik), 4),
                          "ci_lo": round(float(dl), 4)})
        incs = [d["increment"] for d in drops]
        rec["jackknife"] = {
            "lineages_dropped": len(drops),
            "all_increments_positive": bool(all(i > 0 for i in incs)),
            "increment_min": min(incs) if incs else None,
            "increment_max": max(incs) if incs else None,
            "n_ci_lo_positive": int(sum(1 for d in drops if d["ci_lo"] > 0)),
            "most_influential_lineage": (
                min(drops, key=lambda d: d["increment"])["dropped"]
                if drops else None),
            "drops": drops}

        # 4. combined interval
        pool = []
        for a in range(N_FOLD_ASSIGNMENTS):
            fa = rng.permutation(np.arange(pan.n) % FOLDS)
            base = pan.design()
            full = np.hstack([base, pan.z(pan.x)])
            p_b = ofold_pred(base, pan.y, fa)
            p_f = ofold_pred(full, pan.y, fa)
            pool.append(boot_ci(pan.y, p_b, p_f, rng, BOOT_PER_ASSIGNMENT))
        pool = np.concatenate(pool)
        clo, chi = np.nanpercentile(pool, [2.5, 97.5])
        rec["combined_interval"] = {
            "fold_assignments": N_FOLD_ASSIGNMENTS,
            "bootstrap_per_assignment": BOOT_PER_ASSIGNMENT,
            "median": round(float(np.nanmedian(pool)), 4),
            "ci": [round(float(clo), 4), round(float(chi), 4)],
            "share_of_draws_above_zero_margin": round(
                float(np.nanmean(pool > ZERO_MARGIN)), 3)}
        res["focus_pairs"].append(rec)
        log(f"   {json.dumps({k: v for k, v in rec.items() if k != 'jackknife'})[:400]}")
        json.dump(res, open(f"{OUT}/posthoc_results.json", "w"), indent=1)

    # ---------------------------------------------------------------- 5
    log("[5] finer lineage encoding, Oncotree primary disease")
    fine = meta["OncotreePrimaryDisease"].copy()
    counts = fine.value_counts()
    small = set(counts[counts < MIN_STRATUM].index)
    meta["FineGroup"] = [
        (lin if (dis in small or pd.isna(dis)) else dis)
        for lin, dis in zip(meta["OncotreeLineage"],
                            meta["OncotreePrimaryDisease"])]
    rows = []
    for k, r in enumerate(scan.itertuples(), 1):
        if r.target_gene not in expr.columns:
            continue
        pan = Panel(expr, resp, meta, int(r.drug_id), r.platform, r.target_gene)
        if not pan.ok:
            continue
        folds = rng.permutation(np.arange(pan.n) % FOLDS)
        F = pd.get_dummies(pan.meta["FineGroup"]).to_numpy(float)
        one = np.ones((pan.n, 1))
        xz = pan.z(pan.x)
        base_c = np.hstack([one, pan.L])
        base_f = np.hstack([one, F])
        p_c = ofold_pred(base_c, pan.y, folds)
        p_cm = ofold_pred(np.hstack([base_c, xz]), pan.y, folds)
        p_f = ofold_pred(base_f, pan.y, folds)
        p_fm = ofold_pred(np.hstack([base_f, xz]), pan.y, folds)
        inc_c = r2(pan.y, p_cm) - r2(pan.y, p_c)
        inc_f = r2(pan.y, p_fm) - r2(pan.y, p_f)
        lo_c, hi_c = np.nanpercentile(boot_ci(pan.y, p_c, p_cm, rng, 500),
                                      [2.5, 97.5])
        lo_f, hi_f = np.nanpercentile(boot_ci(pan.y, p_f, p_fm, rng, 500),
                                      [2.5, 97.5])
        rho, prho = stats.spearmanr(pan.x, pan.y)
        raw_ok = (prho < 0.01) and (rho < 0)
        pooled, _ = pooled_within(pan.x, pan.y, pan.lineage)
        wok = pooled < 0 if np.isfinite(pooled) else False
        rows.append({
            "drug": r.drug, "target_gene": r.target_gene, "n_models": pan.n,
            "groups_lineage": int(pan.L.shape[1]), "groups_fine": int(F.shape[1]),
            "increment_lineage": float(inc_c), "ci_lo_lineage": float(lo_c),
            "increment_fine": float(inc_f), "ci_lo_fine": float(lo_f),
            "verdict_frozen": r.verdict,
            "class_lineage": classify(lo_c, hi_c, raw_ok, wok),
            "class_fine": classify(lo_f, hi_f, raw_ok, wok)})
        if k % 100 == 0:
            log(f"   {k}/{len(scan)}")
    fdf = pd.DataFrame(rows)
    fdf.to_parquet(f"{OUT}/posthoc_finer_encoding.parquet")
    frozen_surv = fdf[fdf["verdict_frozen"] == "survives"]
    res["finer_encoding"] = {
        "grouping": ("Oncotree primary disease, with any group below 15 "
                     "models folded back into its Oncotree lineage"),
        "pairs": int(len(fdf)),
        "median_groups_lineage": int(fdf["groups_lineage"].median()),
        "median_groups_fine": int(fdf["groups_fine"].median()),
        "survivors_under_lineage": int((fdf["class_lineage"] == "survives").sum()),
        "survivors_under_fine": int((fdf["class_fine"] == "survives").sum()),
        "frozen_survivors_still_surviving_fine": int(
            (frozen_surv["class_fine"] == "survives").sum()),
        "frozen_survivors_rebuilt": int(len(frozen_surv)),
        "median_increment_ratio_on_frozen_survivors": round(float(
            (frozen_surv["increment_fine"]
             / frozen_surv["increment_lineage"].replace(0, np.nan)).median()), 3),
        "classification_changes": fdf.groupby(
            ["class_lineage", "class_fine"]).size().reset_index(
            name="n").to_dict(orient="records")}
    log(f"   {json.dumps(res['finer_encoding'])[:400]}")

    json.dump(res, open(f"{OUT}/posthoc_results.json", "w"), indent=1)
    log(f"wrote {OUT}/posthoc_results.json")


if __name__ == "__main__":
    main()
