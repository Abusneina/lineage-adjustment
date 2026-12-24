#!/usr/bin/env python3
"""
Step 20: the audit behind the revision of 24 December 2026.

Five things the reviews asked for that can be settled from the frozen result
tables without refitting anything.

  1. Survivor accounting. How many of the 482 pairs are classified as
     surviving, how many of those sit among the 157 claims with marginal
     support in the claimed direction, and what the remainder are.
  2. Multiple testing. Benjamini-Hochberg q values across the 482 marginal
     tests, and the largest q among the 157.
  3. Sensitivity to the marginal threshold that defines the claim family.
  4. Sensitivity to the two margins, over a five-fold range.
  5. Two-sided equivalence. How many lineage-explained claims satisfy an
     interval contained in [-equivalence, +equivalence], rather than the
     one-sided upper-bound rule used in the original classification.

Writes out/review_audit.json. Nothing here refits a model.
"""
import json
import numpy as np
import pandas as pd

ROOT = "/mnt/project-files/paperb/build"
OUT = f"{ROOT}/out"
ZERO_MARGIN = 0.01
EQUIV_MARGIN = 0.02
GRID = [0.005, 0.01, 0.02, 0.03, 0.05]
THRESHOLDS = [0.05, 0.01, 0.001, 0.0001]


def log(m):
    print(m, flush=True)


def bh(p):
    p = np.asarray(p, dtype=float)
    m = p.size
    order = np.argsort(p)
    q = np.empty(m)
    qv = p[order] * m / np.arange(1, m + 1)
    qv = np.minimum.accumulate(qv[::-1])[::-1]
    q[order] = np.clip(qv, 0, 1)
    return q


def main():
    s = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
    log(f"{len(s)} pairs")
    claimed = (s["p_raw"] < 0.01) & (s["spearman_raw"] < 0)
    s = s.assign(q_raw=bh(s["p_raw"].to_numpy()),
                 claimed_direction=claimed)
    out = {"pairs": int(len(s)), "compounds": int(s["drug"].nunique()),
           "target_genes": int(s["target_gene"].nunique()),
           "marginal_threshold": 0.01,
           "zero_margin": ZERO_MARGIN, "equivalence_margin": EQUIV_MARGIN}

    # ---- 1. survivor accounting
    surv = s[s["verdict"] == "survives"]
    in_family = surv[surv["claimed_direction"]]
    out_family = surv[~surv["claimed_direction"]]
    out["survivor_accounting"] = {
        "claims_with_marginal_support": int(claimed.sum()),
        "verdicts_within_claim_family":
            s[claimed]["verdict"].value_counts().to_dict(),
        "survives_across_all_pairs": int(len(surv)),
        "survives_within_claim_family": int(len(in_family)),
        "survives_outside_claim_family": [
            {"drug": r.drug, "target_gene": r.target_gene,
             "marginal_spearman": round(float(r.spearman_raw), 3),
             "marginal_p": float(f"{r.p_raw:.3g}"),
             "increment": round(float(r.increment), 4),
             "ci": [round(float(r.ci_lo), 4), round(float(r.ci_hi), 4)],
             "within_lineage_spearman": round(
                 float(r.within_lineage_spearman), 3),
             "within_lineage_direction": (
                 "as claimed" if r.within_lineage_spearman < 0
                 else "opposite to the claim")}
            for r in out_family.itertuples()],
        "note": ("The classification rule is evaluated in order, so a pair "
                 "whose lower bound exceeds the zero margin is classified as "
                 "surviving even when it also meets the masked condition.")}
    log(f"  survives: {len(surv)} of {len(s)}, {len(in_family)} inside the "
        f"claim family")

    # ---- 2. multiple testing
    fam = s[claimed]
    out["multiple_testing"] = {
        "procedure": "Benjamini-Hochberg across all 482 marginal tests",
        "q_le_0.05": int((s["q_raw"] <= 0.05).sum()),
        "q_le_0.10": int((s["q_raw"] <= 0.10).sum()),
        "claim_family_passing_q_0.05": int((fam["q_raw"] <= 0.05).sum()),
        "largest_q_in_claim_family": round(float(fam["q_raw"].max()), 5)}
    log(f"  BH: largest q in the claim family "
        f"{out['multiple_testing']['largest_q_in_claim_family']}")

    # ---- 3. marginal threshold
    # The stored verdict was assigned with the marginal threshold at 0.01, and
    # the condition for lineage_explained reads that threshold, so the rule has
    # to be reapplied rather than the stored labels recounted.
    def classify(row, thr, zero=ZERO_MARGIN, equiv=EQUIV_MARGIN):
        raw_as_claimed = (row.p_raw < thr) and (row.spearman_raw < 0)
        within_as_claimed = row.within_lineage_spearman < 0
        if row.ci_lo > zero:
            return "survives"
        if row.ci_lo > 0 and not raw_as_claimed and within_as_claimed:
            return "lineage_masked"
        if raw_as_claimed and row.ci_hi < equiv:
            return "lineage_explained"
        if not raw_as_claimed and row.ci_lo <= 0:
            return "no_association"
        return "inconclusive"

    rows = []
    for t in THRESHOLDS:
        fam_t = s[(s["p_raw"] < t) & (s["spearman_raw"] < 0)]
        counts = {}
        for r in fam_t.itertuples():
            v = classify(r, t)
            counts[v] = counts.get(v, 0) + 1
        rec = {"threshold": t, "claims": int(len(fam_t)),
               "survives": counts.get("survives", 0),
               "lineage_explained": counts.get("lineage_explained", 0),
               "inconclusive": counts.get("inconclusive", 0),
               "lineage_masked": counts.get("lineage_masked", 0),
               "no_association": counts.get("no_association", 0)}
        assert sum(rec[k] for k in ("survives", "lineage_explained",
                                    "inconclusive", "lineage_masked",
                                    "no_association")) == rec["claims"]
        rows.append(rec)
        log(f"  p<{t:g}: {rec}")
    out["marginal_threshold_sensitivity"] = rows

    # ---- 4. margins
    rows = []
    for z in GRID:
        eq = 2 * z
        counts = {}
        for r in fam.itertuples():
            v = classify(r, 0.01, zero=z, equiv=eq)
            counts[v] = counts.get(v, 0) + 1
        rec = {"zero_margin": z, "equivalence_margin": round(eq, 3),
               "survives": counts.get("survives", 0),
               "lineage_explained": counts.get("lineage_explained", 0),
               "inconclusive": counts.get("inconclusive", 0),
               "survives_across_all_pairs": int((s["ci_lo"] > z).sum())}
        assert (rec["survives"] + rec["lineage_explained"]
                + rec["inconclusive"]) == len(fam)
        rows.append(rec)
        log(f"  margin {z}: {rec}")
    out["margin_sensitivity"] = rows

    # ---- 5. two-sided equivalence
    le = s[s["verdict"] == "lineage_explained"]
    two_sided = (le["ci_lo"] > -EQUIV_MARGIN) & (le["ci_hi"] < EQUIV_MARGIN)
    out["two_sided_equivalence"] = {
        "lineage_explained": int(len(le)),
        "interval_inside_two_sided_margin": int(two_sided.sum()),
        "lower_bound_below_minus_margin": int((le["ci_lo"]
                                               <= -EQUIV_MARGIN).sum()),
        "most_negative_lower_bound": round(float(le["ci_lo"].min()), 4),
        "most_negative_increment": round(float(le["increment"].min()), 4)}
    log(f"  two-sided: {out['two_sided_equivalence']}")

    # ---- platform composition, asked about GDSC1 and GDSC2 pooling
    out["platform"] = {
        "all_pairs": s["platform"].value_counts().to_dict(),
        "survivors": surv["platform"].value_counts().to_dict(),
        "claim_family": fam["platform"].value_counts().to_dict()}

    s[["drug", "target_gene", "platform", "n_models", "spearman_raw", "p_raw",
       "q_raw", "increment", "ci_lo", "ci_hi", "within_lineage_spearman",
       "claimed_direction", "verdict"]].to_parquet(
        f"{OUT}/review_audit_scan_with_q.parquet")
    with open(f"{OUT}/review_audit.json", "w") as fh:
        json.dump(out, fh, indent=2)
    log(f"wrote {OUT}/review_audit.json")


if __name__ == "__main__":
    main()
