#!/usr/bin/env python3
"""Step 19: the supplementary data file that goes with the manuscript."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_LINE_SPACING, WD_ALIGN_PARAGRAPH

import json
import os
ROOT = "/mnt/project-files/paperb/build"
OUT = f"{ROOT}/out"
STAMP = os.environ.get("STAMP", "2026-12-24_1415")
SUPP = "2026-12-24_1130"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.left_margin = sec.right_margin = Cm(2.0)
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)


def P(text="", bold=False, size=None, space=6):
    par = doc.add_paragraph()
    if text:
        r = par.add_run(text)
        r.bold = bold
        if size:
            r.font.size = Pt(size)
    par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    par.paragraph_format.space_after = Pt(space)
    return par


P("Supplementary data", bold=True, size=14, space=4)
P("Lineage adjustment separates confounded from lineage-independent transcript-level "
  "biomarker claims in cancer cell line panels", size=11, space=4)
P("Abdelmuhsen M. Abusneina", size=10, space=14)
P("Supplementary Note 1 and the four figures below report the robustness "
  "analyses summarized in Section 3.7 of the manuscript, and Supplementary "
  "Table S1 reports the sensitivity of the classification to its thresholds. "
  "The underlying tables are in the deposited result set: "
  "hardening_A_cytotoxic_benchmark.parquet, hardening_B_pc_comparison.parquet, "
  "hardening_B2_planted_signal.parquet, hardening_results.json and "
  "review_audit.json. Supplementary Note 2 and Figure S5 report the post "
  "hoc analyses of Section 3.3, which were run after an independent "
  "revision, after the main scan was frozen, and change no part of "
  "it.", size=10, space=14)

# ---------------- Supplementary Note 1 ----------------
P("Supplementary Note 1. Robustness of the procedure", bold=True, size=12,
  space=6)
for para in json.load(open(f"{OUT}/supp_note1.json")):
    P(para, size=10, space=8)

# ---------------- Supplementary Table S1 ----------------
aud = json.load(open(f"{OUT}/review_audit.json"))
P("Supplementary Table S1. Sensitivity of the classification to its "
  "thresholds", bold=True, size=12, space=6)
P("Upper block: classification counts among the 157 claims with marginal "
  "support, across a five-fold range of the two margins, with the "
  "equivalence margin held at twice the zero margin as in the primary "
  "analysis. Lower block: the claim family and its classifications under four "
  "marginal thresholds. The primary analysis is a zero margin of 0.010 with a "
  "marginal threshold of 0.01.", size=9.5, space=8)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def shade(cell, hexcolor):
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), hexcolor)
    cell._tc.get_or_add_tcPr().append(el)


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        c.paragraphs[0].paragraph_format.line_spacing_rule = \
            WD_LINE_SPACING.SINGLE
        shade(c, "EFEFF2")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            rr = cells[i].paragraphs[0].add_run(str(v))
            rr.font.size = Pt(9)
            cells[i].paragraphs[0].paragraph_format.line_spacing_rule = \
                WD_LINE_SPACING.SINGLE
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(10)


table(["Zero margin", "Equivalence margin", "Survives",
       "Lineage explained", "Inconclusive"],
      [[f"{r['zero_margin']:.3f}", f"{r['equivalence_margin']:.3f}",
        r["survives"], r["lineage_explained"], r["inconclusive"]]
       for r in aud["margin_sensitivity"]],
      [3.0, 3.8, 2.6, 3.4, 2.8])
table(["Marginal threshold", "Claims in the family", "Survives",
       "Lineage explained", "Inconclusive"],
      [[f"{r['threshold']:g}", r["claims"], r["survives"],
        r["lineage_explained"], r["inconclusive"]]
       for r in aud["marginal_threshold_sensitivity"]],
      [3.6, 3.6, 2.6, 3.0, 2.8])
P("Benjamini-Hochberg q values across all 482 marginal tests place every one "
  "of the 157 claims below a false discovery rate of 5 percent, the largest "
  f"being {aud['multiple_testing']['largest_q_in_claim_family']:.3f}. "
  "Requiring the whole interval to lie within plus or minus the equivalence "
  f"margin leaves {aud['two_sided_equivalence']['interval_inside_two_sided_margin']} "
  f"of the {aud['two_sided_equivalence']['lineage_explained']} "
  "lineage-explained claims in that class.", size=9.5, space=14)

for name, cap_text in [
    ("S1", "Figure S1. The test applied to five standard cytotoxics against "
           "the 1,000 most variable transcripts. (A) Pairs with a marginal "
           "association significant at 0.01 in the direction of sensitivity, "
           "and the number of those that survive adjustment for lineage. (B) "
           "Marginal correlation against the out-of-fold increment over "
           "lineage, for the marginal hits, with the survival threshold "
           "marked."),
    ("S2", "Figure S2. Principal components in place of a lineage indicator. "
           "(A) Of the survivors in the panel scan, the number still "
           "surviving under each adjustment on a fresh fold assignment. (B) "
           "Increment under component adjustment as a fraction of the "
           "increment under lineage adjustment, across the survivors; the "
           "dashed line is no shrinkage. (C) A signal planted orthogonal to "
           "lineage, which no correct adjustment should shrink, and the "
           "increment each adjustment recovers from it."),
    ("S3", "Figure S3. Leave-one-lineage-out jackknife for the five "
           "candidates tested, four classified as masked by the scan and "
           "dacomitinib as surviving. Each point is the out-of-fold increment with one "
           "lineage removed, every lineage carrying at least 15 models taken "
           "in turn. The bar marks the estimate with all lineages present, "
           "and the filled point marks the lineage whose removal costs the "
           "most."),
    ("S4", "Figure S4. A finer split inside breast, using the receptor-status "
           "annotation DepMap carries in Model.csv. This is receptor status, "
           "not a PAM50 call. (A) Spearman correlation of ERBB2 expression "
           "with the logarithm of the half-maximal inhibitory concentration "
           "within each receptor-status group of at least 10 models. (B) "
           "Increment of ERBB2 expression over receptor status alone, with "
           "95 percent bootstrap intervals, in the breast lines of each "
           "panel."),
]:
    doc.add_picture(f"{OUT}/{SUPP}_figure{name}.png", width=Cm(16.0))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph()
    cr = cap.add_run(cap_text)
    cr.font.size = Pt(9)
    cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    cap.paragraph_format.space_after = Pt(14)



# ---------------- Supplementary Note 2 ----------------
import pandas as pd

def pretty(name):
    return {"survives": "survives", "lineage_explained": "lineage explained",
            "lineage_masked": "lineage masked",
            "no_association": "no association",
            "inconclusive": "inconclusive"}.get(name, name)

pos = json.load(open(f"{OUT}/posthoc_results.json"))
fam = json.load(open(f"{OUT}/family_interval.json"))
rep = pos["reproduction"]
fe = pos["finer_encoding"]
cz = [f for f in pos["focus_pairs"] if f["drug"] == "Crizotinib"][0]
dc = [f for f in pos["focus_pairs"] if f["drug"] == "PF-00299804"][0]

doc.add_page_break()
P("Supplementary Note 2. Post hoc analyses", bold=True, size=12, space=6)
P("The analyses in this note were added during revision, after the main "
  "scan was frozen and before submission. No preregistration covers them, "
  "and none of them changes the frozen scan, whose counts stand as "
  "deposited. They use the same five "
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
  "depend on folds and should agree to rounding. The rebuilt fit "
  "reproduces the deposited classification for 467 of the 482 pairs and "
  "returns 14 survivors against 15; linsitinib against IGF1R, rucaparib "
  "against PARP1 and dacomitinib against ERBB2 are among the pairs that "
  "move, each of them close to a margin.", size=10, space=6)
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
  "assignments with 500 bootstrap draws in each. The jackknife is a fresh "
  "run on new fold draws, so its count of drops with a lower bound above "
  "zero differs from the frozen run reported in Supplementary Note 1: 13 "
  "of 17 here against 11 of 17 there for dacomitinib.", size=10, space=6)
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
        ", ".join(f"{pretty(k)} {v}" for k, v in
                  fam["classification_frozen"].items())],
       ["Classification under the pooled interval",
        ", ".join(f"{pretty(k)} {v}" for k, v in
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
      [[f"{r.drug}, {r.target_gene}", pretty(r.verdict_frozen),
        f"{r.increment_median:.4f}",
        f"{r.pooled_ci_lo:.4f} to {r.pooled_ci_hi:.4f}", pretty(r.class_pooled)]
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
        f"{r.increment_fine:.4f}", f"{r.ci_lo_fine:.4f}", pretty(r.class_fine)]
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


out = f"{ROOT}/{STAMP}_Supplementary_data.docx"
doc.save(out)
print("wrote", out)
