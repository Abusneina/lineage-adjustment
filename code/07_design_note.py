#!/usr/bin/env python3
"""Build the design note for the Paper B redesign pilot (A4, American English)."""
import json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = "/mnt/project-files/protocol_b/newdesign"
STAMP = "2026-12-23_2020"
CHARCOAL = RGBColor(0x2E, 0x2E, 0x34)
CRIMSON = RGBColor(0xB3, 0x12, 0x3C)


def shade(cell, hexcolor):
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), hexcolor)
    cell._tc.get_or_add_tcPr().append(el)


def merge_down(table, col, start, end):
    """Vertically merge a repeated category label, as Adam's tables require."""
    a = table.cell(start, col)
    for r in range(start + 1, end + 1):
        a = a.merge(table.cell(r, col))
    return a


doc = Document()
for s in doc.sections:
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.5)
    s.top_margin = s.bottom_margin = Cm(2.5)

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15

for level, size in [("Heading 1", 14), ("Heading 2", 11.5)]:
    h = doc.styles[level]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.color.rgb = CHARCOAL
    h.font.bold = True


def P(text, bold=False, italic=False, size=None, space=6, align=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space)
    if align:
        p.alignment = align
    return p


def B(text, space=3):
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.space_after = Pt(space)
    return p


def table(headers, rows, widths=None, merge_col0=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        run = c.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        shade(c, "EFEFF2")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(9)
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    if merge_col0:
        for start, end in merge_col0:
            merge_down(t, 0, start, end)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


# ---------------------------------------------------------------- title
P("Rebuilding Paper B on predictors that work", bold=True, size=16, space=2)
P("A pilot of four strategies, run before anything is registered", italic=True,
  size=11, space=2)
P("Abdelmuhsen M. Abusneina, PhD. Department of Molecular Diagnostics, Faculty "
  "of Biomedical Sciences, University of Benghazi. December 23, 2026.",
  size=9, space=14)

# ---------------------------------------------------------------- summary
doc.add_heading("1. What this is and what came out of it", level=1)
P("You picked four ways to change the odds on the next paper. I piloted all "
  "four on the DepMap and GDSC data already on disk, as exploratory analyses. "
  "No preregistration was created, amended, or opened, and nothing in the "
  "registered Protocol B run was read or altered. The point of a pilot is to "
  "find out whether the effect is there before a protocol is written, so every "
  "number below is exploratory and is reported as such.")
P("Three findings decide the ranking.")
B("Changing the predictor class works, and the size of the change is now "
  "measured rather than asserted. The registered pathway-mRNA predictor gave a "
  "bounded null. Genotype and paralog predictors on the same cell lines give "
  "median absolute effect sizes of 0.73 and 0.51 in Cohen's d, and all 60 "
  "shortlisted candidates keep a negative confidence interval after adjustment "
  "for lineage, growth rate, and the target gene's own expression.")
B("The question types with a high hit rate also have a high prior-publication "
  "rate. Every strong hit the screens produced is already in the literature, "
  "including the ones I would have ranked first. Paralog buffering across "
  "DepMap has been published three times over, and the strongest collateral "
  "deletion result reproduces a finding published twice in 2020. Effect size is "
  "not the binding constraint here. Novelty is.")
B("The lineage result is the one piece of ground that looks open. The "
  "lineage-adjustment test I built separates claims that survive from claims "
  "that do not, and it also found a case that runs the other way, where lineage "
  "hides a real association rather than manufacturing a false one. I found no "
  "paper offering this as a stated, reusable procedure.")
P("Section 9 sets out the one decision that is yours: whether this becomes a "
  "second paper or reshapes Paper B around the lineage-adjustment method with "
  "the glutamine null as its worked example.")

# ---------------------------------------------------------------- data
doc.add_heading("2. Data and method, in brief", level=1)
P("DepMap Public 26Q3 CRISPR gene effect, expression, genome-wide copy number, "
  "and the hotspot and damaging somatic mutation matrices, with Model.csv for "
  "lineage and the inferred sequence growth rate averaged per model under the "
  "rule entered as the fifth amendment. The genome-wide copy-number matrix was "
  "pulled back from your Drive folder on December 23 and its checksum matches "
  "the file verified on December 16, so it is the same release. Gene families "
  "and cytoband locations come from the HGNC complete set, downloaded the same "
  "day, because no local file carries paralog annotation and Ensembl is not "
  "reachable from this environment.")
P("The analysis set is the 1,206 models that carry all five data types, after "
  "excluding fibroblast and engineered lines as the registered population rule "
  "does. Models with a complete dependency column number 17,083 genes, of which "
  "3,027 are selectively essential at a standard deviation of 0.20 or more.")
P("All model fitting is five-fold out-of-fold least squares, with R-squared "
  "computed from pooled out-of-fold predictions, so a predictor that adds "
  "nothing scores at or below zero rather than being flattered by its own fit. "
  "Group contrasts are Welch tests with Benjamini-Hochberg control at 10 "
  "percent within each screen. The Benjamini-Hochberg routine reproduces the "
  "1995 paper's own worked example and the Welch statistics match SciPy to "
  "machine precision.")

# ---------------------------------------------------------------- strategy 1
doc.add_heading("3. Strategy one: changing the predictor class", level=1)
P("The registered question asked whether a transcript-level readout of the "
  "glutamine pathway predicts glutaminase dependence. It came back a bounded "
  "null. The pilot asks the same kind of question of four other predictor "
  "classes on the same cells, and reports what each explains.")
P("For GLS dependence specifically, the decomposition is stark. Lineage alone "
  "gives an out-of-fold R-squared of 0.068. Adding the gene's own expression "
  "gains 0.004. Adding its own copy number gains nothing. The 23-term driver "
  "genotype block loses 0.034, which is what overfitting looks like when a wide "
  "block is applied to a gene that no driver governs. So about 7 percent of the "
  "variance in GLS dependence is lineage, and the rest is not explained by any "
  "readout tested here.")
P("Panel-wide, among the 3,027 selectively essential genes, lineage is the "
  "single strongest class: median R-squared 0.012, mean 0.022, and 0.070 at the "
  "90th percentile. The gene's own expression adds 0.016 at the 90th percentile "
  "over lineage and growth rate, and its own copy number 0.015. For the median "
  "gene, nothing predicts anything, which is itself a usable result.")
P("The classes separate completely once the question is asked gene by gene "
  "rather than panel-wide. The genes where the driver genotype block gains most "
  "are NRAS at 0.53, MDM2 at 0.32, KRAS at 0.26, BRAF at 0.24, and TP53 at "
  "0.23. The genes where the gene's own expression gains most are the lineage "
  "transcription factors: HNF1B at 0.37, ASCL1 and TP63 at 0.24, SOX10 at 0.22. "
  "This is the measured contrast with the mRNA null, and it says something "
  "sharper than the slogan. Genotype predicts dependency enormously, but only "
  "for the matched gene. As a generic block it is worse than useless.")

# ---------------------------------------------------------------- strategy 2
doc.add_heading("4. Strategy two: question types with a high hit rate", level=1)
P("Three screens, each run twice, once on raw dependency and once on dependency "
  "residualized on lineage.")

doc.add_heading("4.1 Paralog buffering", level=2)
P("For every HGNC family of two to eight members, is dependency on gene A "
  "stronger where its family partner B sits in the bottom third of expression? "
  "20,747 ordered pairs tested. 2,249 cleared the raw bar, 580 cleared it after "
  "lineage adjustment, and 366 of those run in the direction the hypothesis "
  "predicts. The strongest are EFR3A given low EFR3B at a lineage-adjusted "
  "difference of 0.42 in gene effect, GSPT1 given GSPT2 at 0.31, MAGOH given "
  "MAGOHB at 0.28, CHMP4B given CHMP4A at 0.27, and VPS4A given VPS4B at 0.23.")

doc.add_heading("4.2 Collateral deletion", level=2)
P("This screen failed, and the way it failed is worth recording. On the first "
  "pass its largest hits were ZFX given deleted ZFY, KDM5C given KDM5D, and "
  "KMT2C given UTY, with 847 to 872 models in the deleted group. That is loss "
  "of the Y chromosome in female-derived lines, not somatic collateral "
  "deletion. The association is real biology and was published by Köferle and "
  "colleagues in 2022, but it is not the question I was asking.")
P("Rerun with sex-chromosome genes excluded, the screen returns almost nothing. "
  "At a deep-deletion threshold of 0.25 relative copy number, only 97 autosomal "
  "genes reach ten deleted models, 74 tests are possible, and no hit runs in the "
  "expected direction. Loosening the threshold to 0.40 gives 1,012 tests and two "
  "directional hits: VPS4A given deleted VPS4B, at a lineage-adjusted difference "
  "of 0.56 across 49 deleted models, and KDM4B given KDM4C, at 0.07. Neither "
  "shares a cytoband with a tumor suppressor on the list used, although VPS4B "
  "sits at 18q21.33 on the same arm as SMAD4 at 18q21.2, which is exactly the "
  "co-deletion the published work describes. The cytoband test was drawn too "
  "finely and should be at arm level.")
P("The honest conclusion is that the panel does not contain enough deeply "
  "deleted autosomal passenger genes with an annotated family partner to "
  "support this question at the scale that would make a paper.")

doc.add_heading("4.3 Genotype-defined dependency", level=2)
P("Twenty-five drivers, hotspot calls for oncogenes and damaging calls for "
  "tumor suppressors, against all 17,083 dependency columns. 427,075 tests, "
  "4,741 raw hits, 412 after lineage adjustment, of which 394 were also raw "
  "hits. Removing the trivial self-dependencies leaves 142 candidates.")
P("The screen recovers textbook biology, which is the validation it needed: "
  "NRAS-mutant lines depend on NRAS, SHOC2, and RAF1; BRAF-mutant lines on "
  "BRAF, MAPK1, and MAP2K1; RB1-null lines on SKP2, E2F3, CDK2, and CCNE2; "
  "ARID1A-mutant lines on ARID1B; TP53-mutant lines on nothing in the p53 "
  "pathway, with the expected sign reversal.")

doc.add_heading("4.4 The novelty audit, which changes the ranking", level=2)
P("Searching PubMed for each shortlisted candidate before ranking turned out to "
  "matter more than the effect sizes. According to PubMed:")
B("Paralog buffering across DepMap cell lines was published by De Kegel and "
  "Ryan in 2019 on 558 lines "
  "(https://doi.org/10.1371/journal.pgen.1008466), extended to a predictive "
  "classifier over more than 700 lines by De Kegel and colleagues in 2021 "
  "(https://doi.org/10.1016/j.cels.2021.08.006), and screened again by Köferle "
  "and colleagues in 2022, who reported more than 2,000 candidate dependencies "
  "and the chromosome-Y result my first pass rediscovered "
  "(https://doi.org/10.1016/j.celrep.2022.110636).")
B("VPS4A given VPS4B loss, my single strongest collateral-deletion hit, was "
  "published twice in 2020, by Neggers and colleagues, who name the VPS4B and "
  "SMAD4 co-deletion on 18q explicitly "
  "(https://doi.org/10.1016/j.celrep.2020.108493), and by Szymanska and "
  "colleagues (https://doi.org/10.15252/emmm.201910812).")
B("STAG2 given STAG1 was published in 2017 "
  "(https://doi.org/10.7554/eLife.26980). The BRCA2 and RBM39 association "
  "reproduces a 2024 finding that homologous recombination deficiency "
  "sensitizes tumors to an RBM39 degrader "
  "(https://doi.org/10.1038/s41698-024-00610-0). SLFN11 and topoisomerase "
  "inhibitor sensitivity, which I used as a positive control, is long "
  "established.")
B("Most directly relevant to your run of nulls: Lagziel, Lee, and Shlomi "
  "reported in 2019 that explaining cell-line-specific essentiality of "
  "metabolic genes is unusually hard, that expression of a metabolic gene is "
  "less indicative of its essentiality than for other genes, and that culture "
  "medium is an unaccounted confounder "
  "(https://doi.org/10.1186/s12915-019-0654-4). That is independent published "
  "support for the bounded null, and it also means a paper framed only as "
  "\"metabolic mRNA does not predict dependency\" has a seven-year-old "
  "precedent.")
P("I could not find a paper offering lineage adjustment as a stated, reusable "
  "audit of published transcript-level biomarker claims. Searches on lineage "
  "confounding, tissue-of-origin confounding, and cancer-type stratification in "
  "GDSC returned nothing of that kind. Absence of a search hit is weak evidence, "
  "and a proper search of the methods literature should be run before "
  "committing, but on what I can see this is the open ground.")

# ---------------------------------------------------------------- strategy 3
doc.add_heading("5. Strategy three: what explains rather than what predicts",
                level=1)
P("The variance decomposition returned a number for every one of 17,083 genes, "
  "as intended. Its headline is negative and quotable: for the median gene in "
  "the panel, no predictor class tested explains any out-of-fold variance in "
  "dependency at all. Among the 3,027 selectively essential genes, lineage "
  "explains a median of 1.2 percent and reaches 7.0 percent at the 90th "
  "percentile, and the gene's own expression and copy number each add about 1.5 "
  "percent at the 90th percentile over lineage. The per-gene table is deposited "
  "with the code.")
P("One caveat belongs in any paper built on this. The 23-term genotype block "
  "has a negative median increment because it is wide and most genes are "
  "governed by none of its terms. Reporting it as \"genotype explains nothing\" "
  "would be wrong. The correct statement is that genotype explains a great deal "
  "for specific matched pairs and nothing as a generic block, and the screen in "
  "section 4.3 is the right way to show that.")

# ---------------------------------------------------------------- strategy 4
doc.add_heading("6. Strategy four: the confounding as the contribution",
                level=1)
P("The test asks one question of a published transcript-level biomarker claim: "
  "once lineage is in the model, does the marker still add anything. It runs in "
  "five steps and ends in one of five verdicts.")
P("Step 1 reports the raw association, the Spearman correlation and the "
  "out-of-fold R-squared of a marker-only model, which is the quantity the "
  "original claim rests on. Step 2 fits lineage alone on the same models and "
  "folds. Step 3 adds the marker to lineage and reports the increment with a "
  "paired bootstrap interval over 10,000 resamples. Step 4 estimates the "
  "association inside each lineage with at least 15 models and takes the "
  "sample-size weighted mean. Step 5 reads off the verdict against a stated "
  "margin.")
P("The verdicts are: survives, where the lower bound of the increment exceeds "
  "0.01; lineage explained, where the raw association is significant in the "
  "claimed direction and the upper bound of the increment falls below 0.02; "
  "lineage masked, where the raw association shows nothing yet the increment is "
  "positive and the within-lineage estimate runs in the claimed direction; no "
  "association; and inconclusive, where the interval spans the margin.")
P("Applied to five claims:")

rows = [
    ["Survives", "SLFN11 / topotecan", "554", "-0.515", "0.156",
     "+0.213 [0.152, 0.271]"],
    ["Survives", "SLFN11 / SN-38", "710", "-0.435", "0.142",
     "+0.131 [0.087, 0.172]"],
    ["Lineage masked", "ERBB2 / lapatinib", "717", "+0.008", "0.132",
     "+0.033 [0.003, 0.062]"],
    ["Inconclusive", "MGMT / temozolomide", "717", "+0.156", "0.362",
     "+0.015 [-0.001, 0.031]"],
    ["Inconclusive", "GLS:GLUL / CB-839", "470", "-0.130", "-0.033",
     "+0.004 [-0.020, 0.028]"],
]
table(["Verdict", "Claim", "n", "Raw rho", "Lineage R2",
       "Increment [95% CI]"],
      rows, widths=[2.9, 3.4, 1.3, 1.8, 2.0, 4.6],
      merge_col0=[(1, 2), (4, 5)])

P("The ERBB2 and lapatinib row is the most interesting result in the pilot. "
  "Marginally, ERBB2 expression tells you nothing about lapatinib sensitivity "
  "across the panel, rho of +0.008 at p of 0.83. Within breast lines, the "
  "correlation is -0.473 at p of 0.0009, in the direction the drug's mechanism "
  "predicts. Lineage is not manufacturing a false association here. It is "
  "hiding a true one. A test that only looks for inflated claims would report "
  "this as nothing and be wrong, and a reviewer will see that immediately, "
  "which is why the masked class earns the method its keep.")
P("SLFN11 and topotecan is the positive control and it behaves: the increment "
  "is 0.213 and the within-lineage correlation holds in eleven separate "
  "lineages. A test that rejected everything would be worthless, so the control "
  "matters as much as the failures.")
P("The glutamine case, carried as the worked example, is subtler than \"lineage "
  "explained it.\" The raw association is in the claimed direction and "
  "significant at p of 0.005, but it explains 0.5 percent of the variance, and "
  "lineage explains less than nothing. CB-839 response in this panel is barely "
  "predictable by anything. The honest worked example is that the claim does "
  "not clear the margin and the lineage alternative does not either, which is a "
  "different and more useful lesson than a straightforward confound.")
P("The attrition numbers across the screens are the method's other headline: "
  "lineage adjustment removed 74 percent of the paralog hits and 91 percent of "
  "the genotype hits. One caveat must be stated in any paper. Residualizing on "
  "lineage removes variance and therefore power, so part of that attrition is "
  "power loss and not confounding. Separating the two needs a null calibration "
  "that I have not run.")

# ---------------------------------------------------------------- figure
doc.add_picture(f"{OUT}/out/{STAMP[:11]}1540_pilot_figure.png", width=Cm(16.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
cr = cap.add_run(
    "Figure 1. Piloted effect sizes against the registered null, and the "
    "lineage-adjustment test. (A) Absolute Cohen's d for the 60 shortlisted "
    "candidates after adjustment for lineage, growth rate and the target "
    "gene's own expression, against the registered Protocol B pathway-mRNA "
    "result. (B) Increment in out-of-fold R-squared when each claimed marker "
    "is added to lineage, with 95 percent bootstrap intervals and the two "
    "decision margins. All results are exploratory.")
cr.font.size = Pt(8.5)
cap.paragraph_format.space_after = Pt(12)

# ---------------------------------------------------------------- ranking
doc.add_heading("7. The candidate questions, ranked", level=1)
P("Ranked by piloted effect size and novelty together, since on this evidence "
  "novelty is the binding constraint. Journals are named as hybrid or "
  "subscription titles where the non-open-access route carries no author "
  "charge; the fee terms should be confirmed on the journal's own page at "
  "submission, because they change.")

rank_rows = [
    ["1", "The lineage-adjustment test as a reusable method",
     "Increment 0.213 on the positive control; 74 and 91 percent attrition "
     "across 20,747 and 427,075 tests",
     "No competing method paper found",
     "A stated procedure, with five verdict classes including a masked class "
     "the literature does not describe, that says whether a transcript-level "
     "biomarker claim survives adjustment for lineage and genotype",
     "Briefings in Bioinformatics; Bioinformatics; Molecular Cancer Research"],
    ["2", "Variance decomposition of gene dependency",
     "Lineage 1.2 percent median and 7.0 percent at the 90th percentile among "
     "selective genes; GLS at 6.8 percent",
     "Moderate. Lagziel 2019 is the nearest relative",
     "A landscape description: what share of dependency variance each data "
     "class explains, panel-wide and per gene, with the result that for the "
     "median gene nothing does",
     "BMC Bioinformatics; NAR Cancer; Briefings in Bioinformatics"],
    ["3", "Genotype-defined dependency screen, lineage-adjusted",
     "Median absolute d of 0.73 across 30 candidates; all 30 survive full "
     "adjustment",
     "Low on individual hits; the adjustment layer is new",
     "That most published genotype-dependency associations survive lineage "
     "adjustment while most raw screen hits do not",
     "Folds into rank 1 rather than standing alone"],
    ["4", "Paralog buffering screen",
     "Median absolute d of 0.51 across 30 candidates; all 30 survive full "
     "adjustment",
     "Low. Published three times since 2019",
     "Little that is new. Useful only as the worked dataset inside rank 1",
     "Not recommended as a separate paper"],
    ["5", "Collateral deletion of a passenger gene",
     "Two directional hits in 1,012 tests; the strongest is a published result",
     "None",
     "Nothing the panel can support",
     "Not recommended"],
]
table(["Rank", "Question", "Piloted effect", "Novelty", "What the paper claims",
       "Journal with no author fee"],
      rank_rows, widths=[1.1, 3.0, 3.4, 2.4, 3.6, 2.5])

doc.add_heading("7.1 Individual candidates, if you want a target paper instead",
                level=2)
P("These are the few shortlisted associations I could not match to a published "
  "report. All survive adjustment for lineage, growth rate, and the target "
  "gene's own expression, and all were retested with TP53 damaging status added "
  "as a covariate, because MDM2 and several others track p53 status.")

cand_rows = [
    ["BRCA1 damaging", "SRSF7", "24", "-0.43 [-0.61, -0.26]",
     "Thin group. Fits the BRCA-splicing theme of the 2024 RBM39 work"],
    ["BRCA2 damaging", "U2SURP", "40", "-0.20 [-0.31, -0.10]",
     "Same theme; RBM39 in the same cluster is already published"],
    ["CDKN2A damaging", "EFR3A", "130", "-0.20 [-0.30, -0.12]",
     "Largest group of the set; EFR3A is at 8q24 and not co-deleted with "
     "CDKN2A, so this is not a copy-number artifact"],
    ["SMAD4 damaging", "EFL1", "65", "-0.17 [-0.25, -0.09]",
     "Modest effect; EFL1 and SBDS ribosome maturation is a plausible "
     "mechanism to state"],
    ["RB1 damaging", "UBE2Q1", "80", "-0.21 [-0.28, -0.14]",
     "RB1 already has many published partners; this one is not among them"],
    ["CTNNB1 hotspot", "MDM2", "34", "-0.23 [-0.38, -0.08]",
     "Weakens from -0.39 to -0.23 once TP53 status is held constant, so it is "
     "partly the p53 wild-type confound. Treat with caution"],
]
table(["Driver", "Dependency", "n altered", "Adjusted difference [95% CI]",
       "Comment"],
      cand_rows, widths=[3.0, 2.3, 1.9, 4.2, 4.6],
      merge_col0=[(1, 2)])
P("None of these is strong enough on its own to carry a paper, and each would "
  "need a mechanism and a validation that you cannot run without a wet lab. "
  "They are better used as examples inside the method paper.")

# ---------------------------------------------------------------- limits
doc.add_heading("8. What I could not carry out, and why", level=1)
B("Collateral deletion at the scale the strategy assumes. Only 97 autosomal "
  "genes reach ten deeply deleted models in this panel, and most have no "
  "annotated family partner with dependency data. The question is sound and the "
  "data will not support it.")
B("Paralog annotation from a dedicated source. Ensembl Compara is the standard "
  "reference and this environment cannot reach Ensembl, so HGNC gene families "
  "stand in. Families are a coarser proxy than sequence-identity paralog pairs "
  "and families larger than eight members were dropped, so the screen is "
  "narrower than a published one would be.")
B("A clean separation of confounding from power loss in the attrition numbers. "
  "That needs a permutation null I did not run.")
B("Any validation beyond the data. Everything here is association in cell "
  "lines. The DepMap proteomics layer is still not on disk, and it would change "
  "nothing in these analyses.")
B("A proper systematic search of the methods literature for prior "
  "lineage-adjustment procedures. I ran targeted PubMed searches, not a "
  "systematic review, and the novelty claim in rank 1 rests on that.")

# ---------------------------------------------------------------- decision
doc.add_heading("9. The decision that is yours", level=1)
P("Both routes use the same pilot results. The difference is what Paper B "
  "becomes.")

opt_rows = [
    ["A. A second paper",
     "Paper B stays as registered and reports the bounded null on its own "
     "terms. The lineage-adjustment method becomes a separate methods paper "
     "built on the pilot.",
     "Two papers instead of one. The registered null stays publishable on its "
     "own terms, and the preregistration and the amendment record become an "
     "asset rather than a constraint.",
     "The null paper is the weaker of the two and competes with a 2019 "
     "precedent. The method paper needs its own registration or an explicit "
     "exploratory framing, and the pilot results cannot be reported as "
     "confirmatory. More total work, and the weaker paper goes out first."],
    ["B. Reshape Paper B",
     "Paper B becomes the method paper, with the registered glutamine null as "
     "its worked example and the registered analysis as its preregistered "
     "core.",
     "One stronger paper. The preregistration covers the worked example, which "
     "is rare in a methods paper and is exactly the kind of thing that gets a "
     "paper past a desk editor. The null stops being the result and becomes "
     "the demonstration.",
     "The registered protocol does not cover the method, so the method itself "
     "is exploratory and must say so. The registered title and hypotheses no "
     "longer describe the paper, which needs a dated amendment and a clear "
     "statement of what was registered and what was added. The amendment "
     "record on yqv85 is already long."],
]
table(["Route", "What it is", "What it gets you", "What it costs"],
      opt_rows, widths=[2.9, 4.2, 4.4, 4.5])

P("My recommendation, for what it is worth, is route B, on one ground: on this "
  "evidence the glutamine null is not a strong enough result to carry a paper "
  "against a 2019 precedent, while the lineage-adjustment test has a positive "
  "control that works, a masked case the literature does not describe, and a "
  "preregistered worked example that almost no methods paper can offer. That is "
  "a judgment about publishing strategy, and it is yours to make.", bold=False)

# ---------------------------------------------------------------- files
doc.add_heading("10. Files", level=1)
P("All under /mnt/project-files/protocol_b/newdesign. Code in code/, results in "
  "out/. Nothing in protocol_b/analysis/2026-12-23_0845_registered_run was read "
  "or written.")
file_rows = [
    ["code", "01_assemble.py", "Builds the model-level base from the pinned "
     "DepMap files, the Drive copy-number matrix and HGNC"],
    ["code", "02_variance.py", "Variance decomposition, panel-wide and per gene"],
    ["code", "03_screens.py", "The three screens, raw and lineage-adjusted"],
    ["code", "03b_collateral.py", "Collateral deletion rerun with sex "
     "chromosomes excluded"],
    ["code", "04_lineage_test.py", "The five-step lineage-adjustment test"],
    ["code", "05_shortlist.py", "Confirmation pass with full adjustment"],
    ["code", "06_figure.py", "Figure 1"],
    ["out", "variance_decomposition_per_gene.parquet", "17,083 genes by block"],
    ["out", "screen_A_paralog.parquet", "20,747 paralog contrasts"],
    ["out", "screen_B2_collateral_autosomal.parquet", "Collateral deletion, "
     "autosomal only"],
    ["out", "screen_C_genotype.parquet", "427,075 genotype contrasts"],
    ["out", "lineage_adjustment_test.json", "The five claims, all five steps"],
    ["out", "shortlist_confirmation.parquet", "60 candidates, fully adjusted"],
    ["out", "provenance_newdesign.json", "Byte sizes and SHA-256 of every input"],
]
table(["Folder", "File", "What it holds"], file_rows,
      widths=[2.0, 6.4, 7.6],
      merge_col0=[(1, 7), (8, 14)])

doc.save(f"{OUT}/{STAMP}_Paper_B_redesign_design_note.docx")
print("wrote", f"{OUT}/{STAMP}_Paper_B_redesign_design_note.docx")
