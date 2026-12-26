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
SUPP = os.environ.get("FIGSTAMP", STAMP)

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
P("BCL2, ERBB2 and MDM2 expression predicts drug response beyond tissue "
  "lineage in cancer cell lines", size=11, space=4)
P("Abdelmuhsen M. Abusneina, PhD", size=10, space=14)
P("The supplementary notes, tables and figures are numbered in the order "
  "the manuscript first cites them. Supplementary Note 1, with "
  "Supplementary Tables S1 to S4 and Figure S1, reports the post hoc "
  "analyses of Section 3.3, which were run after the main scan was frozen "
  "and change no part of it. Supplementary Note 2, with Supplementary Table "
  "S5 and Figures S2 to S5, reports the robustness analyses summarized in "
  "Section 3.7, and Supplementary Note 3 reports the post hoc checks of "
  "Section 3.8. The underlying tables are in the deposited result set: "
  "hardening_A_cytotoxic_benchmark.parquet, hardening_B_pc_comparison.parquet, "
  "hardening_B2_planted_signal.parquet, hardening_results.json, "
  "posthoc_results.json and review_audit.json.", size=10, space=14)

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def shade(cell, hexcolor):
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), hexcolor)
    cell._tc.get_or_add_tcPr().append(el)


NICE = {"PF-00299804": "Dacomitinib"}


def one_name(d):
    """One name per compound, as the main text uses it."""
    return NICE.get(d, d)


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
    # The author's rule: a category label is never repeated down consecutive
    # rows; those cells are merged vertically.
    body = t.rows[1:]
    i = 0
    while i < len(body):
        j = i
        while (j + 1 < len(body)
               and body[j + 1].cells[0].text == body[i].cells[0].text
               and body[i].cells[0].text):
            j += 1
        if j > i:
            top = body[i].cells[0]
            top.merge(body[j].cells[0])
            for par in top.paragraphs[1:]:
                par._element.getparent().remove(par._element)
        i = j + 1
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(10)


# ---------------- Supplementary Note 1 ----------------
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

P("Supplementary Note 1. Post hoc analyses", bold=True, size=12, space=6)
P("The analyses in this note were added during revision, after the main "
  "scan was frozen and before submission. No preregistration covers them, "
  "and none of them changes the frozen scan, whose counts stand as "
  "deposited. They use the same five "
  "folds, the same ridge term, the same margins and the same paired "
  "percentile bootstrap as the primary analysis, under seed "
  f"{pos['seed']}, and they read the release files in place of the frozen "
  "tables. Section 3.3 of the manuscript reports them, and the result files "
  "posthoc_results.json, posthoc_reproduction.parquet, "
  "posthoc_finer_encoding.parquet, posthoc_per_lineage.parquet, "
  "family_interval.json and family_interval.parquet are in the deposit.",
  size=10, space=10)

P("Reproduction of the frozen scan", bold=True, size=11, space=4)
P("Every pair of the frozen scan was rebuilt from the release files. The "
  "fold assignment is drawn afresh, so the increment is expected to agree "
  "closely but not exactly, while the marginal correlation does not "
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

P("Supplementary Table S1. The two pairs meeting both the surviving and the masked condition",
  bold=True, size=11, space=4)
P("Both nulls permute the marker on the real response vector, freely and "
  "within lineage, 400 draws each. The combined interval pools 60 fold "
  "assignments with 500 bootstrap draws in each. The jackknife is a fresh "
  "run on new fold draws, so its count of drops with a lower bound above "
  "zero differs from the frozen run reported in Supplementary Note 2: 13 "
  "of 17 here against 11 of 17 there for dacomitinib.", size=10, space=6)
rows = []
for r, nm in ((cz, "Crizotinib, ALK"), (dc, "Dacomitinib, ERBB2")):
    ci = r["combined_interval"]
    rows.append([nm, str(r["n_models"]),
                 f"{r['increment']:.4f}",
                 f"{r['ci'][0]:.4f} to {r['ci'][1]:.4f}",
                 (f"{r['null_free_permutation']['masked_classifications']}"
                  f" and "
                  f"{r['null_within_lineage_permutation']['masked_classifications']}"
                  f" of 400"),
                 f"{r['null_within_lineage_permutation']['empirical_p']:.4f}",
                 f"{r['covariate_checks']['plus_growth_rate']:.4f}",
                 f"{r['covariate_checks']['plus_growth_and_other_targets']:.4f}",
                 f"{ci['median']:.4f} ({ci['ci'][0]:.4f} to {ci['ci'][1]:.4f})"])
table(["Pair", "Models", "Increment", "95 percent interval",
       "Masked under the two nulls", "Empirical p",
       "With growth rate", "With other targets",
       "Fold and sampling interval"],
      rows, [2.6, 1.0, 1.7, 2.0, 1.8, 1.4, 1.5, 1.5, 2.1])

P("Supplementary Table S2. Leave-one-lineage-out jackknife for the same two "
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

P("Supplementary Table S3. An interval combining fold assignment with "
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
      [[f"{one_name(r.drug)}, {r.target_gene}", pretty(r.verdict_frozen),
        f"{r.increment_median:.4f}",
        f"{r.pooled_ci_lo:.4f} to {r.pooled_ci_hi:.4f}", pretty(r.class_pooled)]
       for r in moved.itertuples()],
      [3.6, 3.2, 3.4, 3.2, 2.8])

P("Supplementary Table S4. A finer lineage encoding", bold=True, size=11,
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
      [[f"{one_name(r.drug)}, {r.target_gene}", str(r.n_models),
        str(r.groups_lineage), str(r.groups_fine),
        f"{r.increment_lineage:.4f}", f"{r.ci_lo_lineage:.4f}",
        f"{r.increment_fine:.4f}", f"{r.ci_lo_fine:.4f}", pretty(r.class_fine)]
       for r in fs.itertuples()],
      [3.4, 1.3, 1.9, 1.7, 2.1, 1.7, 1.9, 1.7, 2.3])

doc.add_picture(f"{OUT}/{STAMP}_figureS1.png", width=Cm(16.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
cr = cap.add_run(
    "Figure S1. The two pairs meeting both the surviving and the masked condition, post hoc. "
    "(A) Crizotinib against ALK expression and (B) dacomitinib against ERBB2 "
    "expression: Spearman correlation of target expression with the "
    "logarithm of the half-maximal inhibitory concentration within each "
    "lineage carrying at least 15 models, with the panel-wide correlation "
    "marked by the "
    "dashed line. Every such lineage is shown; those running in the claimed "
    "direction are colored and the rest are gray. Lineage sizes are given in "
    "parentheses. (C) Leave-one-lineage-out jackknife, the two compounds in "
    "separate blocks: the point marks the increment with that lineage "
    "removed and the line runs to the lower bound of its 95 percent "
    "interval. The dotted line marks the zero margin of 0.01.")
cr.font.size = Pt(9)
cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
cap.paragraph_format.space_after = Pt(14)


# ---------------- Supplementary Note 2 ----------------
doc.add_page_break()
P("Supplementary Note 2. Robustness of the procedure", bold=True, size=12,
  space=6)
for para in json.load(open(f"{OUT}/supp_note1.json")):
    P(para, size=10, space=8)

# ---------------- Supplementary Table S5 ----------------
aud = json.load(open(f"{OUT}/review_audit.json"))
P("Supplementary Table S5. Sensitivity of the classification to its "
  "thresholds", bold=True, size=12, space=6)
P("Upper block: classification counts among the 157 claims with marginal "
  "support, across a five-fold range of the two margins, with the "
  "equivalence margin held at twice the zero margin as in the primary "
  "analysis. Lower block: the claim family and its classifications under four "
  "marginal thresholds. The primary analysis is a zero margin of 0.010 with a "
  "marginal threshold of 0.01.", size=9.5, space=8)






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
    ("S2", "Figure S2. The test applied to five standard cytotoxics against "
           "the 1,000 most variable transcripts. (A) Pairs with a marginal "
           "association significant at 0.01 in the direction of sensitivity, "
           "with the number surviving adjustment for lineage marked on each "
           "bar and printed beside it. (B) Marginal correlation against the "
           "out-of-fold increment over lineage, for the marginal associations, "
           "with "
           "the zero margin of 0.01 marked by the dashed line. Survival requires the lower bound "
           "of the 95 percent interval to exceed that margin, not the point "
           "estimate, so most pairs plotted above the line do not survive; "
           "the two that do are marked and named."),
    ("S3", "Figure S3. Principal components in place of a lineage indicator. "
           "(A) Of the survivors in the panel scan, the number still "
           "surviving under each adjustment on a fresh fold assignment. (B) "
           "Increment under component adjustment as a fraction of the "
           "increment under lineage adjustment, across the survivors; the "
           "dashed line is no shrinkage. (C) A signal planted orthogonal to "
           "lineage, which no correct adjustment should shrink, and the "
           "increment each adjustment recovers from it."),
    ("S4", "Figure S4. Leave-one-lineage-out jackknife for the five "
           "candidates tested, four classified as masked by the scan and "
           "dacomitinib as surviving. Each point is the out-of-fold increment with one "
           "lineage removed, every lineage carrying at least 15 models taken "
           "in turn. The bar marks the estimate with all lineages present, "
           "and the filled point marks the lineage whose removal costs the "
           "most."),
    ("S5", "Figure S5. A finer split inside breast, using the receptor-status "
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



# ---------------- Supplementary Note 3 ----------------
P("Supplementary Note 3. Post hoc analyses reported in Section 3.8", bold=True,
  size=12, space=6)
P("Nine analyses were run after the registered scan, during revision. None "
  "changes a classification in Table 1. Two were specified in notes written "
  "before implementation, and the regularized encoding of item 6 was filed as "
  "an amendment to the registration (https://osf.io/yqv85) before it was run. "
  "The result tables named here are in the deposited result set.", space=8)
for n, t in [
    ("1. Target annotation.",
     "Of the 18 claim-bearing compound-target pairs, ChEMBL confirms 14, "
     "returns no mechanism record for three, and does not confirm ponatinib "
     "against PDGFRA, which rests on binding data. Venetoclax lists BCL2 as "
     "its only target, so the selectivity wording of Section 3.4 holds. Three "
     "pairs of release names are one compound each (AZD8931 and sapitinib, "
     "PFI-3 and PFI3, AZD6094 and savolitinib), so the 15 surviving pairs "
     "span 14 compounds. Of the 286 compounds in the scan, 233 carry an "
     "InChI key and 187 a usable ChEMBL identifier; BAY AKT1 against AKT3 "
     "carries neither and is also unmatched in the second panel, so neither "
     "check reaches it."),
    ("2. Encoding curve.",
     "Six encoding levels, from the registered lineage encoding to primary "
     "disease with no fold-back, give 12, 9, 11, 11, 7 and 7 pairs meeting "
     "the survival condition on a fresh fold draw (Figure 3 of the main "
     "text). Those counts include afatinib against ERBB2, which meets the "
     "condition at every level, and CP724714 against ERBB2 at the fold-30 "
     "level; the frozen scan classifies both as masked, so neither is among "
     "the 15 surviving pairs of Table 1 and neither is added to that count "
     "anywhere in the paper. The series is non-monotone, interval half "
     "widths narrow from 0.0089 to 0.0078, and the lineage-only R-squared "
     "stays between 0.138 and 0.143, so the finer fits are not noisier. Five "
     "of the 15 surviving pairs meet the condition at every level, over four "
     "distinct compounds. The fresh fold draw returns 12 at the registered "
     "encoding against the frozen 15, so differences of one or two levels "
     "sit inside that variation."),
    ("3. Power of the inconclusive class.",
     "Of the 60 inconclusive claims, 43 carry an increment above the zero "
     "margin with an interval too wide to exclude it and 17 have a point "
     "estimate at or below it. For the 43 the median model count at which the "
     "interval would exclude the margin is about 3,570 against a panel of "
     "975; four pairs would resolve at or below 1,000 models. Refitting 24 "
     "pairs on half their models widened the interval by a median factor of "
     "1.59 where exact inverse square root scaling predicts 1.41, so those "
     "counts are lower bounds (inconclusive_power.parquet)."),
    ("4. Nested interval.",
     "Redrawing the fold assignment inside each of 500 bootstrap draws, over "
     "all 482 pairs, widens the median half width from 0.0093 to 0.0110 and "
     "leaves 14 of the 15 surviving pairs above the margin; linsitinib "
     "against IGF1R falls. That is the pair the pooled interval of Table S3 "
     "also moves, while the two methods differ on rucaparib against PARP1, so "
     "both intervals are reported (nested_interval.parquet)."),
    ("5. Second panel and dependency readout.",
     "In the primary PRISM Repurposing screen, 292 of 482 pairs matched and "
     "cleared a floor of 100 shared models: two surviving pairs replicate "
     "(niraparib and talazoparib against PARP1), four fail, three are "
     "inconclusive and six are unmatched. A positive control establishes that "
     "the test detects increments in that panel: an internal scan of 48,267 "
     "fits in "
     "PRISM gives 1,009 increments above 0.02, and eight of the nine tested "
     "survivors exceed their own detection floor of about 0.022. However, lineage alone "
     "explains a median out-of-fold R-squared of 0.146 in this panel against "
     "-0.042 in PRISM, so in that panel lineage accounts for no measurable "
     "share of the variance in response, and there is correspondingly little "
     "for the adjustment to remove "
     "for; the probable reason, that it reports each line against its own "
     "pooled control, is an inference and not a measurement here. "
     "Replacing expression with the target's Chronos dependency score over "
     "1,292 shared models corroborates 8 of the 14 testable surviving pairs; "
     "crizotinib against ALK falls below the 300-model floor and is reported "
     "as not tested. All four PARP1 claims are flat, and PARP1 is the only "
     "claim-bearing target whose expression correlates positively with its "
     "own dependency score, at 0.11 against -0.07 to -0.44 for the others "
     "(prism_replication.parquet, prism_power.json, "
     "dependency_check.parquet, dependency_corr.parquet)."),
    ("6. Regularized lineage terms.",
     "Primary disease with no fold-back, an L2 penalty on the lineage block "
     "alone, and the strength chosen inside each training fold by an inner "
     "five-fold cross-validation over ten values from 1e-3 to 1e3, leaves 8 "
     "of 482 pairs and 6 of the 157 claims surviving. No pair selected the "
     "top of the grid and the median selected strength was 2.15, so the "
     "design did not collapse toward the coarse encoding. The median interval "
     "half width rose to 0.0125 against 0.0093 as registered and 0.0078 for "
     "the unpenalized finer encoding, while the median increment was "
     "unchanged, so the attrition under a finer encoding is not a "
     "degrees-of-freedom cost. Forty-eight pairs change class: seven leave "
     "the surviving class (the four PARP1 claims, linsitinib against IGF1R, "
     "cetuximab against EGFR and BAY AKT1 against AKT3), crizotinib against "
     "ALK becomes lineage masked with an increment of 0.114 and a lower bound "
     "of 0.004, and afatinib against ERBB2 enters it from the masked class "
     "(regularized_lineage.parquet)."),
    ("7. Copy number as a marker type.",
     "Gene-level relative copy number for the same targets, log transformed "
     "as log2 of the value plus one with no threshold, returns 6 surviving "
     "claims of 76 in its own family, which is 7.9 percent against 7.6 "
     "percent for expression. Four of the seven surviving pairs are also "
     "expression survivors; afatinib and CP724714 against ERBB2 are masked "
     "under expression, and gefitinib against EGFR has no marginal "
     "association. Copy number carries structure the lineage term does not "
     "reach, since a gene's value is shared along its chromosome arm and "
     "shifts with ploidy, and it drives expression, so agreement between the "
     "two marker types is expected and not confirmatory "
     "(cn_shape.parquet)."),
    ("8. Mutation as a marker type.",
     "The two sources are count matrices with no variant classification, so "
     "treating a non-zero count as mutated, and treating counts of one and "
     "two alike, are choices of this analysis; the damaging call is the "
     "release's own. On the damaging flag, 22 of 482 pairs clear a floor of "
     "15 mutant and 15 wild-type models and none falls in the claim family. "
     "Hotspot columns exist for only 34 of the 173 targets, which is a "
     "property of the release: ALK, BCL2, EGFR and ERBB2 have one, while "
     "PARP1, MDM2, IGF1R, AKT3 and PDGFRA do not. Within that subset three "
     "BRAF pairs survive, dabrafenib at 0.131, PLX-4720 at 0.074 and a RAF "
     "tool compound at 0.042, each of which the expression scan classified as "
     "no association or lineage explained (mutation_shape.parquet)."),
    ("9. Scoping search.",
     "Europe PMC was searched on 24 December 2026 with four recorded queries, "
     "returning 2,016 records screened by title to the 25 most cited, then 2, "
     "4 and 0 records. No record reports the proportion of marker-response "
     "claims that change class under lineage adjustment. The nearest "
     "precedent conditions a panel on each line's general level of drug "
     "sensitivity (Geeleher et al., 2016), and the landscape analysis of the "
     "panel fits cancer type as a covariate without reporting what it removes "
     "(Iorio et al., 2016). Two of the four queries returned fewer than five "
     "records, so the search establishes that the framing is uncommon rather "
     "than absent."),
]:
    par = doc.add_paragraph()
    r1 = par.add_run(n + " "); r1.bold = True; r1.font.size = Pt(10.5)
    r2 = par.add_run(t); r2.font.size = Pt(10.5)
    par.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    par.paragraph_format.space_after = Pt(6)
    par.paragraph_format.left_indent = Cm(0.5)

P("Deviation from the filed pre-analysis note", bold=True, size=11, space=4)
P("The note for item 6 required the registered scan's frozen fold "
  "assignment and named seed 20261224. Two deviations are recorded here. The "
  "fold assignment had not been stored with the scan output, so it was "
  "reconstructed by replaying the scan's random stream in the scan's own pair "
  "order; and the scan itself ran under seed 20261223, while 20261224 is the "
  "seed of the post hoc analyses. Twenty-seven pairs required matching by "
  "drug identifier and not by drug name, since those names have two "
  "identifiers each in the release. The reconstruction was verified against "
  "the stored scan output across all 482 pairs: the reproduced lineage-only "
  "R-squared matches the stored value exactly and the reproduced increment "
  "matches to within 6e-09. The verification script is deposited as "
  "52_verify_folds.py.", space=10)

# The old Figure S6 is now Figure 3 of the main text. The supplementary
# items are numbered by first citation in the manuscript.


out = f"{ROOT}/{STAMP}_Supplementary_data.docx"
import importlib.util as _iu
_sp = _iu.spec_from_file_location("final_text", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "59_final_text.py"))
_ft = _iu.module_from_spec(_sp)
_sp.loader.exec_module(_ft)
_ft.apply(doc, _ft.SUPP)
doc.save(out)
print("wrote", out)
