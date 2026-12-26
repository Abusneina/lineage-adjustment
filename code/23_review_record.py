"""Builds the point-by-point record of the 24 December 2026 reviews."""
import os

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_LINE_SPACING

ROOT = "/mnt/project-files/paperb/build"
STAMP = os.environ.get("STAMP", "2026-12-24_1500")

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.left_margin = sec.right_margin = Cm(2.0)
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)


def P(text="", size=11, bold=False, space=6):
    p = doc.add_paragraph()
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.font.size = Pt(size)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.space_after = Pt(space)
    return p


def table(rows, widths=(1.2, 6.6, 2.3, 6.9)):
    t = doc.add_table(rows=1, cols=4)
    t.style = "Table Grid"
    for i, h in enumerate(("No.", "The point as made", "Status",
                           "What was done, and where")):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            rr = cells[i].paragraphs[0].add_run(v)
            rr.font.size = Pt(9)
            cells[i].paragraphs[0].paragraph_format.line_spacing_rule = \
                WD_LINE_SPACING.SINGLE
            cells[i].paragraphs[0].paragraph_format.space_after = Pt(2)
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    return t


FIXED = "Fixed earlier today"
NOW = "Fixed now"
DECL = "Declined"
PART = "Partly adopted"

P("Record of the review points, lineage adjustment method paper", bold=True,
  size=14, space=4)
P("Three pasted critiques were checked against the submission package: a "
  "critical review of the 02:25 draft, a register and language audit of "
  "the same draft, and a four-phase revision plan. None of them is a "
  "journal review; nothing has been submitted. Each point below "
  "is marked fixed earlier today, fixed now, partly adopted or declined, with "
  "the reason and the place in the package where the change sits. The frozen "
  "scan of 482 pairs was not refitted at any stage; analyses added after the "
  "the scan was frozen are labeled post hoc in the manuscript.", size=10,
  space=12)

P("1. Internal contradictions and missing methods", bold=True, size=12)
table([
    ("1", "Section 3.1 lists crizotinib against ALK among the claims that "
          "survive adjustment while Table 2 classifies it as lineage masked. "
          "One statement must be corrected.",
     FIXED,
     "Both statements were correct and the cause was precedence, not error: "
     "the rule evaluates the surviving condition before the masked "
     "condition, so a masked pair whose lower bound clears the survival "
     "margin is labeled as surviving. Table 1 now states the order of "
     "evaluation, Section 3.1 names the two pairs this affects, and Section "
     "3.3 reports them as meeting both the surviving and the masked condition."),
    ("2", "Abstract and Section 3.1 give 12 survivors, Section 3.6 gives 15. "
          "Regenerate the table and reconcile every count.",
     FIXED,
     "Both counts were right against different denominators, which the draft "
     "did not state: 15 of the 482 pairs are classified as surviving, 12 of "
     "them inside the 157 claims with marginal support. Every mention now "
     "carries its denominator (Abstract, Sections 3.1, 3.3 and 3.7)."),
    ("3", "Section 3.2 reports 2,249 paralog hits and 4,741 genotype hits "
          "with no Methods: no model, threshold or source. A desk-rejection "
          "trigger.",
     FIXED,
     "New Section 2.4 gives both screens: the 1,206 models, the pair and "
     "group definitions, the ten-model floor on each side, the Welch test "
     "with Benjamini-Hochberg control at 10 percent within each screen, and "
     "the adjusted statistic as the same contrast on the residual of gene "
     "effect on lineage."),
    ("4", "The contribution must be framed as a prespecified audit "
          "instrument with released software, not as algorithmic novelty.",
     FIXED,
     "The abstract, the introduction's fourth paragraph and the cover letter "
     "all state that the components are elementary by design and that the "
     "contribution is the stated procedure, its calibration and its release."),
    ("5", "SLFN11 is cited in Section 3.1 as a surviving claim although the "
          "scan pairs each compound with its own annotated target.",
     FIXED,
     "SLFN11 is reported in its own paragraph in Section 3.1 with its "
     "increments for topotecan and SN-38, and the text states that neither "
     "pair enters the 482-pair denominator."),
    ("6", "Section 3.4 calls ABT-737, navitoclax and venetoclax selective "
          "BH3 mimetics.",
     FIXED,
     "Corrected in Section 3.4: the three bind BCL2 with high affinity, only "
     "venetoclax is BCL2-selective, and the class the test recovers is "
     "defined by high-affinity engagement rather than by selectivity."),
])

P("2. Analyses the reviews asked for", bold=True, size=12)
table([
    ("7", "Report Benjamini-Hochberg q values across the scan and state the "
          "false-discovery logic.",
     FIXED,
     "Section 3.1 reports that all 157 claims clear a 5 percent "
     "false-discovery rate computed across all 482 tests, the largest q "
     "value being 0.021, and Section 2.3 states that the scan is a "
     "diagnostic filter applied to existing claims rather than a discovery "
     "screen. The q values are in the deposited table."),
    ("8", "Justify the 0.01 and 0.02 margins and add a sensitivity table "
          "across 0.005 to 0.05.",
     FIXED,
     "Supplementary Table S1 reports classification counts across that "
     "five-fold range, the surviving count among the 157 claims moving from "
     "16 to 4 with the inconclusive class absorbing the difference. "
     "Sections 2.3 and 4.1 state that the margins are conventions and that "
     "the ordering by increment does not depend on them."),
    ("9", "Vary the marginal threshold.",
     FIXED,
     "Supplementary Table S1 also reports thresholds of 0.05, 0.01, 0.001 "
     "and 1e-4, with the classification rule reapplied at each, giving 12, "
     "12, 12 and 11 surviving claims."),
    ("10", "Permutation nulls for the pairs meeting both the surviving and the masked condition, "
           "which the frozen run covered only for the four pairs the scan "
           "classified as masked.",
     NOW,
     "Run post hoc for crizotinib against ALK and dacomitinib against ERBB2 "
     "at 400 draws each. The masked classification arose in none of the 400 "
     "draws under either null, and each observed increment exceeded every "
     "draw of the stricter null, an empirical p of 0.0025. Section 3.3, with "
     "Section 2.6 stating that these two were outside the frozen set."),
    ("11", "Covariate checks for the same two pairs.",
     NOW,
     "Growth rate moves the crizotinib increment from 0.1409 to 0.1407 and "
     "the dacomitinib increment from 0.0429 to 0.0427; adding the other "
     "annotated targets gives 0.1642 and 0.0414. Section 3.3."),
    ("12", "Leave-one-lineage-out jackknife for the same two pairs.",
     NOW,
     "Run post hoc and reported plainly, including where it weakens the "
     "claim: crizotinib has only five lineages with the fifteen models the "
     "jackknife needs, the increment stays positive in all five drops but "
     "its lower bound clears zero in only three, and dropping lymphoid lines "
     "takes the increment to 0.0117. Dacomitinib holds across seventeen "
     "lineages with the lower bound above zero in thirteen. Section 3.3."),
    ("13", "An interval that combines fold assignment with sampling "
           "variability, in place of a bootstrap at a fixed fold split.",
     NOW,
     "Run post hoc on the whole claim family: 15 fold assignments with 600 "
     "bootstrap draws in each, pooled. The median half width widens from "
     "0.0129 to 0.0139 and five of the 157 claims change class, two leaving "
     "the surviving set, so the family reads 10 surviving, 82 explained and "
     "65 inconclusive under the pooled interval. Section 3.3 and Section "
     "4.1."),
    ("14", "A finer lineage encoding, since a one-hot Oncotree lineage is "
           "coarse and a finer encoding would be expected to raise attrition.",
     NOW,
     "Run post hoc on all 482 pairs with Oncotree primary disease, any group "
     "below fifteen models folded back into its lineage, raising the median "
     "number of groups from 26 to 51. The increment on the surviving pairs "
     "roughly halves, six of the fifteen still survive, and crizotinib "
     "against ALK does not hold at that resolution, its increment falling "
     "from 0.1383 to 0.0099. Reported in Section 3.3 and carried into the "
     "limitations."),
    ("15", "Rerun the pipeline from the frozen configuration and export one "
           "canonical table that every section reads from.",
     NOW,
     "The frozen scan was rebuilt pair by pair from the release files as a "
     "reproduction check: all 482 pairs rebuild, the model counts are "
     "identical, the marginal correlations agree to the deposited value, and "
     "the increments agree to a median absolute difference of 0.0023. The "
     "manuscript already reads its counts from one deposited table."),
    ("16", "Raise the permutation budget to 1,000 per cell for the power "
           "grid and 2,000 draws for the masked-case nulls, and report the "
           "empirical p as a bounded value.",
     DECL,
     "The power grid is 300 permutations per cell over six group indicators "
     "and six planted effects, and the masked-case nulls are 400 draws. "
     "Both are reported as run, with the empirical p given as 0.0025, the "
     "floor at 400 draws. Raising the budget would change no conclusion, "
     "since the observed increments exceed every draw already, and the "
     "frozen run is what the deposit reproduces."),
    ("17", "Filter censored or extrapolated IC50 values and show the "
           "classifications are unchanged.",
     DECL,
     "The release's fitted dose response does not publish the per-curve "
     "maximum tested concentration alongside the fitted value in the file "
     "used here, so the filter cannot be applied from the deposited inputs. "
     "Stated as an input limitation rather than claimed as tested."),
    ("18", "Stratify by GDSC1 and GDSC2 and refit the consequential "
            "compounds.",
     PART,
     "Platform is reported for the surviving set, nine on GDSC2 and six on "
     "GDSC1, and GDSC2 is preferred wherever a compound appears on both "
     "(Section 2.1). A separate refit within each release was not run, "
     "because 482 pairs over two releases would change the frozen analysis "
     "set rather than test it."),
    ("19", "Report concordance between the rank-based first step and the "
           "model-based third step, for instance as a kappa.",
     DECL,
     "The two steps estimate different quantities by design, a marginal rank "
     "association and an incremental out-of-fold R-squared, and Section 2.2 "
     "now says so. A concordance statistic between them would invite the "
     "reading that one validates the other."),
    ("20", "Replicate the surviving claims in an independent pharmacogenomic "
           "panel.",
     DECL,
     "Not performed in this study. Section 4.1 states it as the natural next "
     "test, since the primary PRISM Repurposing screen covers many of these "
     "compounds, and states that the cell lines shared with that screen were "
     "not checked."),
])

P("3. Register, terminology and presentation", bold=True, size=12)
table([
    ("21", "Conversational and emotional register: headline number, we "
           "think, uncomfortable, the honest reading, put plainly, rule out, "
           "the cure is the standard one, textbook, clear the lineage bar, "
           "Everything here is association, report rather than suppress, and "
           "the first-person editorializing around them.",
     FIXED,
     "Every phrase listed was removed and the sentences rewritten. The "
     "discussion opens on the proportions themselves, the limitations open "
     "on the associational design, and the fold-assignment share is reported "
     "without defending the decision to report it."),
    ("22", "Replace the word verdict throughout.",
     FIXED,
     "The word is gone from the manuscript, the tables, the supplement and "
     "the figures' captions; the term used is classification."),
    ("23", "Rename the five classes: lineage-independent, "
           "lineage-attributed, lineage-masked, no detectable association, "
           "inconclusive.",
     DECL,
     "The class names in the text, the deposited tables and the figures "
     "are the same strings, and renaming them would break that chain for "
     "a gain in wording alone. The title now uses "
     "lineage-independent for the surviving class, and Table 1 defines each "
     "class in words."),
    ("24", "The Section 3.1 heading says most target-expression biomarkers "
           "do not survive adjustment, which overgeneralizes beyond the 157 "
           "claims.",
     FIXED,
     "The heading now reads that most claims with marginal support are "
     "explained by lineage, and the text states that the proportion "
     "describes this claim family at these margins."),
    ("25", "Mixed numerals, twelve against 12 and six percent against 6%.",
     FIXED,
     "Numerals are used for all counts and percentages are written out in "
     "words, consistently through the manuscript and the supplement."),
    ("26", "Figure 1A should annotate counts as percentages of 157; Figure "
           "1C should carry permutation confidence bands; Figure 2 should "
           "add the dacomitinib per-lineage panel; Table 2 should add the "
           "mean increment and the permutation p floor.",
     PART,
     "Figure 1A is annotated with the 157 claims it describes and its "
     "caption no longer uses the old term, although the bars carry counts "
     "and not percentages. The dacomitinib per-lineage detail was added as "
     "Figure S5, with crizotinib beside it and the jackknife of both pairs "
     "in its third panel, rather than as a fourth panel of Figure 2. "
     "Confidence bands on Figure 1C were not added, since the calibration "
     "is reported as run at 300 permutations per cell. Table 2 keeps the "
     "median increment, with the permutation results in the text of "
     "Section 3.3."),
    ("27", "Drafted replacement text for the abstract, introduction, "
           "results, discussion and cover letter.",
     PART,
     "The substance of each was adopted where it was correct: the estimand "
     "framing, the audit framing, the Simpson's paradox reading of the "
     "masked class and the four recommendations. Two of its figures do "
     "match the run and are used: effect shrinkage carries 103 to 109 "
     "percent of the drop in the test statistic, and lineage explains a "
     "median of 1.2 percent of the out-of-fold variance in the selective "
     "genes, 7.0 percent at the ninetieth percentile. The drafted wording "
     "itself was not pasted in, because other figures in it do not match: a "
     "45th percentile on a pathway-index distribution, which the run does "
     "not produce, and a within-lineage correlation for SLFN11 described as "
     "positive where the run gives negative. Every number in the package is "
     "read from the deposited tables."),
    ("28", "Results quoted in the critiques, among them 68 percent "
           "attrition on the cytotoxics and nine of twelve surviving claims "
           "lost under a principal-component adjustment.",
     DECL,
     "Those two figures do not match the run and were not used. The real "
     "values are in Supplementary Note 1: attrition of 99.6 percent on "
     "5,000 cytotoxic pairs, and principal components keeping 5 to 10 of "
     "the 15 surviving claims where lineage keeps 13. The jackknife the "
     "critiques describe as staying positive does stay positive in every "
     "drop, and the paper reports it drop by drop, including the drops "
     "where the lower bound crosses zero."),
    ("29", "The specificity analysis of the worked example is described as "
           "preregistered for this paper.",
     FIXED,
     "Section 3.6 attributes that test to the glutaminase registration and "
     "states that the method paper is exploratory throughout."),
])

P("4. Points raised that the package answers as it stands", bold=True,
  size=12)
table([
    ("30", "The positive-control benchmark of the worked example recovered "
           "only two of seven frozen pairs, which a reviewer will press on.",
     FIXED,
     "Section 3.6 names the benchmark and its result and states that no part "
     "of the argument rests on it, the evidence for detection being the 15 "
     "surviving pairs, the SLFN11 claims and the separation of the BCL-2 "
     "compounds."),
    ("31", "Attrition under adjustment mixes confounding with loss of power, "
           "and separating them needs a permutation null that has not been "
           "run.",
     FIXED,
     "It was run before the draft the reviews saw. Section 3.2 reports the "
     "decomposition and the calibration: effect shrinkage carries the drop, "
     "adjusted standard errors contract by about 3 percent, and power loss "
     "alone predicts 5 percent attrition against the 75 and 92 percent "
     "observed."),
    ("32", "Decide the target journal and lock the framing.",
     DECL,
     "The target is left at Bioinformatics, as instructed, and the choice "
     "between it and a journal without an author fee is the author's. The "
     "framing is locked either way."),
])

P("Post hoc analyses: what they are and what they are not", bold=True,
  size=12, space=4)
P("Points 10 to 15 were run after the review, on the release files, with the "
  "same folds, margins, ridge term and bootstrap as the frozen scan, under "
  "seed 20261224. No preregistration covers them. They do not change a single "
  "count in the frozen scan, which stands as deposited, and the manuscript "
  "labels them post hoc where it reports them. Two of them weaken the "
  "surviving set rather than support it, and both are reported in the text "
  "and carried into the limitations: the pooled interval moves two claims out "
  "of the surviving class, and the finer encoding keeps six of the fifteen "
  "surviving pairs and absorbs crizotinib against ALK altogether.",
  size=10, space=12)

P("Corrections made after the first revised package was checked", bold=True,
  size=12, space=4)
P("A check of the 14:59 package against the result files found four things to "
  "put right, and they are fixed here. The documents described the critiques "
  "as a review of a submitted draft; nothing has been submitted, and they now "
  "say that the post hoc analyses were added during revision, after the main "
  "scan was frozen. Section 3.3 explained the losses under the finer encoding "
  "as intervals widening; the intervals do not widen, the increments fall, "
  "and the text now says so. The six pairs that hold under that encoding and "
  "the nine that do not are named where the claim is made, in Sections 3.1, "
  "3.3 and 3.4 and in the abstract. Crizotinib against ALK is no longer "
  "called the clearest case: its estimate does not survive the finer "
  "grouping, no disease group inside the lymphoid lines carries it, and the "
  "two ERBB2 inhibitors lead instead.", size=10, space=12)

out = f"{ROOT}/{STAMP}_Record_of_review_points.docx"
doc.save(out)
print("wrote", out)
