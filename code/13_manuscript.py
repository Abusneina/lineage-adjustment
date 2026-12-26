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
SUPP = os.environ.get("FIGSTAMP", STAMP)
FIG = os.environ.get("FIGSTAMP", STAMP)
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


def figure(name, caption_text):
    """Places a figure and its caption as one block that no page break splits.

    Each figure sits immediately after the paragraph that first cites it, as
    Table 1 and Table 2 do.
    """
    # figure3 is rendered in this run by 56_figure3.py, so it carries the
    # current stamp; figures 1 and 2 are unchanged since FIG.
    stamp = STAMP if name == "figure3" else FIG
    doc.add_picture(f"{OUT}/{stamp}_{name}.png", width=Cm(16.0))
    img = doc.paragraphs[-1]
    img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img.paragraph_format.space_before = Pt(10)
    img.paragraph_format.keep_with_next = True
    cap = doc.add_paragraph()
    cr = cap.add_run(caption_text)
    cr.font.size = Pt(9)
    cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    cap.paragraph_format.space_after = Pt(14)
    cap.paragraph_format.keep_together = True


# ======================= title block =======================
P("BCL2, ERBB2 and MDM2 expression predicts drug response beyond tissue "
  "lineage in cancer cell lines", bold=True, size=14, space=8,
  single=True)
P("Abdelmuhsen M. Abusneina, PhD", size=11, space=2, single=True)
P("Department of Molecular Diagnostics, Faculty of Biomedical Sciences, "
  "University of Benghazi, Fourth Ring Road, Benghazi, Libya", size=9.5,
  space=2, single=True, italic=True)
P("ORCID 0000-0001-9909-5588. Correspondence: "
  "abdelmuhsen.abusneina@uob.edu.ly", size=9.5, space=14, single=True)

# ======================= abstract =======================
doc.add_heading("Abstract", level=1)
P("Tissue lineage shapes gene expression in cancer cell lines and accounts "
  "for part of the variation in their drug response. An association between "
  "the expression of a gene and the response to a drug can therefore arise "
  "from lineage alone, and no standing procedure tests whether such an "
  "association survives adjustment for it. "
  "We define a five-step test of a marker's incremental out-of-fold "
  "predictive value over a one-hot lineage encoding, returning one of five "
  "classifications, and apply it to 482 drug and target-gene pairs in the "
  "Genomics of Drug Sensitivity in Cancer panel. Of the 157 claims with "
  "marginal support, 85 are explained by lineage, 12 retain predictive "
  "value beyond it, and 60 are inconclusive. The effect shrinks under "
  "adjustment while the standard error contracts, so the attrition follows "
  "the estimate, and the surviving count depends on "
  "the encoding: 12 as registered, 5 under a finer grouping by "
  "disease and 6 when that grouping is penalized. Of the 15 pairs of 482 "
  "surviving as registered, published CRISPR knockout screens "
  "corroborate 8 of the 14 that could be tested, among them BCL2, ERBB2 and "
  "MDM2 claims against their own inhibitors, while the four PARP1 claims "
  "are corroborated by none. The test also recovers associations that "
  "lineage conceals, among them ERBB2 pairs that marginal analysis rejects. "
  "A gene-level biomarker claim drawn from a cell line panel "
  "therefore needs a lineage-adjusted estimate before it is read as "
  "evidence that the gene\'s product drives the response.", space=6)

P("Keywords: lineage confounding; drug response; cancer cell line panels; "
  "biomarker validation; gene expression; cross-validation", space=14)

# ======================= introduction =======================
doc.add_heading("1 Introduction", level=1)
P("The large cancer cell line panels are the principal resource in which "
  "molecular biomarkers are evaluated. A gene's expression is correlated "
  "against a drug's half-maximal inhibitory concentration across several "
  "hundred lines, and the pairing enters the literature as a candidate "
  "predictor of response and, by implication, as evidence that the gene's "
  "product participates in the response. Such claims are how the function of "
  "many genes in drug action is currently inferred, so whether they hold "
  "determines what is attributed to a gene.")
P("These associations are open to confounding by tissue lineage. Tissue "
  "lineage accounts for part of the variation in drug response across the "
  "panel, as its pharmacogenomic landscape showed directly (Iorio et al., "
  "2016), and it shapes which genes a cell expresses. Any "
  "marker whose expression tracks lineage will therefore correlate with "
  "the response to any drug whose activity tracks lineage, with no causal "
  "relation between the two. The correlation and its p value are computed "
  "correctly; the inference about the gene is not thereby supported.")
P("Conditioning a panel on a "
  "panel-level variable has a direct precedent: Geeleher et al. (2016) "
  "estimated each line's general level of sensitivity to all drugs, "
  "conditioned on it, and reported that biomarkers found that way were "
  "more likely to hold in clinical trials. Independent work on cell line "
  "annotation supports the same premise, reporting "
  "that flat classification schemes confound tumor-specific and "
  "tissue-of-origin signals (Mikkonen et al., 2026). Studies that model "
  "drug response or "
  "gene dependency routinely include lineage among their covariates, and "
  "work on metabolic gene essentiality has reported that expression of a "
  "metabolic gene predicts dependency on it weakly "
  "(Lagziel et al., 2019). What is missing is the inverse operation: a "
  "stated procedure that takes a claim already in the literature and "
  "returns a categorical assessment of whether it persists after "
  "adjustment.")
P("We define such a test and apply it across the panel. To keep the "
  "procedure auditable and reusable, it uses only out-of-fold "
  "cross-validation, a one-hot lineage design, a paired bootstrap and two "
  "margins fixed in advance. Its output is a classification rather than a p "
  "value, since the quantity at issue is categorical: whether the marker's "
  "expression retains predictive value for the response beyond the lineage "
  "of the lines, whether lineage accounts for the association, or whether "
  "lineage conceals one. Applied to 482 pairs, it separates the gene-level "
  "claims that retain predictive value, among them BCL2, ERBB2 and MDM2 "
  "against their own inhibitors, from the majority that lineage accounts "
  "for, and it identifies a class of ERBB2 claims that lineage conceals "
  "from marginal analysis.")
# ======================= methods =======================
doc.add_heading("2 Materials and methods", level=1)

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

doc.add_heading("2.2 The lineage-adjustment test", level=2)
P("Let y be the response, standardized within drug, x the claimed marker "
  "and L a one-hot encoding of lineage. Three models are fitted: y on L, y "
  "on x, and y on L and x together. Writing R2(.) for the coefficient of "
  "determination computed from pooled out-of-fold predictions, the quantity "
  "estimated is the increment D = R2(L, x) - R2(L). All model fitting is "
  "five-fold cross-validated, so a predictor that adds no out-of-fold "
  "predictive value yields an increment at or below zero.")
P("Every model is an ordinary least squares fit with a ridge term of 1e-6 "
  "for numerical stability, on an intercept, the lineage indicators and, "
  "where present, the standardized marker. Lineage appears as a full set "
  "of indicator columns beside the intercept rather than with a reference "
  "level, which the ridge term makes identifiable; a lineage present only in "
  "a held-out fold is predicted at the intercept. No variable selection or "
  "tuning is performed. The quantity estimated is the marker's incremental "
  "out-of-fold predictive value over this encoding. The procedure supports "
  "no causal or clinical interpretation of that quantity.")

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
  "surviving; Section 3.3 reports those pairs as meeting both the surviving and the masked condition. "
  "Table 1 gives the five classifications with the condition that defines "
  "each and the reading it carries.")
table(["Classification", "Condition", "Reading"],
      [["Survives",
        "First condition: lower bound of the increment above 0.01",
        "The marker adds predictive value that lineage does not supply"],
       ["Lineage explained",
        "Marginal association significant at 0.01 in the claimed direction, "
        "upper bound of the increment below 0.02",
        "Lineage accounts for the marginal association"],
       ["Lineage masked",
        "No marginal association in the claimed direction, increment "
        "positive, within-lineage estimate in the claimed direction",
        "Lineage conceals an association that holds inside lineages"],
       ["No association",
        "No marginal association in the claimed direction and the increment "
        "does not exclude zero",
        "No marginal association to explain"],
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

doc.add_heading("2.4 Paralog and genotype dependency screens", level=2)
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
  "it. These two explanations have different implications and must be "
  "separated before any "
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
P("Fold assignment moves the estimate, and the magnitude of that movement "
  "is quantified here. Each reported pair was retested under 60 independent fold "
  "assignments, and we report the share of runs giving each "
  "classification. For the masked cases we added two further nulls built "
  "on the real marker and response vectors: the marker permuted freely, "
  "and the marker permuted within lineage, which keeps its "
  "between-lineage structure exactly and removes any within-lineage "
  "association. The second is the stricter test, since it establishes "
  "whether lineage structure alone reproduces the classification. Each ran 400 "
  "times per case, on the four pairs the scan classified as masked. The "
  "two pairs that meet the masked condition but clear the survival margin "
  "were outside that frozen set; Section 3.3 reports the same two nulls "
  "for them, run after the scan was frozen.")

doc.add_heading("2.7 Preregistered study of glutaminase dependence", level=2)
P("A preregistered study of glutaminase dependence provides the worked "
  "example (OSF registration yqv85, DOI 10.17605/OSF.IO/YQV85). It asked "
  "whether a transcript-level readout of the glutamine pathway predicts "
  "glutaminase dependence or glutaminase-inhibitor response, with "
  "hypotheses, outcomes, covariates, equivalence margins and the analysis "
  "set fixed in advance, and every design change entered as a dated "
  "amendment entered before any result was computed. The premise under test, that the "
  "balance of glutaminase to glutamine synthetase sets sensitivity, rests on "
  "work in single tumor types: a raised glutaminase to glutamine synthetase "
  "ratio accompanies an increased response to a glutaminase inhibitor in "
  "gemcitabine-resistant pancreatic lines (Park et al., 2022), and "
  "hepatocellular tumors shift from the liver to the kidney glutaminase "
  "isoform with a concomitant rise in glutamine synthetase (Tambay et al., "
  "2025). Its "
  "results are reported as registered.")

doc.add_heading("2.8 Robustness analyses", level=2)
P("Four further analyses test the procedure itself, not its application, and all "
  "are exploratory. The test was run on five standard cytotoxics against "
  "the 1,000 most variable transcripts, 5,000 pairs in all, with "
  "vinorelbine in place of vincristine, which release 8.5 does not carry. "
  "The lineage indicator was replaced by the leading principal components "
  "of the expression matrix, taken 5, 10 and 20 at a time, on all 482 "
  "pairs. A claim can lose significance under an adjustment for reasons "
  "other than confounding, so we added a null with a known expected "
  "outcome, "
  "planting a signal built from the part of the marker orthogonal to "
  "lineage. The "
  "masked-class test was repeated dropping one lineage at a time, and the "
  "breast lines were split by receptor status as annotated in Model.csv, "
  "which is receptor status and not a PAM50 call.")

# ======================= results =======================
doc.add_heading("3 Results", level=1)

doc.add_heading("3.1 The majority of claims with marginal support are "
                "explained by "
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
  f"those lineage accounts for outnumber those that add predictive value by "
  f"about seven to one; the 60 inconclusive claims are unresolved rather "
  f"than refuted.")
figure("figure1",
    "Figure 1. Lineage adjustment of transcript-level biomarker claims. (A) "
    "Classifications among the 157 drug and target-gene pairs with a marginal "
    "association significant at 0.01 in the claimed direction. (B) "
    "Decomposition of the median drop in log absolute t after adjustment, "
    "into effect shrinkage and the change in standard error, for two "
    "dependency screens. (C) Power of the unadjusted and adjusted tests "
    "against a planted effect that is unconfounded by construction, averaged "
    "over six group indicators and 300 permutations per cell.")
P("Fifteen of the 482 pairs are classified as surviving in all, the three "
  "outside the 157 having no marginal support in the claimed direction. "
  "Two of them, crizotinib against ALK and dacomitinib against ERBB2, "
  "also meet the masked condition and are classified as surviving only "
  "because Table 1 evaluates that condition first; both are reported with "
  "the masked cases in Section 3.3. The third, BAY AKT1 against AKT3, "
  "runs opposite to the claim and is reported with the reversed pairs "
  "there.")
P("The largest increments belong to nutlin-3a against MDM2 expression "
  "(0.144), the BH3 mimetics against BCL2 (0.103 to 0.140), and the "
  "poly(ADP-ribose) polymerase inhibitors against PARP1 (0.045 to 0.055), "
  "with sapitinib and AZD8931 against ERBB2 and cetuximab against EGFR "
  "between them. The four PARP1 claims and cetuximab do not hold under "
  "the finer encoding of Section 3.3.")
P("One claim falls outside the scan, since SLFN11 is not the target of a "
  "topoisomerase I inhibitor, although its expression sensitizes cells to "
  "DNA-damaging agents (Zoppoli et al., 2012). "
  "Tested separately, SLFN11 expression against topotecan response in 554 "
  "models returns an increment of 0.213 (0.152 to 0.271), with the "
  "within-lineage correlation negative and significant at 0.05 in 11 of 13 "
  "lineages, and against SN-38 in 710 models it returns 0.131 (0.087 to "
  "0.172). Neither pair enters the 482-pair denominator.")
P("The claims explained by lineage are concentrated among tool compounds "
  "against chromatin targets. BRD4 against bromosporine, SMARCA2 and "
  "SMARCA4 against PFI3, EZH2 against GSK343 and DOT1L against SGC0946 "
  "each show marginal correlations between -0.22 and -0.25 at p below "
  "1e-8, and each adds less than 0.006 to out-of-fold R-squared once "
  "lineage is present.")

doc.add_heading("3.2 The attrition follows the effect estimate and not "
                "the standard error", level=2)
a, c = att["A_paralog"], att["C_genotype"]
P(f"Applied to two dependency screens on the same 1,206 models, lineage "
  f"adjustment removed {a['attrition'] * 100:.0f} percent of "
  f"{a['raw_hits']:,} paralog-buffering associations and "
  f"{c['attrition'] * 100:.0f} percent of {c['raw_hits']:,} "
  f"genotype-dependency associations. The decomposition shows that the "
  f"loss is in the effect and not in the standard error (Figure 1B). The median drop in log absolute t is "
  f"{a['median_log_t_ratio']:.3f} in the paralog screen, of which effect "
  f"shrinkage contributes {a['median_log_effect_ratio']:.3f} and the "
  f"standard-error term {a['median_log_se_ratio']:+.3f}, and "
  f"{c['median_log_t_ratio']:.3f} in the genotype screen with the same "
  f"pattern. In both the standard-error term is inconsistent with a power "
  f"explanation: adjusted standard errors are about 3 percent smaller, "
  f"because lineage absorbs residual variance.")
P("The permutation calibration gives the same reading, with the two power "
  "curves within 0.04 of each other across the planted effects (Figure 1C). "
  "At a planted effect that "
  "is unconfounded by construction, the unadjusted and adjusted tests have "
  "almost identical power at the smallest effect tested, 0.609 against "
  "0.574 averaged over the six indicators, and the two agree from a planted "
  "effect of 0.10 upward. Averaged the same way, the attrition predicted "
  "from power alone is 5.7 percent at the smallest effect and 0.6 percent "
  "or less at every larger one, against the 75 and 92 percent observed. The "
  "mean conceals a spread: at the smallest effect the loss runs from none "
  "for the NFE2L2 hotspot indicator to 17.7 percent for the KRAS hotspot "
  "indicator, so a power explanation is excluded on average and not for "
  "every indicator separately.")
P("In a minority of the associations eliminated, the estimate was retained "
  "while significance was lost: 329 in the paralog screen and 840 in "
  "the genotype screen retained at least 80 percent of their effect size.")

doc.add_heading("3.3 Lineage can conceal an association as well as create one",
                level=2)
P("Four pairs in the scan met the masked condition outright, and widening "
  "the criterion to any pair with no marginal support in the claimed "
  "direction yet a positive lower bound returned 10, six of them with a "
  "within-lineage estimate in the claimed direction. Retesting under 60 fold "
  "assignments separates them (Table 2). Dacomitinib carries the release "
  "name PF-00299804 in the source tables.")
rows = []
for c0 in sorted(stab["cases"], key=lambda z: -z["runs_with_ci_lo_above_zero"]):
    if c0["direction"] != "as claimed":
        continue
    if c0["raw_p"] < 0.01 and c0["raw_spearman"] < 0:
        continue
    rows.append([{"PF-00299804": "Dacomitinib"}.get(c0["drug"], c0["drug"]),
                 c0["target_gene"], c0["n_models"],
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
  "reaches 0.72, below the 0.80 threshold; ponatinib "
  "against PDGFRA and AZD3759 against EGFR do not hold.")
cz = [f for f in pos["focus_pairs"] if f["drug"] == "Crizotinib"][0]
dc = [f for f in pos["focus_pairs"] if f["drug"] == "PF-00299804"][0]
CZ = [f for f in pos["focus_pairs"] if f["drug"] == "Crizotinib"][0]
DC = [f for f in pos["focus_pairs"] if f["drug"] == "PF-00299804"][0]
fe = pos["finer_encoding"]
_fe = pd.read_parquet(f"{OUT}/posthoc_finer_encoding.parquet")
CZ_FINE = _fe[(_fe["drug"] == "Crizotinib") & (_fe["target_gene"] == "ALK")].iloc[0]
P("Crizotinib against ALK is the largest of these estimates. Its marginal "
  "correlation across the panel is absent and the association appears only "
  "once lineage is in the model.")
P("Two covariate checks and both permutation nulls were applied to these "
  "cases. Adding growth rate leaves the "
  "increments unchanged, and adding the compound's other named targets "
  "changes afatinib's from 0.056 to 0.052. On the four pairs the scan "
  "classified as masked, the masked classification arose in none of 400 "
  "draws under either permutation null and the observed increment exceeded "
  "all 400 draws of the stricter one, an empirical p of 0.0025. Among "
  "lineages carrying at least 15 models, the within-lineage correlation runs "
  "in the claimed direction in 12 of 16 for afatinib and in 10 of 17 for "
  "CP724714. Breast carries the largest estimate for both, and liver for "
  "CP724714. The lineages running the other way are small or weak; the "
  "largest is kidney, at 0.30 on 20 models, for CP724714 (Figure 2A, 2B).")
figure("figure2",
    "Figure 2. Masked claims and an internal control. (A) Afatinib against "
    "ERBB2 expression and (B) CP724714 against ERBB2 expression: Spearman "
    "correlation of target expression with the logarithm of the half-maximal "
    "inhibitory concentration within each lineage carrying at least 15 "
    "models, with the panel-wide correlation marked. "
    "Every such lineage is shown; those running in the claimed direction are "
    "colored and the rest are gray. Lineage sizes are given in parentheses. "
    "(C) The six compounds annotated against BCL2: increment in out-of-fold "
    "R-squared over lineage, with 95 percent bootstrap intervals, "
    "colored by classification: purple surviving, crimson lineage-explained "
    "and gray no association.")
P("The two pairs meeting both the surviving and the masked condition carried none of the three "
  "checks in the frozen analysis, so we ran them afterwards; they were added "
  "during revision and change none of its counts; Supplementary Note 1 "
  "reports them in full, with the two pairs in Supplementary Table S1 and "
  "the leave-one-lineage-out detail in Supplementary Table S2. Under both "
  "permutation "
  "nulls the increment for crizotinib against ALK exceeded every draw of the "
  "stricter null, an empirical p of {cz_p:.4f}, and dacomitinib against ERBB2 "
  "gave an empirical p of {dc_p:.4f}. The jackknife is weaker for "
  "crizotinib: only {cz_nlin} lineages carry the 15 models it requires, the "
  "increment stays positive in all of them but its lower bound clears zero in "
  "{cz_ok}, and dropping lymphoid lines alone takes it to {cz_min:.4f}. "
  "Dacomitinib holds across {dc_nlin} lineages, weakest when breast lines are "
  "dropped (Figure S1).".format(
      cz_p=CZ["null_within_lineage_permutation"]["empirical_p"],
      dc_p=DC["null_within_lineage_permutation"]["empirical_p"],
      cz_nlin=CZ["jackknife"]["lineages_dropped"],
      cz_ok=CZ["jackknife"]["n_ci_lo_positive"],
      cz_min=CZ["jackknife"]["increment_min"],
      dc_nlin=DC["jackknife"]["lineages_dropped"]))
P("Two further post hoc checks weaken the surviving set. An interval that "
  "pools {fa} fold assignments with {bpa} bootstrap draws in each, so that it "
  "carries fold assignment as well as resampling, widens the median half "
  "width of the {fn} claims from {hw0:.4f} to {hw1:.4f} and moves {fmv} of "
  "them, leaving {f_s} surviving within the claim family; linsitinib against "
  "IGF1R and rucaparib against PARP1 drop from surviving to inconclusive "
  "(Supplementary Table S3). "
  "Replacing the lineage indicator with Oncotree primary disease, with any "
  "group below 15 models folded back, leaves {still} of the {tot} surviving "
  "pairs. Their intervals do not widen; the increments themselves decrease, "
  "by a median factor of {ratio:.2f}. Crizotinib against ALK shows the "
  "largest decrease, from {cz_c:.4f} to "
  "{cz_f:.4f} with a lower bound of {cz_fl:.4f} on {cz_n} models over {cz_g} "
  "disease groups (Supplementary Table S4). Section 3.8 reports both of these beside a third encoding "
  "and a nested interval.".format(
      fa=fam["fold_assignments"], bpa=fam["bootstrap_per_assignment"],
      fn=fam["pairs_rebuilt"], hw0=fam["median_half_width_frozen"],
      hw1=fam["median_half_width_pooled"],
      fmv=fam["pairs_that_change_class"],
      f_s=fam["classification_pooled"].get("survives", 0),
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
P("Six compounds in the panel are annotated against BCL2, and they separate "
  "on biomarker behavior alone (Figure 2C). The three BH3 mimetics that bind "
  "BCL2 with high affinity all survive: ABT-737 at 0.140, navitoclax 0.130 "
  "and venetoclax 0.103, of which ABT-737 and venetoclax also hold under the "
  "finer encoding. Only venetoclax is BCL2-selective, so the class the test "
  "recovers is defined by high-affinity engagement of BCL2 rather than by "
  "selectivity for it. Sabutoclax and TW-37, promiscuous BCL-2 family "
  "binders, are classified lineage explained with increments of -0.000 and "
  "-0.004 despite marginal correlations of -0.30 and -0.27 at p below 1e-15, "
  "and obatoclax shows no association. The test was given no compound "
  "annotation.", space=8)
doc.add_heading("3.5 Stability of the classification across folds", level=2)
P("Classifications are stable where effects are large and variable where "
  "they are marginal. Nutlin-3a against MDM2, venetoclax against BCL2 and "
  "sapitinib against ERBB2 returned the same classification in 60 of 60 "
  "runs; cetuximab against EGFR and olaparib against PARP1 in 59 and 57 of "
  "60. Among the "
  "masked candidates the shares range from 1.00 down to 0.15.")

doc.add_heading("3.6 Application to a preregistered study of glutaminase dependence", level=2)
g = var["GLS"]
P(f"In the preregistered glutaminase study the three primary hypotheses "
  f"returned increments inside the registered equivalence margin. Under Holm "
  f"correction the three primary hypotheses came to 0.43, 0.43 and 0.36, all "
  f"inside the registered equivalence margin. Lineage alone explains "
  f"{g['r2_lineage'] * 100:.1f} percent of the out-of-fold variance in "
  f"glutaminase dependence, the gene's own expression adds "
  f"{g['inc_selfexpr'] * 100:.1f} percent, and its own copy number yields no "
  f"detectable increment.")
P("The claim that motivated the study is classified inconclusive and not "
  "lineage-explained. The marginal association of the glutaminase to "
  "glutamine synthetase ratio with CB-839 response is in the claimed "
  "direction at p of 0.005 but explains 0.5 percent of the variance, and "
  "lineage itself returns a negative out-of-fold R-squared on this compound's "
  "panel. Neither the claim nor its lineage alternative predicts CB-839 "
  "response in these data.")
P("One registered secondary result was reported as a positive. A block "
  "of 225 measured metabolite pools predicted CB-839 response in an "
  "independent viability platform, adding 0.066 to cross-validated R-squared "
  "at p of 0.0006. That study's own prespecified specificity test bears on "
  "it: fitted against 690 compounds of the GDSC panel, the "
  "metabolite block clears a false discovery rate of 10 percent for 69 of "
  "them, and BPTES, the only glutaminase inhibitor in that panel, falls at "
  "the 47th percentile of the same distribution. The specificity test and "
  "the positive come from different panels, so the comparison is indicative "
  "and not a direct control. The result is therefore not counted among the "
  "claims that retain predictive value.")
P("Its pipeline benchmark, seven drug and gene pairs frozen in advance as "
  "positive controls, recovered two at the registered 0.01 threshold.")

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
  "sensitivity and {} of those survive, an attrition of "
  "{:.1f} percent against the {:.0f} percent seen among target-expression "
  "claims (Figure S2). A cytotoxic acts through machinery common to dividing "
  "cells, so its response varies mostly between lineages, as does a "
  "transcript selected for variability across the panel. Survival requires "
  "the lower bound of the 95 percent interval to exceed the zero margin, not "
  "the point estimate, so of the 65 pairs whose increment exceeds that margin "
  "only 2 survive: SLFN11 against cisplatin, 0.0935 with a lower bound of "
  "0.0519, and SLFN11 against doxorubicin, 0.0374 with a lower bound of "
  "0.0123. Both agree with the SLFN11 result of Section 3.1.".format(A["pairs_tested"], A["marginal_hits"],
                  A["marginal_hits_surviving"], 100 * A["attrition_rate"],
                  100 * (1 - 12 / 157)))

note1.append("Principal components of the expression matrix, a natural alternative to a "
  "discrete lineage indicator, absorb the signal as well as the confounding. "
  "On a fresh fold assignment lineage adjustment returns {} of the {} "
  "survivors, while the leading 5, 10 and 20 components return {}, {} and {}, "
  "and on the survivors their increment is a median {:.2f}, {:.2f} and {:.2f} "
  "of the lineage-adjusted one (Figure S3A, S3B). A decrease in the estimate "
  "does not by itself distinguish the two adjustments, since a confounded "
  "claim decreases under either; the planted signal does distinguish them. "
  "Built from the part of the marker orthogonal to lineage, it is "
  "unconfounded by construction, so full recovery is the expected outcome; "
  "at the largest planted size the "
  "lineage-adjusted test recovers {:.3f} against {:.3f}, {:.3f} and {:.3f} "
  "for the component tests, {:.0f} to {:.0f} percent of it, with the "
  "shortfall growing in the number of components (Figure S3C).".format(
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
  "dacomitinib as surviving (Figure S4); breast is the most influential lineage for the "
  "three ERBB2 pairs, and removing it takes afatinib's increment from {:+.3f} "
  "to {:+.3f} and dacomitinib's from {:+.3f} to {:+.3f}. The interval is "
  "weaker than the point estimate: its lower bound stays above zero in {} of "
  "{} drops for afatinib and {} of {} for dacomitinib, and in fewer for the "
  "others. Crizotinib against ALK is outside this set and is weaker: "
  "dropping the lymphoid lines takes its increment from +0.141 to +0.012, "
  "and Supplementary Note 1 reports it. Splitting breast by the "
  "receptor-status annotation DepMap carries for {} models gives the same "
  "result. Across the five compounds the within-breast correlation runs from "
  "{:+.2f} to {:+.2f} in the HER2-positive group and is weaker in the "
  "triple-negative group, where it runs from {:+.2f} to {:+.2f}, and "
  "ERBB2 expression still adds {:+.3f} to {:+.3f} over receptor status alone, "
  "although with roughly 45 labelled models per panel every one of those "
  "intervals includes zero (Figure S5). The finer split localizes the signal "
  "rather than removing it, and the limit here is the number of labelled "
  "models.".format(
      sum(c["lineages_dropped"] for c in hd["C_jackknife"]),
      af["full_increment"], af["increment_min"],
      da["full_increment"], da["increment_min"],
      af["n_ci_lo_positive"], af["lineages_dropped"],
      da["n_ci_lo_positive"], da["lineages_dropped"],
      D["labels_available"],
      min(q["per_group"]["HER2 positive"]["spearman"] for q in dp.values()
          if "HER2 positive" in q.get("per_group", {})),
      max(q["per_group"]["HER2 positive"]["spearman"] for q in dp.values()
          if "HER2 positive" in q.get("per_group", {})),
      max(q["per_group"]["Triple negative"]["spearman"] for q in dp.values()
          if "Triple negative" in q.get("per_group", {})),
      min(q["per_group"]["Triple negative"]["spearman"] for q in dp.values()
          if "Triple negative" in q.get("per_group", {})),
      min(q["increment_over_receptor_status"] for q in dp.values()),
      max(q["increment_over_receptor_status"] for q in dp.values())))

note1.append(f"Finally, the marginal threshold and the two margins are conventions, and "
  f"varying them moves counts without reordering the claims (Supplementary "
  f"Table S5). Over a five-fold range of the margins the surviving count "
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
P("Four analyses test the procedure itself; Supplementary "
  "Note 2 reports them in full. The attrition is not peculiar to "
  "target-expression claims: on 5,000 pairs of five standard cytotoxics with "
  "the 1,000 most variable transcripts it runs at 99.6 percent, the two "
  "survivors being SLFN11 against cisplatin and against doxorubicin "
  "(Figure S2). "
  "Principal components of the expression matrix, in place of the lineage "
  "indicator, keep 5 to 10 of the 15 survivors where lineage keeps 13, and "
  "recover only 76 to 84 percent of a signal planted orthogonal to lineage "
  "that no correct adjustment should shrink (Figure S3). Dropping one lineage "
  "at a time leaves every masked increment positive across all 83 drops of "
  "the five candidates tested (Figure S4), and splitting breast by receptor "
  "status places the ERBB2 correlation in the HER2-positive group without "
  "removing it, though at roughly 45 labelled models the intervals include "
  "zero (Figure S5). Varying the marginal threshold over a fifty-fold range "
  "leaves the surviving set unchanged, and varying the two margins over a "
  "five-fold range moves the surviving count among the 157 claims from 16 to "
  "4 (Supplementary Table S5).")
doc.add_heading("3.8 Post hoc analyses of lineage encoding, a second drug panel and "
                "CRISPR dependency", level=2)
P("Nine analyses were run after the registered scan, each reported with its "
  "outcome as obtained; Supplementary Note 3 gives them in full, with the two that "
  "were specified in advance and the one filed as an amendment to the "
  "registration before it was run.")
P("Three findings bear on the counts above. First, the surviving count moves "
  "with the lineage encoding: 15 of 482 pairs and 12 of the 157 claims under "
  "the registered one-hot encoding, 6 and 5 under a primary-disease encoding "
  "with small groups folded back, and 8 and 6 when that encoding carries an "
  "L2 penalty whose strength is chosen inside each training fold. No pair "
  "selected the top of the penalty grid and the median selected strength was "
  "2.15, so the design did not collapse toward the coarse encoding; the "
  "median interval half width nevertheless rose to 0.0125 against 0.0093 as "
  "registered and 0.0078 unpenalized, so the attrition under a finer encoding "
  "is not a degrees-of-freedom cost. Across six encoding levels, from the "
  "registered one-hot lineage encoding to primary disease with no fold-back, "
  "the count meeting the survival condition runs 12, 9, 11, 11, 7 and 7 on "
  "a fresh fold draw (Figure 3A). Those counts include afatinib against "
  "ERBB2, which meets the condition at every level, and CP724714 against "
  "ERBB2 at one level, both of which the frozen scan classifies as masked, "
  "so they are counted here but are not among the 15 surviving pairs of "
  "Table 1. Five of those 15 meet the condition at every level, over four "
  "distinct compounds (Figure 3B). "
  "That draw returns 12 surviving pairs at the registered encoding, where the "
  "frozen scan gives 15, and 10 of the 157 claims, where the frozen scan "
  "gives 12. Differences of one or two levels therefore sit inside the "
  "variation between fold draws. Second, lineage alone explains a median "
  "out-of-fold R-squared of 0.146 in this panel against -0.042 in the "
  "primary PRISM Repurposing screen, so in that panel lineage accounts for "
  "no measurable share of the variance in response. Of the 15 surviving pairs, nine were matched and "
  "tested in that panel: two replicate, four fail and three are "
  "inconclusive, while six carry no matched compound. An independent "
  "dependency readout corroborates 8 of the 14 testable surviving pairs "
  "while leaving all four PARP1 claims flat. Third, the same test applied to the targets' copy number returns 6 "
  "surviving claims of 76, which is 7.9 percent against 7.6 percent for "
  "expression.")
figure("figure3",
  "Figure 3. Surviving claims against the granularity of the lineage "
  "encoding. (A) Number of pairs classified as surviving at each encoding "
  "level, for all 482 pairs and for the 157-claim family, with the median "
  "number of groups in the design printed above each point. (B) The pairs "
  "that survive the registered scan, shown as surviving (filled) or not at "
  "each level. Levels run from the registered one-hot lineage encoding to "
  "Oncotree primary disease with no fold-back. Both panels use a fresh fold "
  "draw, which returns 12 surviving pairs at the registered encoding where "
  "the frozen scan of Table 1 gives 15.")
P("Five surviving pairs clear the encoding, interval and dependency checks "
  "together: nutlin-3a against MDM2, ABT-737 and venetoclax against BCL2, "
  "and sapitinib against ERBB2 together with AZD8931 against ERBB2, two "
  "release names for one compound. Navitoclax against BCL2 holds at four of the six encoding "
  "levels and is not among them. Four of "
  "the five fail no check at all, over three distinct compounds and three "
  "targets.",
  space=14)

# ======================= discussion =======================
doc.add_heading("4 Discussion", level=1)
P("Among drug-target expression claims with marginal statistical support in "
  "a large cell line panel, 54 percent are attributable to lineage and 8 "
  "percent retain predictive value beyond it, with the remaining 38 percent "
  "unresolved at the stated margins. These proportions describe this claim "
  "family under these margins and should not be extrapolated to other "
  "biomarker classes. Two analyses argue against the alternative explanation, "
  "that adjustment reduces power: standard errors contract under "
  "adjustment rather than inflate, and in a null built to contain no "
  "confounding the adjusted test has the same power as the unadjusted one "
  "on average across six indicators, with a loss of up to 17.7 percent on "
  "one of them at the smallest effect.")
P("The masked class was not anticipated in the design. A procedure that "
  "only removes claims reduces the set of reported associations, whereas one "
  "that also returns associations the marginal analysis rejects changes the "
  "set in both directions. The pairs classified as masked are receptor "
  "tyrosine kinase inhibitors assayed against their own target's expression, "
  "and the mechanism is a sign reversal between components: ERBB2 is "
  "expressed in lineages of lower sensitivity to its inhibitors, so the "
  "between-lineage and within-lineage components have opposite signs and "
  "cancel in the marginal estimate.")
P("The same mechanism accounts for each inverted pair, meaning a pair whose "
  "within-lineage association runs in the claimed direction while the "
  "panel-wide association does not: the marker is informative inside the "
  "tissue in which the drug's target is operative and uninformative outside "
  "it. Dacomitinib has been profiled directly, with HER2-amplified breast "
  "lines more likely to respond (Kalous et al., 2012), which our "
  "breast-restricted estimates reproduce. ALK adds a second mechanism, since "
  "crizotinib inhibits neuroblastoma lines carrying R1275Q-mutated or "
  "amplified wild-type ALK while F1174L lines resist through increased "
  "affinity for ATP (Bresler et al., 2011), so expression predicts response "
  "only once the variant is held fixed.")
P("Four recommendations follow. A reported marginal correlation should carry "
  "the increment over lineage, which requires one additional model fit. A "
  "null marginal "
  "correlation should not be read as refuting a claim without the "
  "within-lineage estimate. A classification should be reported with its "
  "stability across fold assignments. And a surviving claim should be checked "
  "for specificity against the rest of the compound panel, since lineage "
  "adjustment does not detect a marker that predicts response to many "
  "unrelated compounds, the failure mode identified in Section 3.6. There "
  "the metabolite block that predicted response to a glutaminase inhibitor "
  "cleared the same threshold for 69 of 690 compounds, which is more "
  "consistent with a general perturbation-response component than with "
  "compound-specific sensitivity.", space=8)
P("Two cases require the post hoc results that bear on them. "
  "Crizotinib against ALK carries the largest increment in the scan at 0.138 "
  "and takes a different class under each of three encodings: surviving as "
  "registered, not retained under the finer encoding, and lineage masked "
  "under the regularized one, where the increment stays at 0.114 but the "
  "lower bound decreases to 0.004. The four PARP1 claims give the same "
  "outcome on two of "
  "the three checks: none is corroborated by the dependency readout and all "
  "fall under the finer encoding. In the second panel they divide, with "
  "niraparib and talazoparib replicating, rucaparib failing and olaparib "
  "inconclusive, and they are the only surviving pairs that replicate there "
  "at all. These results support the hypothesis, which they do not "
  "establish, that sensitivity to PARP inhibition reflects repair capacity "
  "rather than PARP1 abundance, so that PARP1 expression is a correlate of "
  "that capacity and not the determinant of response.", space=8)

doc.add_heading("4.1 Limitations", level=2)
P("All analyses are associational and were performed in immortalized cell "
  "lines, so they do not address whether any marker predicts response in "
  "patients. The estimand is incremental out-of-fold predictive value over a "
  "specified lineage encoding, which is neither causal validity nor clinical "
  "qualification. The 60 inconclusive claims are unresolved at these margins "
  "and not refuted, and they separate into two groups: 43 have an increment "
  "above the "
  "margin with an interval too wide to exclude it, while 17 have a point "
  "estimate at or below it. Resolving the 43 would take a median of about "
  "3,570 models against a panel of 975, so the majority are beyond this "
  "resource.")
P("The scan's intervals come from a paired bootstrap with the fold "
  "assignment held fixed; Section 3.5 reports fold variability separately and "
  "Section 3.8 reports an interval carrying both. The comparison with a "
  "second panel cannot adjudicate these claims, for the reason given in "
  "Section 3.8, and no dose-response panel of comparable size was available, "
  "so discovery and validation are not separated here.")
P("Lineage is modeled as a one-hot encoding of Oncotree lineage, which is "
  "coarse, and the surviving count depends on both the granularity of that "
  "term and the penalty placed on it, as Section 3.8 reports across three "
  "encodings. A finer encoding imposes a stricter requirement, since it "
  "spends degrees of "
  "freedom on small groups, and all three are reported without a choice "
  "between them; penalizing the finer encoding returns none of the claims it "
  "removes and leaves intervals wider, so the attrition under it is not a "
  "degrees-of-freedom artifact. Each surviving count therefore applies to "
  "the encoding stated with it. The copy number result, 6 surviving claims "
  "of 76 against 7.6 percent for expression, indicates that the attrition "
  "is a property of marker-response claims in this panel and not of "
  "expression markers alone, and the three statistical checks test one "
  "dataset in several ways without replicating it, so their convergence is "
  "not independent confirmation. The encoding rests on the Oncotree "
  "assignments as released, and reassignment of cell line annotations is "
  "itself an active problem (Mikkonen et al., 2026).")
P("The claim family tested, a drug against its own target's expression, is "
  "one of several marker types. Section 3.8 reports copy number and mutation "
  "for the same targets and Supplementary Note 2 extends the test to "
  "variable transcripts against cytotoxics. Each marker type carries "
  "structure the lineage term does not reach: a gene's copy number is shared "
  "along its chromosome arm and shifts with ploidy, and it drives expression, "
  "so agreement between those two marker types is expected and not "
  "confirmatory; mutation status carries mutational burden and repair status "
  "in the same way. The mutation marker type is also constrained by the "
  "release, "
  "since hotspot columns exist for only 34 of the 173 targets, so where a "
  "mechanism is discussed in terms of an activating variant the absence of a "
  "hotspot test is a property of the data.")
P("Compound target annotation is taken from the release and not curated "
  "independently. A check against ChEMBL confirmed 14 of the 18 "
  "claim-bearing compound-target pairs, returned no mechanism record for "
  "three, and did not confirm ponatinib against PDGFRA, which rests on "
  "binding data. Three pairs of release names are one compound each, so the "
  "15 surviving pairs span 14 compounds. The two margins are conventions, not "
  "derived quantities; Supplementary Table S5 reports counts across a "
  "five-fold range, and the ordering by increment does not depend on them.")
P("The survey of prior work rests on a structured but not "
  "systematic search of Europe PMC, recorded in the supplement with its "
  "queries and counts. Conditioning a panel on a panel-level variable is not "
  "new (Geeleher et al., 2016); what has not been reported is how many "
  "drug-target marker claims change class once lineage is adjusted for, and "
  "that is the quantity claimed here.", space=14)

doc.add_heading("5 Conclusions", level=1)
P("A marginal correlation between a gene's expression and a drug's "
  "response in a cell line panel is not by itself evidence that the "
  "gene's product drives that response. Of the 157 claims examined here, "
  "the majority are explained by the lineage of the lines in which they were "
  "measured, a minority retain predictive value after adjustment, among "
  "them BCL2, ERBB2 and MDM2 against their own inhibitors, and a further "
  "group, ERBB2 claims among them, is concealed by lineage and is detected "
  "only once lineage is adjusted for. Published CRISPR knockout screens "
  "corroborate 8 of the 14 surviving pairs they could test. The test "
  "requires one additional least squares fit "
  "beyond the analysis already performed on such a panel, so a "
  "lineage-adjusted estimate, reported with its interval and the encoding "
  "used, can accompany every marginal correlation drawn from it.")

# ======================= back matter =======================
doc.add_heading("Data availability", level=1)
P("All primary data are public. The worked example uses DepMap Public "
  "26Q3 (expression, Model.csv, copy number from OmicsCNGeneWGS.csv and the "
  "damaging and hotspot mutation matrices) and the Genomics of Drug "
  "Sensitivity in Cancer release 8.5 fitted dose response. The replication "
  "uses the PRISM Repurposing primary screen and the Chronos gene-effect "
  "matrix of DepMap Public 26Q3. The subset tables cut from these files, "
  "each with the SHA-256 of its source, are in the code archive. The "
  "analysis code, the result tables for all 482 pairs with their q values "
  "and the threshold-sensitivity table behind Supplementary Table S5, and "
  "the scripts that reproduce every figure are at "
  "https://github.com/Abusneina/lineage-adjustment under an MIT license, "
  "archived at Zenodo under the concept DOI "
  "https://doi.org/10.5281/zenodo.25609162, which resolves to the most "
  "recent version. Release v1.0.0 is the archived snapshot of the frozen "
  "scan. The "
  "preregistration of the worked example is public at "
  "https://osf.io/yqv85 (DOI 10.17605/OSF.IO/YQV85), with its dated "
  "amendment record and its declaration of prior exposure.")

doc.add_heading("CRediT authorship contribution statement", level=1)
P("Abdelmuhsen M. Abusneina: Conceptualization, Methodology, Software, "
  "Formal analysis, Investigation, Data curation, Visualization, Writing "
  "\u2013 original draft, Writing \u2013 review and editing.",
  single=True, space=10)

doc.add_heading("Funding", level=1)
P("This research did not receive any specific grant from funding agencies "
  "in the public, commercial, or not-for-profit sectors.",
  single=True, space=10)

doc.add_heading("Declaration of competing interest", level=1)
P("The author declares no competing financial or personal interests.",
  single=True, space=10)

doc.add_heading("Declaration of generative AI use", level=1)
P("During the preparation of this work the author used an AI assistant to "
  "write analysis code and to draft and edit text. After using this "
  "tool, the author reviewed and edited the content as needed and takes "
  "full responsibility for the content of the published article.",
  single=True, space=10)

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
    "Geeleher, P., Cox, N.J. and Huang, R.S. (2016) Cancer biomarker "
    "discovery is improved by accounting for variability in general levels of "
    "drug sensitivity in pre-clinical models. Genome Biol., 17, 190. "
    "doi:10.1186/s13059-016-1050-9",
    "Iorio, F., Knijnenburg, T.A., Vis, D.J. et al. (2016) A landscape of "
    "pharmacogenomic interactions in cancer. Cell, 166, 740-754. "
    "doi:10.1016/j.cell.2016.06.017",
    "Kalous, O., Conklin, D., Desai, A.J. et al. (2012) Dacomitinib "
    "(PF-00299804), an irreversible pan-HER inhibitor, inhibits "
    "proliferation of HER2-amplified breast cancer cell lines resistant to "
    "trastuzumab and lapatinib. Mol. Cancer Ther., 11, 1978-1987. "
    "doi:10.1158/1535-7163.MCT-11-0730",
    "Lagziel, S., Lee, W.D. and Shlomi, T. (2019) Inferring cancer "
    "dependencies on metabolic genes from large-scale genetic screens. BMC "
    "Biol., 17, 37. doi:10.1186/s12915-019-0654-4",
    "Mikkonen, J., Rintala, T.J. and Fortino, V. (2026) Hierarchical modeling "
    "of tumor subtypes in cell lines using large-scale genomic datasets. "
    "iScience, 29, 117315. doi:10.1016/j.isci.2026.117315",
    "Park, J.M., Peng, J.M., Shen, Y.S. et al. (2022) Phosphomimetic Dicer "
    "S1016E triggers a switch to glutamine metabolism in gemcitabine-resistant "
    "pancreatic cancer. Mol. Metab., 65, 101576. "
    "doi:10.1016/j.molmet.2022.101576",
    "Tambay, V., Raymond, V.A., Turcotte, S. and Bilodeau, M. (2025) "
    "Glutaminase reprogramming in hepatocellular carcinoma: implications for "
    "diagnosis, prognosis, and potential as a novel therapeutic target. Int. "
    "J. Mol. Sci., 26, 9653. doi:10.3390/ijms26199653",
    "Vinceti, A., Iannuzzi, R.M., Boyle, I. et al. (2024) A benchmark of "
    "computational methods for correcting biases of established and unknown "
    "origin in CRISPR-Cas9 screening data. Genome Biol., 25, 192. "
    "doi:10.1186/s13059-024-03336-1",
    "Zoppoli, G., Regairaz, M., Leo, E. et al. (2012) Putative DNA/RNA "
    "helicase Schlafen-11 (SLFN11) sensitizes cancer cells to DNA-damaging "
    "agents. Proc. Natl Acad. Sci. USA, 109, 15030-15035. "
    "doi:10.1073/pnas.1205943109",
]
import json as _js
import unicodedata as _ud
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "60_references.json"), encoding="utf-8") as _f:
    refs += _js.load(_f)
refs.sort(key=lambda r: _ud.normalize("NFKD", r).encode(
    "ascii", "ignore").decode().lower())
for r in refs:
    p = doc.add_paragraph()
    run = p.add_run(r)
    run.font.size = Pt(9.5)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)

import importlib.util as _iu
_sp = _iu.spec_from_file_location("final_text", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "59_final_text.py"))
_ft = _iu.module_from_spec(_sp)
_sp.loader.exec_module(_ft)
_i = [p.text for p in doc.paragraphs].index("Abstract") + 1
doc.paragraphs[_i].runs[0].text = _ft.ABSTRACT
_ft.apply(doc, _ft.MAIN)
_ft.apply(doc, _ft.CITE)
_ft.insert_after(doc, _ft.INSERT)
for _t in doc.tables:
    if _t.rows[0].cells[-1].text == "Reading":
        _rs = _t.rows[0].cells[-1].paragraphs[0].runs
        for _r in _rs:
            _r.text = ""
        _rs[-1].text = "Interpretation"
doc.save(f"{ROOT}/{STAMP}_Lineage_adjustment_manuscript.docx")
print("wrote", f"{ROOT}/{STAMP}_Lineage_adjustment_manuscript.docx")
