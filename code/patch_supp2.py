#!/usr/bin/env python3
"""Add Supplementary Note 2 (the post hoc analyses) and Figure S5."""
import io
P = "/mnt/project-files/paperb/build/code/19_supplementary.py"
s = io.open(P, encoding="utf-8").read()

anchor = 'out = f"{ROOT}/{STAMP}_Supplementary_data.docx"'
assert anchor in s

block = '''
# ---------------- Supplementary Note 2 ----------------
import pandas as pd

pos = json.load(open(f"{OUT}/posthoc_results.json"))
fam = json.load(open(f"{OUT}/family_interval.json"))
rep = pos["reproduction"]
fe = pos["finer_encoding"]
cz = [f for f in pos["focus_pairs"] if f["drug"] == "Crizotinib"][0]
dc = [f for f in pos["focus_pairs"] if f["drug"] == "PF-00299804"][0]

doc.add_page_break()
P("Supplementary Note 2. Post hoc analyses", bold=True, size=12, space=6)
P("The analyses in this note were run after an independent review of the "
  "submitted draft. No preregistration covers them, and none of them changes "
  "the frozen scan, whose counts stand as deposited. They use the same five "
  "folds, the same ridge term, the same margins and the same paired "
  "percentile bootstrap as the primary analysis, under seed "
  f"{pos['seed']}, and they read the release files rather than the frozen "
  "tables. Section 3.3 of the manuscript reports them, and the result files "
  "posthoc_results.json, posthoc_reproduction.parquet, "
  "posthoc_finer_encoding.parquet, posthoc_per_lineage.parquet, "
  "family_interval.json and family_interval.parquet are in the deposit.",
  size=10, space=10)

P("Reproduction of the frozen scan", bold=True, size=11, space=4)
P("Every pair of the frozen scan was rebuilt from the release files. The "
  "fold assignment is drawn afresh, so the increment is expected to agree "
  "closely rather than exactly, while the marginal correlation does not "
  "depend on folds and should agree to rounding.", size=10, space=6)
table(["Quantity", "Value"],
      [["Pairs rebuilt", f"{rep['pairs_rebuilt']} of {rep['pairs_in_scan']}"],
       ["Pairs with an identical model count", str(rep["models_identical"])],
       ["Median absolute difference in Spearman correlation",
        f"{rep['median_abs_difference_in_spearman']:.3f}"],
       ["Largest absolute difference in Spearman correlation",
        f"{rep['max_abs_difference_in_spearman']:.3f}"],
       ["Median absolute difference in increment",
        f"{rep['median_abs_difference_in_increment']:.4f}"],
       ["Pairs whose increment agrees within 0.01",
        str(rep["pairs_with_increment_within_0.01"])],
       ["Correlation of rebuilt against deposited increments",
        f"{rep['correlation_of_increments']:.3f}"]],
      [11.0, 5.5])

P("Supplementary Table S2. The two pairs reported as masked in substance",
  bold=True, size=11, space=4)
P("Both nulls permute the marker on the real response vector, freely and "
  "within lineage, 400 draws each. The combined interval pools 60 fold "
  "assignments with 500 bootstrap draws in each.", size=10, space=6)
rows = []
for r, nm in ((cz, "Crizotinib, ALK"), (dc, "Dacomitinib, ERBB2")):
    ci = r["combined_interval"]
    rows.append([nm, str(r["n_models"]),
                 f"{r['increment']:.4f}",
                 f"{r['ci'][0]:.4f} to {r['ci'][1]:.4f}",
                 f"{r['null_free_permutation']['masked_classifications']} of 400",
                 f"{r['null_within_lineage_permutation']['masked_classifications']} of 400",
                 f"{r['null_within_lineage_permutation']['empirical_p']:.4f}",
                 f"{r['covariate_checks']['plus_growth_rate']:.4f}",
                 f"{r['covariate_checks']['plus_growth_and_other_targets']:.4f}",
                 f"{ci['median']:.4f} ({ci['ci'][0]:.4f} to {ci['ci'][1]:.4f})"])
table(["Pair", "Models", "Increment", "95 percent interval",
       "Masked under free permutation",
       "Masked within lineage", "Empirical p",
       "With growth rate", "With other targets",
       "Combined fold and sampling interval"],
      rows, [2.6, 1.2, 1.5, 2.2, 1.9, 1.7, 1.3, 1.5, 1.6, 2.5])

P("Supplementary Table S3. Leave-one-lineage-out jackknife for the same two "
  "pairs", bold=True, size=11, space=4)
P("Each row drops one lineage with at least 15 models and refits. Lineages "
  "below that size are not dropped separately.", size=10, space=6)
jrows = []
for r, nm in ((cz, "Crizotinib, ALK"), (dc, "Dacomitinib, ERBB2")):
    for d in r["jackknife"]["drops"]:
        jrows.append([nm, d["dropped"], str(d["n_left"]),
                      f"{d['increment']:.4f}", f"{d['ci_lo']:.4f}"])
table(["Pair", "Lineage dropped", "Models left", "Increment",
       "Lower bound"], jrows, [4.0, 4.6, 2.2, 2.6, 2.6])

P("Supplementary Table S4. An interval combining fold assignment with "
  "sampling variability, across the claim family", bold=True, size=11,
  space=4)
P(f"The interval pools {fam['fold_assignments']} fold assignments with "
  f"{fam['bootstrap_per_assignment']} bootstrap draws in each, over the "
  f"{fam['pairs_rebuilt']} claims with marginal support in the claimed "
  "direction. Classifications are then read from the pooled interval under "
  "the primary rule and margins.", size=10, space=6)
fi = pd.read_parquet(f"{OUT}/family_interval.parquet")
moved = fi[fi["verdict_frozen"] != fi["class_pooled"]]
table(["Quantity", "Value"],
      [["Classification as deposited",
        ", ".join(f"{k} {v}" for k, v in
                  fam["classification_frozen"].items())],
       ["Classification under the pooled interval",
        ", ".join(f"{k} {v}" for k, v in
                  fam["classification_pooled"].items())],
       ["Median half width, deposited",
        f"{fam['median_half_width_frozen']:.4f}"],
       ["Median half width, pooled",
        f"{fam['median_half_width_pooled']:.4f}"],
       ["Median spread of the increment across fold assignments",
        f"{fam['median_spread_of_increment_across_assignments']:.4f}"],
       ["Largest spread of the increment across fold assignments",
        f"{fam['max_spread_of_increment_across_assignments']:.4f}"],
       ["Claims that change classification",
        str(fam["pairs_that_change_class"])]],
      [11.0, 5.5])
table(["Pair", "As deposited", "Increment, median across assignments",
       "Pooled interval", "Under the pooled interval"],
      [[f"{r.drug}, {r.target_gene}", r.verdict_frozen,
        f"{r.increment_median:.4f}",
        f"{r.pooled_ci_lo:.4f} to {r.pooled_ci_hi:.4f}", r.class_pooled]
       for r in moved.itertuples()],
      [3.6, 3.2, 3.4, 3.2, 2.8])

P("Supplementary Table S5. A finer lineage encoding", bold=True, size=11,
  space=4)
P(f"{fe['grouping']}, applied to all {fe['pairs']} pairs. The median number "
  f"of groups rises from {fe['median_groups_lineage']} to "
  f"{fe['median_groups_fine']}. On the pairs the scan classified as "
  f"surviving the increment falls by about half, median ratio "
  f"{fe['median_increment_ratio_on_frozen_survivors']:.2f}, and "
  f"{fe['frozen_survivors_still_surviving_fine']} of "
  f"{fe['frozen_survivors_rebuilt']} still survive.", size=10, space=6)
fdf = pd.read_parquet(f"{OUT}/posthoc_finer_encoding.parquet")
fs = fdf[fdf["verdict_frozen"] == "survives"].sort_values(
    "increment_lineage", ascending=False)
table(["Pair", "Models", "Groups, lineage", "Groups, finer",
       "Increment, lineage", "Lower bound", "Increment, finer",
       "Lower bound", "Classification, finer"],
      [[f"{r.drug}, {r.target_gene}", str(r.n_models),
        str(r.groups_lineage), str(r.groups_fine),
        f"{r.increment_lineage:.4f}", f"{r.ci_lo_lineage:.4f}",
        f"{r.increment_fine:.4f}", f"{r.ci_lo_fine:.4f}", r.class_fine]
       for r in fs.itertuples()],
      [3.4, 1.3, 1.9, 1.7, 2.1, 1.7, 1.9, 1.7, 2.3])

doc.add_picture(f"{OUT}/{STAMP}_figureS5.png", width=Cm(16.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
cr = cap.add_run(
    "Figure S5. The two pairs reported as masked in substance, post hoc. "
    "(A, B) Spearman correlation of target expression with the logarithm of "
    "the half-maximal inhibitory concentration within each lineage carrying "
    "at least 15 models, with the panel-wide correlation marked by the "
    "dashed line. Lineage sizes are given in parentheses. (C) "
    "Leave-one-lineage-out jackknife: the point marks the increment with "
    "that lineage removed and the line runs to the lower bound of its 95 "
    "percent interval. The dotted line marks the zero margin of 0.01.")
cr.font.size = Pt(9)
cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
cap.paragraph_format.space_after = Pt(14)


'''
s = s.replace(anchor, block + anchor, 1)
io.open(P, "w", encoding="utf-8").write(s)
print("supplement patched")
