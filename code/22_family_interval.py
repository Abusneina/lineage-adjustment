#!/usr/bin/env python3
"""
Step 22: an interval that carries both fold and sampling variability, applied
to the whole claim family.

Post hoc. Nothing here is covered by any preregistration, and the frozen scan
is unchanged.

For each pair that meets the claim condition in the frozen scan (marginal p
below 0.01 and a negative marginal Spearman correlation), the increment is
recomputed under 15 independent fold assignments. Within each assignment the
paired percentile bootstrap is drawn 600 times. The 9,000 draws are pooled, so
the resulting interval carries fold assignment as well as resampling. Each pair
is then classified from the pooled interval under the rule and the margins of
the frozen scan.

Reads the same three read-only data files as 21_posthoc.py and the frozen
scan. Writes out/family_interval.parquet and out/family_interval.json.
"""
import importlib.util
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "posthoc", os.path.join(_here, "21_posthoc.py"))
ph = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ph)

OUT = ph.OUT
DATA = ph.DATA
FOLDS = ph.FOLDS
N_ASSIGNMENTS = 15
BOOT_EACH = 600


def main():
    rng = np.random.default_rng(ph.SEED + 22)
    expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
    if "ModelID" in expr.columns:
        expr = expr.set_index("ModelID")
    expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
    resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
    at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
    scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")

    meta = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease",
                                    "C1_growth_rate"]].copy()
    meta = meta.rename(columns={"C1_growth_rate": "growth_rate"})
    meta["is_fibroblast"] = meta["OncotreeLineage"].eq("Fibroblast")
    meta["is_engineered"] = meta["OncotreePrimaryDisease"].fillna("").str.contains(
        "Engineered|Non-Cancerous", case=False, regex=True)

    fam = scan[(scan["p_raw"] < 0.01) & (scan["spearman_raw"] < 0)].copy()
    ph.log(f"[22] claim family: {len(fam)} pairs, {N_ASSIGNMENTS} fold "
           f"assignments x {BOOT_EACH} bootstrap draws each")

    rows, ci_hi_frozen = [], []
    for k, r in enumerate(fam.itertuples(), 1):
        if r.target_gene not in expr.columns:
            continue
        pan = ph.Panel(expr, resp, meta, int(r.drug_id), r.platform,
                       r.target_gene)
        if not pan.ok:
            continue
        base = pan.design()
        full = np.hstack([base, pan.z(pan.x)])
        draws, incs = [], []
        for _ in range(N_ASSIGNMENTS):
            folds = rng.permutation(np.arange(pan.n) % FOLDS)
            p_b = ph.ofold_pred(base, pan.y, folds)
            p_f = ph.ofold_pred(full, pan.y, folds)
            incs.append(ph.r2(pan.y, p_f) - ph.r2(pan.y, p_b))
            draws.append(ph.boot_ci(pan.y, p_b, p_f, rng, BOOT_EACH))
        pool = np.concatenate(draws)
        lo, hi = np.nanpercentile(pool, [2.5, 97.5])
        rho, prho = stats.spearmanr(pan.x, pan.y)
        raw_ok = (prho < 0.01) and (rho < 0)
        pooled_rho, _ = ph.pooled_within(pan.x, pan.y, pan.lineage)
        wok = pooled_rho < 0 if np.isfinite(pooled_rho) else False
        ci_hi_frozen.append(float(r.ci_hi))
        rows.append({
            "drug": r.drug, "target_gene": r.target_gene,
            "n_models": int(pan.n),
            "verdict_frozen": r.verdict,
            "increment_frozen": float(r.increment),
            "ci_lo_frozen": float(r.ci_lo),
            "ci_hi_frozen": float(r.ci_hi),
            "increment_median": float(np.median(incs)),
            "increment_spread": float(np.max(incs) - np.min(incs)),
            "pooled_ci_lo": float(lo), "pooled_ci_hi": float(hi),
            "class_pooled": ph.classify(lo, hi, raw_ok, wok)})
        if k % 20 == 0:
            ph.log(f"   {k}/{len(fam)}")

    df = pd.DataFrame(rows)
    scan_hi = pd.Series(ci_hi_frozen)
    df.to_parquet(f"{OUT}/family_interval.parquet")

    moved = df[df["verdict_frozen"] != df["class_pooled"]]
    res = {
        "note": ("Post hoc. The interval pools 15 fold assignments with 600 "
                 "bootstrap draws in each, so it carries fold assignment as "
                 "well as resampling. The frozen scan is unchanged. Half widths "
                 "are (upper minus lower) divided by two in both cases."),
        "fold_assignments": N_ASSIGNMENTS,
        "bootstrap_per_assignment": BOOT_EACH,
        "pairs_in_family": int(len(fam)),
        "pairs_rebuilt": int(len(df)),
        "classification_frozen": df["verdict_frozen"].value_counts().to_dict(),
        "classification_pooled": df["class_pooled"].value_counts().to_dict(),
        "median_half_width_frozen": round(float(
            ((scan_hi - df["ci_lo_frozen"].values) / 2).median()), 4),
        "median_half_width_pooled": round(float(
            ((df["pooled_ci_hi"] - df["pooled_ci_lo"]) / 2).median()), 4),
        "median_spread_of_increment_across_assignments": round(float(
            df["increment_spread"].median()), 4),
        "max_spread_of_increment_across_assignments": round(float(
            df["increment_spread"].max()), 4),
        "pairs_that_change_class": int(len(moved)),
        "changes": moved.groupby(
            ["verdict_frozen", "class_pooled"]).size().reset_index(
            name="n").to_dict(orient="records")}
    json.dump(res, open(f"{OUT}/family_interval.json", "w"), indent=1)
    ph.log(json.dumps(res, indent=1))
    ph.log(f"wrote {OUT}/family_interval.json")


if __name__ == "__main__":
    main()
