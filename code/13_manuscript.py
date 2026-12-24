#!/usr/bin/env python3
"""Build the lineage-adjustment method manuscript (A4, American English)."""
import json
import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = "/mnt/project-files/paperb/build"
OUT = f"{ROOT}/out"
STAMP = os.environ.get("STAMP", "2026-12-24_1415")
SUPP = "2026-12-24_1130"
FIG = "2026-12-23_2130"
CHARCOAL = RGBColor(0x2E, 0x2E, 0x34)

scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
att = json.load(open(f"{OUT}/attrition_decomposition.json"))
hard = json.load(open(f"{OUT}/masked_class_hardening.json"))
hd = json.load(open(f"{OUT}/hardening_results.json"))
pos = json.load(open(f"{OUT}/posthoc_results.json"))
fam = json.load(open(f"{OUT}/family_interval.json"))
stab = json.load(open(f"{OUT}/verdict_seed_stability.json"))
aud = json.load(open(f"{OUT}/review_audit.json"))
var = json.load(open(f"{OUT}/variance_decomposition_summary.json"))

doc = Document()
for s in doc.sections:
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.5)
    s.top_margin = s.bottom_margin = Cm(2.5)

st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE

for level, size in [("Heading 1", 12), ("Heading 2", 11)]:
    h = doc.styles[level]
    h.font.name = "Times New Roman"
    h.font.size = Pt(size)
    h.font.color.rgb = CHARCOAL
    h.font.bold = True
    h.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE


def shade(cell, hexcolor):
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), hexcolor)
    cell._tc.get_or_add_tcPr().append(el)


def P(text, bold=False, italic=False, size=None, space=6, single=False,
      align=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space)
    if single:
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if align:
        p.alignment = align
    return p


def lead(label, text, space=6):
    p = doc.add_paragraph()
    r = p.add_run(label)
    r.bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(space)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    return p


def table(headers, rows, widths, merge_runs=None, caption=None, note=None):
    if caption:
        c = doc.add_paragraph()
        cr = c.add_run(caption)
        cr.font.size = Pt(9.5)
        c.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        c.paragraph_format.space_after = Pt(4)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        cell.paragraphs[0].paragraph_format.line_spacing_rule = \
            WD_LINE_SPACING.SINGLE
        shade(cell, "EFEFF2")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(9)
            cells[i].paragraphs[0].paragraph_format.line_spacing_rule = \
                WD_LINE_SPACING.SINGLE
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    # vertically merge a category label repeated down consecutive rows
    for col, start, end in (merge_runs or []):
        a = t.cell(start, col)
        for rr in range(start + 1, end + 1):
            a = a.merge(t.cell(rr, col))
    if note:
        n = doc.add_paragraph()
        nr = n.add_run(note)
        nr.font.size = Pt(8.5)
        nr.italic = True
        n.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        n.paragraph_format.space_after = Pt(10)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(8)
    return t


# ======================= title block =======================
P("Lineage adjustment separates confounded from lineage-independent transcript-level "
  "biomarker claims in cancer cell line panels", bold=True, size=14, space=8,
  single=True)
P("Abdelmuhsen M. Abusneina", size=11, space=2, single=True)
P("Department of Molecular Diagnostics, Faculty of Biomedical Sciences, "
  "University of Benghazi, Fourth Ring Road, Benghazi, Libya", size=9.5,
  space=2, single=True, italic=True)
P("ORCID 0000-0001-9909-5588. Correspondence: "
  "abdelmuhsen.abusneina@uob.edu.ly", size=9.5, space=14, single=True)

# ======================= abstract =======================
doc.add_heading("Abstract", level=1)
lead("Motivation. ",
     "Tissue lineage predicts both which genes a cancer cell line expresses "
     "and how it responds to a drug, so a claim that expression of gene G "
     "predicts response to drug D can be carried by lineage alone. No "
     "standing procedure asks whether such a claim survives adjustment.",
     space=4)
lead("Results. ",
     "We define a five-step test of a marker's incremental out-of-fold "
     "predictive value over a one-hot lineage encoding, returning one of five "
     "classifications, and apply it to 482 drug and target-gene pairs in the "
     "Genomics of Drug Sensitivity in Cancer panel. Of the 157 claims with "
     "marginal support in the claimed direction, 85 are explained by lineage, "
     "12 retain predictive value beyond it, and 60 are inconclusive. Effect "
     "shrinkage, not lost power, accounts for that attrition. Under a finer "
     "grouping by disease, 5 of the 12 hold. The test also recovers claims "
     "that lineage conceals.", space=4)
lead("Availability and implementation. ",
     "https://github.com/Abusneina/lineage-adjustment (MIT license), archived "
     "at Zenodo, DOI [to be inserted on deposit]. Worked example "
     "preregistered at https://osf.io/yqv85.", space=4)
lead("Contact. ", "abdelmuhsen.abusneina@uob.edu.ly")
lead("Supplementary information. ",
     "Supplementary data are available at Bioinformatics online.", space=14)

# ======================= introduction =======================
doc.add_heading("1 Introduction", level=1)
P("The large cancer cell line panels have become the default proving "
  "ground for molecular biomarkers. A gene's expression is correlated "
  "against a drug's half-maximal inhibitory concentration across several "
  "hundred lines, and the pairing enters the literature as a candidate "
  "predictor of response.")
P("It also has a structural weakness that is easy to state and easy to "
  "overlook. Tissue lineage is itself a powerful predictor of drug "
  "response, as the pharmacogenomic landscape of the Genomics of Drug "
  "Sensitivity in Cancer panel showed directly (Iorio et al., 2016), and "
  "it is the strongest determinant of which genes a cell expresses. Any "
  "marker whose expression tracks lineage will therefore correlate with "
  "the response to any drug whose activity tracks lineage, with no causal "
  "relation between the two. The correlation and its p value are computed "
  "correctly; the claim built on them may still be empty.")
P("The problem is known in outline. Studies that model drug response or "
  "gene dependency routinely include lineage among their covariates, and "
  "work on metabolic gene essentiality has reported that expression of a "
  "metabolic gene is a poor guide to whether a cell depends on it "
  "(Lagziel et al., 2019). What is missing is the inverse operation: a "
  "stated procedure that takes a claim already in the literature and "
  "returns a categorical assessment of whether it persists after "
  "adjustment.")
P("We set out such a test and apply it at panel scale. It is deliberately "
  "simple, because a procedure meant to be reused has to be auditable: "
  "out-of-fold cross-validation, a one-hot lineage design, a paired "
  "bootstrap, and a stated margin. Its output is a classification rather than "
  "a p value, because the question a reader of a biomarker claim wants "
  "answered is categorical.")
P("Running the test across an entire panel returned a class of result the "
  "design did not anticipate. Lineage does not only manufacture "
  "associations. In a small and pharmacologically coherent group of cases "
  "it conceals them, so that a marker with no marginal association adds "
  "substantial predictive value once lineage is in the model.")

# ======================= methods =======================
doc.add_heading("2 Methods", level=1)

doc.add_heading("2.1 Data", level=2)
P("Expression, copy number, somatic mutation calls, cell line annotation "
  "and CRISPR gene effect come from DepMap Public 26Q3. Gene effect is "
  "the Chronos score, whose bias behavior has been benchmarked against "
  "alternatives (Vinceti et al., 2024). Drug response is the natural "
  "logarithm of the half-maximal inhibitory concentration from the "
  "Genomics of Drug Sensitivity in Cancer release 8.5 fitted dose "
  "response, with GDSC2 preferred and GDSC1 used where a compound appears "
  "only there. Sanger identifiers are mapped to DepMap models through the "
  "model annotation file, and fibroblast and engineered lines are "
  "excluded. The dependency analyses use the 1,206 models carrying "
  "expression, copy number, mutation calls and gene effect together; the "
  "drug analyses use every model with the compound and the marker, "
  "between 248 and 719 lines per compound.")
P("Compound targets come from the release's own screened-compound "
  "annotation. Each named target gene present in the expression matrix "
  "generates one pair, yielding 482 pairs over 286 compounds and 172 target "
  "genes, with a median of 674 cell lines per pair.")

doc.add_heading("2.2 The test", level=2)
P("Let y be the response, standardized within drug, x the claimed marker, and "
  "L a one-hot encoding of lineage. All model fitting is five-fold "
  "cross-validated, and every R-squared is computed from pooled out-of-fold "
  "predictions, so a predictor that adds nothing scores at or below "
  "zero.")
P("Every model is an ordinary least squares fit with a ridge term of 1e-6 "
  "for numerical stability, on an intercept, the lineage indicators and, "
  "where present, the standardized marker. Lineage is entered as a full "
  "set of indicator columns beside the intercept rather than with a "
  "reference level, which the ridge term makes identifiable and which "
  "leaves the out-of-fold prediction unchanged. A lineage present only in "
  "a held-out fold takes the coefficient zero and is predicted at the "
  "intercept. No variable selection or tuning is performed. The quantity "
  "estimated is the marker's incremental out-of-fold predictive value "
  "over this encoding, and nothing in the procedure licenses a causal or "
  "clinical reading of it.")

P("Step 1 reports the marginal association, the Spearman correlation of x "
  "with y and the out-of-fold R-squared of a marker-only model, the "
  "quantity on which the original claim rests. Step 2 fits lineage alone on "
  "the same models and the same folds. Step 3 adds the marker to lineage and "
  "reports the increment in out-of-fold R-squared, with a percentile interval "
  "from 10,000 paired bootstrap resamples of the analysis set. Step 4 "
  "estimates the association inside each lineage with at least 15 models and "
  "takes the sample-size weighted mean of those correlations. Step 5 reads "
  "off the classification.")

doc.add_heading("2.3 Classifications and margins", level=2)
P("Two margins are fixed in advance. A lower bound above 0.01 counts as a "
  "positive increment; an upper bound below 0.02 counts as equivalence to "
  "none. The five classifications follow, and the conditions are evaluated in "
  "the order given, so the first condition a pair meets is the one that "
  "applies. The order matters for one pair of conditions. A claim with no "
  "marginal support in the claimed direction can both meet the masked "
  "condition and carry a lower bound above 0.01, and it is then classified as "
  "surviving; Section 3.3 reports those pairs as masked in substance.")
table(["Classification", "Condition", "Reading"],
      [["Survives",
        "First condition: lower bound of the increment above 0.01",
        "The marker adds predictive value that lineage does not supply"],
       ["Lineage explained",
        "Marginal association significant at 0.01 in the claimed direction, "
        "upper bound of the increment below 0.02",
        "The marginal association is carried by lineage"],
       ["Lineage masked",
        "No marginal association in the claimed direction, increment "
        "positive, within-lineage estimate in the claimed direction",
        "Lineage conceals an association that holds inside lineages"],
       ["No association",
        "No marginal association in the claimed direction and the increment "
        "does not exclude zero",
        "Nothing to explain"],
       ["Inconclusive",
        "The interval spans the margin",
        "The data cannot separate a real increment from none"]],
      widths=[3.0, 6.3, 6.7],
      caption="Table 1. The five classifications and the conditions that "
              "produce them, in the order the conditions are evaluated.",
      note="The claimed direction for a drug and its own target is that higher "
           "target expression predicts sensitivity. The equivalence condition "
           "is one-sided as stated. Applying the two-sided form instead, which "
           "requires the whole interval to lie within plus or minus the "
           "equivalence margin, moves 2 of the 85 lineage-explained claims to "
           "inconclusive.")

doc.add_heading("2.4 The two dependency screens", level=2)
P("Section 3.2 applies the same adjustment to two classes of dependency "
  "association, reanalyzed on the 1,206 models carrying expression, copy "
  "number, mutation calls and gene effect together. Paralog-buffering "
  "contrasts follow De Kegel and Ryan (2019, 2021) in form: HGNC gene "
  "groups of 2 to 8 members supply the pairs, a model joins the low-"
  "partner group when the partner's expression falls in the bottom third "
  "of the panel, and the contrast is the difference in Chronos gene "
  "effect on the other family member. Genotype contrasts compare models "
  "carrying a hotspot mutation in one of 14 oncogenes, or a damaging "
  "mutation in one of 16 tumor suppressors, against the remainder. Both "
  "screens require at least 10 models on each side, and significance is a "
  "Welch t test with Benjamini-Hochberg control at 10 percent within each "
  "screen. The adjusted statistic is the same contrast computed on the "
  "residual of gene effect on the lineage indicators. These are "
  "reanalyses used to test the adjustment, not new dependency claims.")

doc.add_heading("2.5 Separating confounding from loss of power", level=2)
P("Adjustment removes variance, so a hit can be lost because its effect "
  "was confounded or because the adjusted test had less power to detect "
  "it. These mean opposite things and must be separated before any "
  "attrition figure is reported. The drop in the test statistic "
  "factorizes exactly: the logarithm of the ratio of adjusted to "
  "unadjusted absolute t equals the logarithm of the effect ratio plus "
  "the logarithm of the inverse standard error ratio, the first term "
  "effect shrinkage and the second standard-error inflation.")
P("Alongside this we built a null in which confounding is absent by "
  "construction. Dependency values are permuted within lineage strata, "
  "which destroys any gene-level signal while preserving the lineage "
  "structure of the data exactly, and a known effect is then planted on "
  "the real group indicator. Comparing the power of the two tests over a "
  "grid of planted effects gives the attrition that pure power loss "
  "predicts; attrition above that level is confounding. The calibration "
  "ran over six real group indicators, six planted effects and 300 "
  "permutations per cell.")

doc.add_heading("2.6 Stability and null calibration of the classification",
                level=2)
P("Fold assignment moves the estimate, and a method paper has to say by "
  "how much. Each reported pair was retested under 60 independent fold "
  "assignments, and we report the share of runs giving each "
  "classification. For the masked cases we added two further nulls built "
  "on the real marker and response vectors: the marker permuted freely, "
  "and the marker permuted within lineage, which keeps its "
  "between-lineage structure exactly and removes any within-lineage "
  "association. The second is the stricter test, because it asks whether "
  "lineage structure alone can fake the classification. Each ran 400 "
  "times per case, on the four pairs the scan classified as masked. The "
  "two pairs that meet the masked condition but clear the survival margin "
  "were outside that frozen set; Section 3.3 reports the same two nulls "
  "for them, run after the scan was frozen.")

doc.add_heading("2.7 The preregistered worked example", level=2)
P("A preregistered study of glutaminase dependence provides the worked "
  "example (OSF registration yqv85, DOI 10.17605/OSF.IO/YQV85). It asked "
  "whether a transcript-level readout of the glutamine pathway predicts "
  "glutaminase dependence or glutaminase-inhibitor response, with "
  "hypotheses, outcomes, covariates, equivalence margins and the analysis "
  "set fixed in advance, and every design change entered as a dated "
  "amendment before any score was read. The premise under test, that the "
  "balance of glutaminase to glutamine synthetase sets sensitivity, rests "
  "on single-cell-line work (Park et al., 2022; Tambay et al., 2025). Its "
  "results are reported as registered.")

doc.add_heading("2.8 Robustness analyses", level=2)
P("Four further analyses test the procedure rather than apply it, and all "
  "are exploratory. The test was run on five standard cytotoxics against "
  "the 1,000 most variable transcripts, 5,000 pairs in all, with "
  "vinorelbine in place of vincristine, which release 8.5 does not carry. "
  "The lineage indicator was replaced by the leading principal components "
  "of the expression matrix, taken 5, 10 and 20 at a time, on all 482 "
  "pairs; because a claim that ought to fall shrinks under any adjustment "
  "that works, we added a null with a known answer, planting a signal "
  "built from the part of the marker orthogonal to lineage. The "
  "masked-class test was repeated dropping one lineage at a time, and the "
  "breast lines were split by receptor status as annotated in Model.csv, "
  "which is receptor status and not a PAM50 call.")

# ======================= results =======================
doc.add_heading("3 Results", level=1)

doc.add_heading("3.1 Most claims with marginal support are explained by "
                "lineage", level=2)
claimed = (scan["p_raw"] < 0.01) & (scan["spearman_raw"] < 0)
vc = scan[claimed]["verdict"].value_counts()
acc = aud["survivor_accounting"]
mt = aud["multiple_testing"]
P(f"Across the 482 drug and target-gene pairs, 157 showed a marginal "
  f"association significant at 0.01 in the claimed direction. Every one of "
  f"those 157 also clears a Benjamini-Hochberg false-discovery rate of 5 "
  f"percent computed across all 482 tests, the largest q value among them "
  f"being {mt['largest_q_in_claim_family']:.3f}. Of the 157, "
  f"{int(vc.get('lineage_explained', 0))} (54 percent) are explained by "
  f"lineage, {int(vc.get('survives', 0))} (8 percent) survive, and "
  f"{int(vc.get('inconclusive', 0))} (38 percent) are inconclusive at the "
  f"stated margins (Figure 1A). Among the 97 claims the margins resolve, "
  f"those carried by lineage outnumber those that add predictive value by "
  f"about seven to one, a ratio specific to this claim family at these "
  f"margins; the 60 inconclusive claims are unresolved rather than "
  f"refuted.")
P("Fifteen of the 482 pairs are classified as surviving in all, the three "
  "outside the 157 having no marginal support in the claimed direction. "
  "Two of them, crizotinib against ALK and dacomitinib against ERBB2, "
  "also meet the masked condition and are classified as surviving only "
  "because Table 1 evaluates that condition first; both are reported with "
  "the masked cases in Section 3.3. The third, BAY AKT1 against AKT3, "
  "runs opposite to the claim and is reported with the reversed pairs "
  "there.")
P("The claims that survive correspond to established pharmacology. The "
  "largest increments belong to nutlin-3a against MDM2 expression "
  "(0.144), the BH3 mimetics against BCL2 (0.103 to 0.140), and the "
  "poly(ADP-ribose) polymerase inhibitors against PARP1 (0.045 to 0.055), "
  "with sapitinib and AZD8931 against ERBB2 and cetuximab against EGFR "
  "between them. The four PARP1 claims and cetuximab do not hold under "
  "the finer encoding of Section 3.3.")
P("One claim with strong independent experimental support falls outside the "
  "scan and was tested separately, because the scan pairs each compound with "
  "its own annotated target and SLFN11 is not the target of a topoisomerase I "
  "inhibitor. Applied to SLFN11 expression against topotecan response in 554 "
  "models, the test returns an increment of 0.213 (0.152 to 0.271), and the "
  "within-lineage correlation is negative and significant at 0.05 in 11 of "
  "the 13 lineages carrying at least 15 models. The same claim against SN-38 "
  "in 710 models returns 0.131 (0.087 to 0.172). Neither pair enters the "
  "482-pair denominator.")
P("The claims explained by lineage are concentrated among tool compounds "
  "against chromatin targets. BRD4 against bromosporine, SMARCA2 and "
  "SMARCA4 against PFI3, EZH2 against GSK343 and DOT1L against SGC0946 "
  "each show marginal correlations between -0.22 and -0.25 at p below "
  "1e-8, and each adds less than 0.006 to out-of-fold R-squared once "
  "lineage is present.")

doc.add_heading("3.2 The attrition reflects confounding rather than lost "
                "precision", level=2)
a, c = att["A_paralog"], att["C_genotype"]
P(f"Applied to two dependency screens on the same 1,206 models, lineage "
  f"adjustment removed {a['attrition'] * 100:.0f} percent of "
  f"{a['raw_hits']:,} paralog-buffering hits and "
  f"{c['attrition'] * 100:.0f} percent of {c['raw_hits']:,} "
  f"genotype-dependency hits. The decomposition locates that loss "
  f"(Figure 1B). For the paralog screen the median drop in log absolute t is "
  f"{a['median_log_t_ratio']:.3f}, of which effect shrinkage contributes "
  f"{a['median_log_effect_ratio']:.3f} and the standard-error term "
  f"{a['median_log_se_ratio']:+.3f}. For the genotype screen the figures are "
  f"{c['median_log_t_ratio']:.3f}, {c['median_log_effect_ratio']:.3f} and "
  f"{c['median_log_se_ratio']:+.3f}. In both screens the standard-error term "
  f"has the wrong sign for a power explanation: adjusted standard errors are "
  f"about 3 percent smaller, because lineage absorbs residual variance. The "
  f"median hit retains "
  f"{a['median_effect_retained_all_raw_hits']:.2f} of its effect in the "
  f"paralog screen and {c['median_effect_retained_all_raw_hits']:.2f} in the "
  f"genotype screen.")
P("The permutation calibration agrees (Figure 1C). At a planted effect that "
  "is unconfounded by construction, the unadjusted and adjusted tests have "
  "almost identical power: 0.609 against 0.574 at the smallest effect tested, "
  "and indistinguishable from a planted effect of 0.10 upward. Predicted "
  "attrition from power alone is 5 percent at the smallest effect and "
  "essentially zero above it, against the 75 and 92 percent observed.")
P("A minority of eliminated hits behaves differently. In the paralog "
  "screen 329 lost hits retained at least 80 percent of their effect, and "
  "in the genotype screen 840, where adjustment cost significance without "
  "materially changing the estimate.")

doc.add_heading("3.3 Lineage can conceal an association as well as create one",
                level=2)
P("Four pairs in the scan met the masked condition outright, and widening "
  "the criterion to any pair with no marginal support in the claimed "
  "direction yet a positive lower bound returned 10, six of them with a "
  "within-lineage estimate in the claimed direction. Retesting under 60 fold "
  "assignments separates them (Table 2).")
rows = []
for c0 in sorted(stab["cases"], key=lambda z: -z["runs_with_ci_lo_above_zero"]):
    if c0["direction"] != "as claimed":
        continue
    if c0["raw_p"] < 0.01 and c0["raw_spearman"] < 0:
        continue
    rows.append([c0["drug"], c0["target_gene"], c0["n_models"],
                 f"{c0['raw_spearman']:+.3f}", f"{c0['raw_p']:.2g}",
                 f"{c0['within_lineage_spearman']:+.3f}",
                 f"{c0['increment_median']:+.3f}",
                 f"{c0['runs_with_ci_lo_above_zero']:.2f}"])
table(["Compound", "Target", "n", "Marginal rho", "p", "Within lineage",
       "Increment", "Share of runs"],
      rows, widths=[3.0, 2.0, 1.3, 2.2, 1.6, 2.4, 2.0, 1.8],
      caption="Table 2. Candidate masked claims, ordered by the share of 60 "
              "fold assignments in which the increment's lower bound stayed "
              "above zero.",
      note="Increment is the median across runs. A share at or above 0.80 is "
           "treated as holding. Two of these pairs also clear the survival "
           "margin and are classified as surviving in Table 1.")
P("Three hold at a share of 0.80 or above: afatinib and dacomitinib "
  "against ERBB2 expression, and crizotinib against ALK. The latter two "
  "also carry a lower bound above the survival margin, so Table 1 "
  "classifies them as surviving, but the substance of both is a masked "
  "claim, since neither has marginal support in the claimed direction and "
  "both run in that direction within lineages. CP724714 against ERBB2 "
  "falls just short at 0.72; ponatinib "
  "against PDGFRA and AZD3759 against EGFR do not hold.")
cz = [f for f in pos["focus_pairs"] if f["drug"] == "Crizotinib"][0]
dc = [f for f in pos["focus_pairs"] if f["drug"] == "PF-00299804"][0]
fe = pos["finer_encoding"]
_fe = pd.read_parquet(f"{OUT}/posthoc_finer_encoding.parquet")
CZ_FINE = _fe[(_fe["drug"] == "Crizotinib") & (_fe["target_gene"] == "ALK")].iloc[0]
P("Crizotinib and ALK is the largest of these estimates. ALK expression "
  "and rearrangement are established biomarkers of crizotinib response, "
  "yet across the panel the marginal correlation with the logarithm of "
  "the half-maximal inhibitory concentration is +0.122 at p of 0.047, "
  "opposite to the claim. Within lineages the correlation is -0.160, and "
  "adding ALK expression to lineage raises out-of-fold R-squared by "
  "0.135. A marginal analysis would have rejected the claim, but the "
  "estimate does not survive a finer grouping, and the two ERBB2 cases "
  "are the steadier examples.")
P("The checks hold where they were run. Adding growth rate leaves the "
  "increments unchanged, and adding the expression of the compound's "
  "other named targets changes afatinib's from 0.056 to 0.052. The two "
  "permutation nulls were run on the four pairs the scan classified as "
  "masked: afatinib and CP724714 against ERBB2, ponatinib against PDGFRA "
  "and AZD3759 against EGFR. For each, the masked classification arose in "
  "none of 400 draws under either null, and the observed increment "
  "exceeded all 400 draws of the stricter one, an empirical p of 0.0025. "
  "The per-lineage detail follows the pharmacology: the ERBB2 cases are "
  "carried by breast and, for CP724714, by liver and esophagogastric "
  "lines (Figure 2A, 2B).")
P("The two pairs reported as masked in substance carried none of the "
  "three checks in the frozen analysis, so we ran them afterwards. This "
  "paragraph and the next are post hoc: they were added during revision, "
  "after the scan was frozen, and they change none of its counts. For "
  "crizotinib against ALK the masked classification arose in {cz_free} of "
  "{nd} draws under free permutation of the marker and {cz_win} of {nd} "
  "within lineage, with the increment above every draw of the stricter "
  "null, an empirical p of {cz_p:.4f}. Adding growth rate moves the "
  "increment from {cz_inc:.4f} to {cz_gr:.4f}, and adding MET and ROS1 "
  "expression raises it to {cz_tg:.4f}. Dacomitinib against ERBB2 behaves "
  "the same way, {dc_free} and {dc_win} of {nd} draws and an empirical p "
  "of {dc_p:.4f}, with the increment moving from {dc_inc:.4f} to "
  "{dc_gr:.4f} and then {dc_tg:.4f}. The jackknife is weaker for "
  "crizotinib. Only {cz_nlin} lineages carry the 15 models it requires; "
  "the increment stays positive in all {cz_nlin} drops, between "
  "{cz_lo:.4f} and {cz_hi:.4f}, but its lower bound clears zero in only "
  "{cz_ok}, and dropping lymphoid lines alone takes it to {cz_min:.4f}. "
  "Dacomitinib holds more widely: {dc_nlin} lineages, the increment "
  "between {dc_lo:.4f} and {dc_hi:.4f} and the lower bound above zero in "
  "{dc_ok} of them on these fold draws and 11 of {dc_nlin} on those of "
  "Supplementary Note 1, weakest when breast lines are dropped (Figure "
  "S5).".format(
      nd=pos["null_draws"],
      cz_free=cz["null_free_permutation"]["masked_classifications"],
      cz_win=cz["null_within_lineage_permutation"]["masked_classifications"],
      cz_p=cz["null_within_lineage_permutation"]["empirical_p"],
      cz_inc=cz["increment"],
      cz_gr=cz["covariate_checks"]["plus_growth_rate"],
      cz_tg=cz["covariate_checks"]["plus_growth_and_other_targets"],
      dc_free=dc["null_free_permutation"]["masked_classifications"],
      dc_win=dc["null_within_lineage_permutation"]["masked_classifications"],
      dc_p=dc["null_within_lineage_permutation"]["empirical_p"],
      dc_inc=dc["increment"],
      dc_gr=dc["covariate_checks"]["plus_growth_rate"],
      dc_tg=dc["covariate_checks"]["plus_growth_and_other_targets"],
      cz_nlin=cz["jackknife"]["lineages_dropped"],
      cz_lo=cz["jackknife"]["increment_min"],
      cz_hi=cz["jackknife"]["increment_max"],
      cz_ok=cz["jackknife"]["n_ci_lo_positive"],
      cz_min=cz["jackknife"]["increment_min"],
      dc_nlin=dc["jackknife"]["lineages_dropped"],
      dc_lo=dc["jackknife"]["increment_min"],
      dc_hi=dc["jackknife"]["increment_max"],
      dc_ok=dc["jackknife"]["n_ci_lo_positive"]))
P("Two further post hoc checks weaken the surviving set. An interval that "
  "pools {fa} fold assignments with {bpa} bootstrap draws in each, so "
  "that it carries fold assignment as well as resampling, widens the "
  "median half width of the {fn} claims from {hw0:.4f} to {hw1:.4f} and "
  "moves {fmv} of them: {f_se} drop from surviving to inconclusive, "
  "linsitinib against IGF1R and rucaparib against PARP1, and {f_le} from "
  "lineage explained to inconclusive, leaving {f_s} surviving, {f_e} "
  "explained and {f_i} inconclusive within the claim family. Replacing "
  "the lineage indicator with Oncotree primary disease, with any group "
  "below 15 models folded back into its lineage, raises the median number "
  "of groups from {g0} to {g1} and leaves {still} of the {tot} surviving "
  "pairs, 5 of the 12 inside the claim family, still surviving: nutlin-3a "
  "against MDM2, sapitinib and AZD8931 "
  "against ERBB2, venetoclax and ABT-737 against BCL2, and dacomitinib "
  "against ERBB2. The other nine do not: the four PARP1 claims, "
  "navitoclax against BCL2, cetuximab against EGFR, linsitinib against "
  "IGF1R, BAY AKT1 against AKT3 and crizotinib against ALK, with "
  "linsitinib and rucaparib already inconclusive on the rebuilt lineage "
  "fit. Their intervals do not widen; the increments themselves "
  "fall, by a median factor of {ratio:.2f} on the surviving pairs, as "
  "confounding by disease within a lineage would predict. Crizotinib "
  "against ALK falls furthest, from {cz_c:.4f} to {cz_f:.4f} with a lower "
  "bound of {cz_fl:.4f} on {cz_n} models over {cz_g} disease groups, and "
  "no disease group inside the lymphoid lines carries the association on "
  "its own. The surviving count should be read as specific to the "
  "encoding named in the method.".format(
      fa=fam["fold_assignments"], bpa=fam["bootstrap_per_assignment"],
      fn=fam["pairs_rebuilt"], hw0=fam["median_half_width_frozen"],
      hw1=fam["median_half_width_pooled"],
      fmv=fam["pairs_that_change_class"],
      f_se=[c["n"] for c in fam["changes"]
            if c["verdict_frozen"] == "survives"][0],
      f_le=[c["n"] for c in fam["changes"]
            if c["verdict_frozen"] == "lineage_explained"][0],
      f_s=fam["classification_pooled"].get("survives", 0),
      f_e=fam["classification_pooled"].get("lineage_explained", 0),
      f_i=fam["classification_pooled"].get("inconclusive", 0),
      g0=fe["median_groups_lineage"], g1=fe["median_groups_fine"],
      ratio=fe["median_increment_ratio_on_frozen_survivors"],
      still=fe["frozen_survivors_still_surviving_fine"],
      tot=fe["frozen_survivors_rebuilt"],
      cz_n=CZ_FINE["n_models"], cz_g=CZ_FINE["groups_fine"],
      cz_c=CZ_FINE["increment_lineage"], cz_f=CZ_FINE["increment_fine"],
      cz_fl=CZ_FINE["ci_lo_fine"]))
P("Four further pairs met the widened criterion with a within-lineage "
  "estimate that runs opposite to the claim, three of them AKT3 or ARAF "
  "against kinase inhibitors, where higher target expression predicts "
  "resistance inside lineages. They are a separate category, not masked "
  "claims. One, BAY AKT1 against AKT3, carries a lower bound above the "
  "survival margin and is therefore among the 15 pairs classified as "
  "surviving.")

doc.add_heading("3.4 An internal control from the BCL-2 inhibitors", level=2)
P("Six compounds in the panel are annotated against BCL2, and they "
  "separate on biomarker behavior alone (Figure 2C). The three BH3 "
  "mimetics that bind BCL2 with high affinity all survive: ABT-737 with "
  "an increment of 0.140, navitoclax 0.130, and venetoclax 0.103; under "
  "the finer encoding of Section 3.3 ABT-737 and venetoclax hold and "
  "navitoclax does not. Of these, only venetoclax is BCL2-selective; "
  "ABT-737 and navitoclax also inhibit BCL-XL and BCL-W, so the class the "
  "test recovers is defined by engagement of BCL2 at high affinity rather "
  "than by selectivity for it. Sabutoclax and TW-37, both characterized "
  "as promiscuous BCL-2 family binders, are classified lineage explained, "
  "with increments of -0.000 and -0.004 despite marginal correlations of "
  "-0.30 and -0.27 at p below 1e-15, and obatoclax shows no association. "
  "The test was given no compound annotation and separated the two groups "
  "from the response data alone, the strongest single piece of evidence "
  "here that its output corresponds to pharmacological structure rather "
  "than to artifacts of the fitting procedure.")

doc.add_heading("3.5 Stability of the classification across folds", level=2)
P("Classifications are stable where effects are large and variable where "
  "they are marginal. Nutlin-3a against MDM2, venetoclax against BCL2 and "
  "sapitinib against ERBB2 returned the same classification in 60 of 60 "
  "runs; cetuximab against EGFR and olaparib against PARP1 in 59 and 57 of "
  "60. Among the "
  "masked candidates the shares range from 1.00 down to 0.15.")

doc.add_heading("3.6 The worked example", level=2)
g = var["GLS"]
P(f"The preregistered glutaminase study returned a bounded null. Under Holm "
  f"correction the three primary hypotheses came to 0.43, 0.43 and 0.36, all "
  f"inside the registered equivalence margin, so no glutamine-pathway readout "
  f"beat lineage and genotype at predicting glutaminase dependence. The "
  f"variance decomposition locates the result: lineage alone explains "
  f"{g['r2_lineage'] * 100:.1f} percent of the out-of-fold variance in "
  f"glutaminase dependence, the gene's own expression adds "
  f"{g['inc_selfexpr'] * 100:.1f} percent, and its own copy number adds "
  f"nothing.")
P("The claim that motivated the study is classified inconclusive rather "
  "than lineage-explained. The marginal association of the glutaminase to "
  "glutamine synthetase ratio with CB-839 response is in the claimed "
  "direction and significant at p of 0.005, but it explains 0.5 percent "
  "of the variance, and lineage itself returns a negative out-of-fold "
  "R-squared on this compound's panel. Neither the claim nor its lineage "
  "alternative predicts CB-839 response in these data, which is more "
  "informative than either a confirmed or a refuted association.")
P("One registered secondary result had appeared to be a positive. A block "
  "of 225 measured metabolite pools predicted CB-839 response in an "
  "independent viability platform, adding 0.066 to cross-validated "
  "R-squared at p of 0.0006, with no effect on a second glutamine "
  "antagonist or on the functional readout. That study's own prespecified "
  "specificity test settles how to read it: fitted against 690 compounds "
  "on the same platform, the metabolite block reaches a Benjamini-"
  "Hochberg false discovery rate below 10 percent for 69 of them, while "
  "the one glutaminase inhibitor there sits at the 47th percentile of "
  "that distribution. A predictor that clears the bar for a tenth of an "
  "unrelated compound panel, and ranks near the median for the compound "
  "it was designed for, is more consistent with a general perturbation-"
  "response component than with compound-specific sensitivity, so the "
  "CB-839 result is not reported as a surviving positive. The comparison "
  "is a rank within the panel rather than a calibrated null. Lineage adjustment "
  "does not detect this failure mode, and we recommend the panel-wide "
  "specificity check as its companion.")
P("Its pipeline benchmark, seven drug and gene pairs frozen in advance as "
  "positive controls, recovered two at the registered 0.01 threshold, and "
  "no part of the present argument rests on it.")

note1 = []
A = hd["A_cytotoxic_benchmark"]
B = hd["B_pc_comparison"]
B2 = hd["B2_planted_signal"]
C = {f"{c['drug']}/{c['target_gene']}": c for c in hd["C_jackknife"]}
af = C["Afatinib/ERBB2"]
da = C["PF-00299804/ERBB2"]
D = hd["D_receptor_status"]
dp = {q["drug"]: q for q in D["pairs"] if "increment_over_receptor_status" in q}
r3 = B2["recovered"]["0.3"]
mg = {r["zero_margin"]: r for r in aud["margin_sensitivity"]}
th = {r["threshold"]: r for r in aud["marginal_threshold_sensitivity"]}
ts = aud["two_sided_equivalence"]

note1.append("The attrition is not peculiar to target-expression claims. On {:,} pairs "
  "pairing five standard cytotoxics with the 1,000 most variable transcripts, "
  "{} carry a marginal association significant at 0.01 in the direction of "
  "sensitivity and {} of those clear the survival threshold, an attrition of "
  "{:.1f} percent against the {:.0f} percent seen among target-expression "
  "claims (Figure S1). A cytotoxic acts through machinery common to dividing "
  "cells, so its response varies mostly between lineages, as does a "
  "transcript selected for variability across the panel.".format(A["pairs_tested"], A["marginal_hits"],
                  A["marginal_hits_surviving"], 100 * A["attrition_rate"],
                  100 * (1 - 12 / 157)))

note1.append("Principal components of the expression matrix, a natural alternative to a "
  "discrete lineage indicator, absorb the signal as well as the confounding. "
  "On a fresh fold assignment lineage adjustment returns {} of the {} "
  "survivors, while the leading 5, 10 and 20 components return {}, {} and {}, "
  "and on the survivors their increment is a median {:.2f}, {:.2f} and {:.2f} "
  "of the lineage-adjusted one (Figure S2A, S2B). Shrinkage alone would not "
  "settle the comparison, since a claim that ought to fall shrinks under any "
  "adjustment that works, but the planted signal does. Built from the part of "
  "the marker orthogonal to lineage, it is unconfounded by construction, so "
  "the correct answer is to recover it whole; at the largest planted size the "
  "lineage-adjusted test recovers {:.3f} against {:.3f}, {:.3f} and {:.3f} "
  "for the component tests, {:.0f} to {:.0f} percent of it, with the "
  "shortfall growing in the number of components (Figure S2C).".format(
      B["survivors_still_surviving"]["lineage"], B["survivors_in_scan"],
      B["survivors_still_surviving"]["pc5"],
      B["survivors_still_surviving"]["pc10"],
      B["survivors_still_surviving"]["pc20"],
      B["shrinkage_vs_lineage"]["pc5"]["median_ratio_on_survivors"],
      B["shrinkage_vs_lineage"]["pc10"]["median_ratio_on_survivors"],
      B["shrinkage_vs_lineage"]["pc20"]["median_ratio_on_survivors"],
      r3["lineage"], r3["pc5"], r3["pc10"], r3["pc20"],
      100 * min(r3[f"pc{k}_ratio_to_lineage"] for k in (5, 10, 20)),
      100 * max(r3[f"pc{k}_ratio_to_lineage"] for k in (5, 10, 20))))

note1.append("No masked claim of the frozen set rests on a single tissue. Dropping one lineage at a time "
  "leaves every increment positive, in all {} drops across the five "
  "candidates tested, four of them classified as masked by the scan and "
  "dacomitinib as surviving (Figure S3); breast is the most influential lineage for the "
  "three ERBB2 pairs, and removing it takes afatinib's increment from {:+.3f} "
  "to {:+.3f} and dacomitinib's from {:+.3f} to {:+.3f}. The interval is "
  "weaker than the point estimate: its lower bound stays above zero in {} of "
  "{} drops for afatinib and {} of {} for dacomitinib, and in fewer for the "
  "others. Crizotinib against ALK is outside this set and is weaker: "
  "dropping the lymphoid lines takes its increment from +0.141 to +0.012, "
  "and Supplementary Note 2 reports it. Splitting breast by the "
  "receptor-status annotation DepMap carries for {} models points the same "
  "way. The within-breast correlation of {:+.2f} to {:+.2f} sits in the "
  "HER2-positive group and is near zero in the triple-negative group, and "
  "ERBB2 expression still adds {:+.3f} to {:+.3f} over receptor status alone, "
  "although with roughly 45 labelled models per panel every one of those "
  "intervals includes zero (Figure S4). The finer split localizes the signal "
  "rather than dissolving it, and the subset size, not the result, limits "
  "what can be said.".format(
      sum(c["lineages_dropped"] for c in hd["C_jackknife"]),
      af["full_increment"], af["increment_min"],
      da["full_increment"], da["increment_min"],
      af["n_ci_lo_positive"], af["lineages_dropped"],
      da["n_ci_lo_positive"], da["lineages_dropped"],
      D["labels_available"],
      min(q["spearman_within_breast"] for q in dp.values()),
      max(q["spearman_within_breast"] for q in dp.values()),
      min(q["increment_over_receptor_status"] for q in dp.values()),
      max(q["increment_over_receptor_status"] for q in dp.values())))

note1.append(f"Finally, the marginal threshold and the two margins are conventions, and "
  f"varying them moves counts without reordering the claims (Supplementary "
  f"Table S1). Over a five-fold range of the margins the surviving count "
  f"among the 157 claims moves from {mg[0.005]['survives']} to "
  f"{mg[0.05]['survives']} and the lineage-explained count from "
  f"{mg[0.005]['lineage_explained']} to {mg[0.05]['lineage_explained']}, with "
  f"the inconclusive class absorbing the difference, and the surviving set "
  f"does not change over a fifty-fold range of the marginal threshold. The "
  f"equivalence condition as stated is one-sided, so a claim with a "
  f"substantially negative increment satisfies it; requiring the whole "
  f"interval to lie within plus or minus the equivalence margin leaves "
  f"{ts['interval_inside_two_sided_margin']} of the {ts['lineage_explained']} "
  f"lineage-explained claims in that class and moves "
  f"{ts['lower_bound_below_minus_margin']} to inconclusive. Users who want a "
  f"two-sided equivalence statement should adopt that form, at the cost of "
  f"those two claims.")


json.dump(note1, open(f"{OUT}/supp_note1.json", "w"), indent=1)

doc.add_heading("3.7 Robustness of the procedure", level=2)
P("Four analyses test the procedure rather than apply it; Supplementary "
  "Note 1 reports them in full. The attrition is not peculiar to "
  "target-expression claims: on 5,000 pairs of five standard cytotoxics "
  "with the 1,000 most variable transcripts it runs at 99.6 percent "
  "(Figure S1). Principal components of the expression matrix, in place "
  "of the lineage indicator, keep 5 to 10 of the 15 survivors where "
  "lineage keeps 13, and recover only 76 to 84 percent of a signal "
  "planted orthogonal to lineage that no correct adjustment should shrink "
  "(Figure S2). Dropping one lineage at a time leaves every masked "
  "increment positive across all 83 drops of the five candidates tested "
  "(Figure S3), crizotinib against ALK being outside "
  "that set and weaker, and splitting breast by receptor status places "
  "the ERBB2 correlation in the HER2-positive group without dissolving "
  "it, though at roughly 45 labelled models the intervals include zero "
  "(Figure S4). Varying the marginal threshold over a fifty-fold range "
  "leaves the surviving set unchanged, and varying the two margins over a "
  "five-fold range moves the surviving count among the 157 claims from 16 "
  "to 4, the inconclusive class absorbing the difference (Supplementary "
  "Table S1).")


# ======================= figures =======================
doc.add_picture(f"{OUT}/{FIG}_figure1.png", width=Cm(16.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
cr = cap.add_run(
    "Figure 1. What lineage adjustment does to a biomarker claim. (A) "
    "Classifications among the 157 drug and target-gene pairs with a marginal "
    "association significant at 0.01 in the claimed direction. (B) "
    "Decomposition of the median drop in log absolute t after adjustment, "
    "into effect shrinkage and the change in standard error, for two "
    "dependency screens. (C) Power of the unadjusted and adjusted tests "
    "against a planted effect that is unconfounded by construction, averaged "
    "over six group indicators and 300 permutations per cell.")
cr.font.size = Pt(9)
cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
cap.paragraph_format.space_after = Pt(14)

doc.add_picture(f"{OUT}/{FIG}_figure2.png", width=Cm(16.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
cr = cap.add_run(
    "Figure 2. Masked claims and an internal control. (A, B) Spearman "
    "correlation of target expression with the logarithm of the half-maximal "
    "inhibitory concentration within each lineage carrying at least 15 "
    "models, for two masked cases, with the panel-wide correlation marked. "
    "Lineage sizes are given in parentheses. (C) Increment in out-of-fold "
    "R-squared over lineage, with 95 percent bootstrap intervals, for the six "
    "compounds annotated against BCL2.")
cr.font.size = Pt(9)
cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
cap.paragraph_format.space_after = Pt(14)

# ======================= discussion =======================
doc.add_heading("4 Discussion", level=1)
P("Among drug-target expression claims with marginal statistical support "
  "in a large cell line panel, 54 percent are attributable to lineage and "
  "8 percent retain predictive value beyond it, with the remaining 38 "
  "percent unresolved at the stated margins. These proportions describe "
  "this claim family under these margins and should not be extrapolated "
  "to other biomarker classes. Two analyses argue against the alternative "
  "explanation, that adjustment is simply costing power: standard errors "
  "contract under adjustment rather than inflate, and in a null built to "
  "contain no confounding the adjusted test is as powerful as the "
  "unadjusted one. A marker that adds incremental value may still be a "
  "proxy for copy number, mutation, subtype or growth rate, and a marker "
  "attributed to lineage may still be a legitimate lineage-restricted "
  "biomarker.")
P("The masked class was not anticipated in the design and is the "
  "strongest argument for applying the procedure rather than relying on "
  "marginal analysis: a procedure that only deflates claims acts as a "
  "filter, while one that also recovers claims the marginal analysis "
  "rejects acts as a measurement instrument. The cases that hold are "
  "receptor tyrosine kinase inhibitors assayed against their own target's "
  "expression, and the mechanism is a sign reversal between components: "
  "ERBB2 is expressed in lineages that are not the most sensitive to its "
  "inhibitors, so the between-lineage and within-lineage components of "
  "the correlation have opposite signs and cancel in the marginal "
  "estimate. This is Simpson's paradox applied to a biomarker claim.")
P("Four recommendations follow. A reported marginal correlation between a "
  "marker and a response in a cell line panel should carry the increment "
  "over lineage, which costs one model fit. A null marginal correlation "
  "should not be read as refuting a claim without the within-lineage "
  "estimate. A classification should be reported with its stability "
  "across fold assignments, because at small effects the label moves. And "
  "a surviving claim should be checked for specificity against the rest "
  "of the compound panel.")

P("The same explanation covers each inverted pair: the marker is "
  "informative inside the tissue where the drug's target does the work "
  "and uninformative outside it. Dacomitinib has been profiled directly, "
  "with HER2-amplified breast lines far more likely to respond and HER2 "
  "transcript quantitatively associated with response (Kalous et al., "
  "2012), which our breast-restricted estimates reproduce. ALK adds a "
  "second mechanism, since crizotinib inhibits neuroblastoma lines "
  "carrying R1275Q-mutated or amplified wild-type ALK while F1174L lines "
  "are resistant through increased affinity for ATP (Bresler et al., "
  "2011), so expression predicts response only once the variant is held "
  "fixed.", space=8)

doc.add_heading("4.1 Limitations", level=2)
P("All analyses are associational and were performed in immortalized cell "
  "lines, so they do not address whether any of these markers predicts "
  "response in patients. The estimand is incremental out-of-fold "
  "predictive value over a specified lineage encoding, which is neither "
  "causal validity nor clinical qualification, and the classification "
  "labels should be read in that sense. The 60 claims classified as "
  "inconclusive are unresolved at these margins rather than refuted. The "
  "scan's intervals come from a paired bootstrap of the analysis set with "
  "the fold assignment held fixed, so they carry sampling variability in "
  "the cell lines and not the fold split; Section 3.5 reports that "
  "separately, and the post hoc interval of Section 3.3 pools the two. "
  "Independent replication in a second pharmacogenomic panel was not "
  "performed in this study, so discovery and validation are not separated "
  "here; the primary PRISM Repurposing screen covers many of these "
  "compounds and is the natural next test, and the cell lines shared with "
  "it were not checked. "
  "Lineage is modeled as a one-hot encoding of the Oncotree lineage, "
  "which is coarse, and the surviving count depends on that choice: the "
  "post hoc finer encoding of Section 3.3 keeps 6 of the 15 "
  "surviving pairs and absorbs crizotinib against ALK altogether. A finer "
  "encoding is also the harder test, since it spends degrees of freedom "
  "on groups of 15 models, and we report both rather than choose between "
  "them. The claim family tested, a drug against its own target's "
  "expression, is one of several shapes a biomarker claim takes; "
  "Supplementary Note 1 extends the test to variable transcripts against "
  "cytotoxics, where attrition is higher still, but neither shape settles "
  "what happens to the rest. Compound target annotation is taken from the "
  "release and not curated independently, so a mislabeled target produces "
  "a meaningless pair. The two margins are conventions, not derived "
  "quantities; Supplementary Table S1 reports counts across a five-fold "
  "range of them, and the ordering by increment does not depend on them. "
  "Finally, the survey of prior work reported in Section 1 rests on "
  "targeted literature searches rather than a systematic review, so we "
  "claim no exhaustive priority for the procedure.", space=14)

# ======================= back matter =======================
doc.add_heading("Data availability", level=1)
P("All primary data are public: DepMap Public 26Q3 and the Genomics of "
  "Drug Sensitivity in Cancer release 8.5 fitted dose response. The "
  "analysis code, the result tables for all 482 pairs with their q values "
  "and the threshold-sensitivity table behind Supplementary Table S1, and "
  "the scripts that reproduce every figure are at "
  "https://github.com/Abusneina/lineage-adjustment under an MIT license, "
  "archived at Zenodo (DOI [to be inserted on deposit]). The "
  "preregistration of the worked example is public at "
  "https://osf.io/yqv85 (DOI 10.17605/OSF.IO/YQV85), with its dated "
  "amendment record and its declaration of prior exposure.")

doc.add_heading("Funding", level=1)
P("This work received no specific grant from any funding agency.",
  single=True, space=10)

doc.add_heading("Conflict of interest", level=1)
P("None declared.", single=True, space=10)

doc.add_heading("References", level=1)
refs = [
    "Bresler, S.C., Wood, A.C., Haglund, E.A. et al. (2011) Differential "
    "inhibitor sensitivity of anaplastic lymphoma kinase variants found in "
    "neuroblastoma. Sci. Transl. Med., 3, 108ra114. "
    "doi:10.1126/scitranslmed.3002950",
    "De Kegel, B. and Ryan, C.J. (2019) Paralog buffering contributes to the "
    "variable essentiality of genes in cancer cell lines. PLoS Genet., 15, "
    "e1008466. doi:10.1371/journal.pgen.1008466",
    "De Kegel, B., Quinn, N., Thompson, N.A., Adams, D.J. and Ryan, C.J. "
    "(2021) Comprehensive prediction of robust synthetic lethality between "
    "paralog pairs in cancer cell lines. Cell Syst., 12, 1144-1159.e6. "
    "doi:10.1016/j.cels.2021.08.006",
    "Iorio, F., Knijnenburg, T.A., Vis, D.J. et al. (2016) A landscape of "
    "pharmacogenomic interactions in cancer. Cell, 166, 740-754. "
    "doi:10.1016/j.cell.2016.06.017",
    "Kalous, O., Conklin, D., Desai, A.J. et al. (2012) Dacomitinib "
    "(PF-00299804), an irreversible pan-HER inhibitor, inhibits "
    "proliferation of HER2-amplified breast cancer cell lines resistant to "
    "trastuzumab and lapatinib. Mol. Cancer Ther., 11, 1978-1987. "
    "doi:10.1158/1535-7163.MCT-11-0730",
    "Koferle, A., Schlattl, A., Hormann, A. et al. (2022) Interrogation of "
    "cancer gene dependencies reveals paralog interactions of autosome and "
    "sex chromosome-encoded genes. Cell Rep., 39, 110636. "
    "doi:10.1016/j.celrep.2022.110636",
    "Kohsaka, S., Yagishita, S., Shirai, Y. et al. (2024) A molecular glue "
    "RBM39-degrader induces synthetic lethality in cancer cells with "
    "homologous recombination repair deficiency. NPJ Precis. Oncol., 8, 117. "
    "doi:10.1038/s41698-024-00610-0",
    "Lagziel, S., Lee, W.D. and Shlomi, T. (2019) Inferring cancer "
    "dependencies on metabolic genes from large-scale genetic screens. BMC "
    "Biol., 17, 37. doi:10.1186/s12915-019-0654-4",
    "Neggers, J.E., Paolella, B.R., Asfaw, A. et al. (2020) Synthetic lethal "
    "interaction between the ESCRT paralog enzymes VPS4A and VPS4B in cancers "
    "harboring loss of chromosome 18q or 16q. Cell Rep., 33, 108493. "
    "doi:10.1016/j.celrep.2020.108493",
    "Park, J. et al. (2022) Glutamine metabolism and its relation to "
    "glutaminase inhibition. Mol. Metab., 101576. "
    "doi:10.1016/j.molmet.2022.101576",
    "Szymanska, E., Nowak, P., Kolmus, K. et al. (2020) Synthetic lethality "
    "between VPS4A and VPS4B triggers an inflammatory response in colorectal "
    "cancer. EMBO Mol. Med., 12, e10812. doi:10.15252/emmm.201910812",
    "Tambay, V. et al. (2025) Glutaminase and glutamine synthetase balance in "
    "cancer cell lines. Int. J. Mol. Sci., 26, 9653. "
    "doi:10.3390/ijms26199653",
    "van der Lelij, P., Lieb, S., Jude, J. et al. (2017) Synthetic lethality "
    "between the cohesin subunits STAG1 and STAG2 in diverse cancer contexts. "
    "eLife, 6, e26980. doi:10.7554/eLife.26980",
    "Vinceti, A., Iannuzzi, R.M., Boyle, I. et al. (2024) A benchmark of "
    "computational methods for correcting biases of established and unknown "
    "origin in CRISPR-Cas9 screening data. Genome Biol., 25, 192. "
    "doi:10.1186/s13059-024-03336-1",
    "Zoppoli, G., Regairaz, M., Leo, E. et al. (2012) Putative DNA/RNA "
    "helicase Schlafen-11 (SLFN11) sensitizes cancer cells to DNA-damaging "
    "agents. Proc. Natl Acad. Sci. USA, 109, 15030-15035. "
    "doi:10.1073/pnas.1205943109",
]
for r in refs:
    p = doc.add_paragraph()
    run = p.add_run(r)
    run.font.size = Pt(9.5)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)

doc.save(f"{ROOT}/{STAMP}_Lineage_adjustment_manuscript.docx")
print("wrote", f"{ROOT}/{STAMP}_Lineage_adjustment_manuscript.docx")
