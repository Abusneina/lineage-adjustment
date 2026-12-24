"""Builds the submission checklist that goes with the package."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_LINE_SPACING

import os
ROOT = "/mnt/project-files/paperb/build"
STAMP = os.environ.get("STAMP", "2026-12-24_1415")

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.0)
sec.left_margin = sec.right_margin = Cm(2.2)
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)


def P(text="", size=11, bold=False, space=6, style=None):
    p = doc.add_paragraph(style=style)
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.font.size = Pt(size)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.space_after = Pt(space)
    return p


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            rr = cells[i].paragraphs[0].add_run(v)
            rr.font.size = Pt(9.5)
            cells[i].paragraphs[0].paragraph_format.line_spacing_rule = \
                WD_LINE_SPACING.SINGLE
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    return t


P("Submission package: lineage adjustment method paper", bold=True, size=14,
  space=4)
P("Target journal: Bioinformatics (Oxford University Press), Original Paper, "
  "Gene expression section. Revised 24 December 2026, after the critiques "
  "you pasted were checked against the result tables.", size=10, space=14)

P("1. What is in the package", bold=True, size=12, space=6)
P("The record of the review points is delivered beside the package, not "
  "inside it, since it is for your file and not for the journal.", size=10,
  space=8)
table(["File", "What it is"],
      [[f"{STAMP}_Lineage_adjustment_manuscript.docx",
        "The manuscript. 4,998 words of text, 2 tables, 2 figures, 15 "
        "references. The abstract carries the five headings the journal "
        "requires."],
       [f"{STAMP}_Supplementary_data.docx",
        "Supplementary Note 1 with the four robustness analyses, "
        "Supplementary Table S1 with the threshold sensitivity, "
        "Supplementary Note 2 with the post hoc analyses and their four "
        "tables, and five supplementary figures."],
       [f"{STAMP}_Cover_letter_Bioinformatics.docx",
        "One page, signed. A cover letter is compulsory at this journal and "
        "a submission without one can be rejected without review."],
       ["figures/figure1.png, figures/figure2.png",
        "300 dpi, no titles inside the image."],
       ["release/", "The code and result release, ready to push to GitHub. "
        "README, MIT license, 20 scripts, 27 result tables."]],
      widths=[6.2, 10.4])

P("2. Length against the journal's limit", bold=True, size=12, space=6)
P("Bioinformatics allows an Original Paper up to 7 pages, about 5,000 words "
  "excluding figures, and recommends an abstract of 150 words. This revision "
  "added the material the review asked for and cut elsewhere to compensate: "
  "the robustness section moved to Supplementary Note 1 and the threshold "
  "tables to Supplementary Table S1. The text now runs 4,998 words, and the "
  "abstract 146 words across the Motivation and Results headings, with 32 "
  "more in the three address lines the journal's format requires. If the "
  "editor's desk check is strict, the worked example in Section 3.6 is the "
  "next candidate to cut, since the registered study is published "
  "separately.", space=8)

P("3. Four steps that are yours before you submit", bold=True, size=12,
  space=6)
table(["Step", "Why it matters", "What to do"],
      [["Push the code to GitHub",
        "The journal requires the software at a stable public URL, free to "
        "non-commercial users without asking permission.",
        "Create the repository Abusneina/lineage-adjustment and push the "
        "contents of release/. The manuscript already cites that address."],
       ["Mint a Zenodo DOI",
        "The journal requires the software archived in a repository such as "
        "Zenodo, with that URL in the abstract.",
        "Link Zenodo to the GitHub repository, cut a release, then replace "
        "the two placeholders reading [to be inserted on deposit] in the "
        "abstract and in the data availability statement."],
       ["Apply for the fee waiver",
        "Bioinformatics is fully open access and charges an article "
        "processing fee. Waivers are granted to scientists in low and middle "
        "income countries, but only on application, and the application has "
        "to be in before a decision on acceptance.",
        "Apply through Oxford's Low and Middle Income Countries Initiative "
        "when you submit, not after. Libya sits in Research4Life Group B, so "
        "confirm with the publisher whether that means a full waiver or a "
        "partial discount before you commit to this journal."],
       ["Check the two declarations I drafted",
        "They are statements about you, so they are yours to word.",
        "The cover letter states that an AI assistant was used for code and "
        "drafting under your direction, and discloses the glutaminase "
        "manuscript under review at Medical Oncology as related work. Change "
        "either sentence if it does not match how you want it put."]],
      widths=[3.6, 6.0, 7.0])

P("4. What the paper claims", bold=True, size=12, space=6)
P("A five-step test says whether a transcript-level biomarker claim survives "
  "adjustment for tissue lineage, and returns one of five classifications. "
  "Applied to 482 drug and target-gene pairs in the Genomics of Drug "
  "Sensitivity in Cancer panel, it finds that of the 157 claims with marginal "
  "support in the claimed direction, 85 are explained by lineage, 12 retain "
  "predictive value beyond it, and 60 are inconclusive. Fifteen of the 482 "
  "pairs are classified as surviving, the three outside the 157 being pairs "
  "with no marginal support in the claimed direction. The attrition is not "
  "the price of a stricter test: effect shrinkage accounts for 103 to 109 "
  "percent of the drop in the test statistic, standard errors contract rather "
  "than inflate, and under a permutation null the adjusted test loses at most "
  "5 percent of power. A fifth classification covers the opposite case, where "
  "lineage hides an association, and three such cases hold across 60 fold "
  "assignments.", space=8)

P("5. One thing the paper does not claim", bold=True, size=12, space=6)
P("The registered glutaminase study is the worked example, and it is "
  "presented as a bounded null. Across 690 drugs in the same panel the "
  "metabolite block clears a 10 percent false discovery rate for 69 of them, "
  "and BPTES, the only glutaminase inhibitor there, sits at the 47th "
  "percentile of that distribution. The compound-specific positive seen for "
  "CB-839 in the PRISM panel therefore reads against a block that already "
  "predicts about a tenth of an unrelated panel, and the manuscript does not "
  "present it as a surviving positive.", space=8)

P("6. What the 24 December review changed", bold=True, size=12, space=6)
table(["Point raised", "What the result tables showed, and what changed"],
      [["The abstract says 12 survivors, Section 3.6 says 15.",
        "Both counts are in the frozen table and describe different "
        "denominators: 15 of the 482 pairs are classified as surviving, 12 of "
        "them inside the 157-claim family. Every count in the paper now names "
        "its denominator."],
       ["Crizotinib and ALK is listed both as a survivor and as the clearest "
        "masked case.",
        "The scan classifies it as surviving, because its lower bound is "
        "0.017 and that condition is evaluated first, and it meets the masked "
        "condition as well. Table 1 now states the precedence, and the paper "
        "reports the pair as masked in substance."],
       ["SLFN11 cannot sit in a scan of drugs against their own targets.",
        "Correct: it is not among the 482 pairs, and was tested separately "
        "against topotecan and SN-38. It is now reported as a separate "
        "named-claim analysis, outside the 482-pair denominator."],
       ["ABT-737 and navitoclax are not BCL2-selective.",
        "Correct. The internal control is now described as recovering "
        "compounds that engage BCL2 at high affinity, with only venetoclax "
        "called BCL2-selective."],
       ["No multiple-testing control across the 482 tests.",
        "Added: Benjamini-Hochberg across all 482 marginal tests leaves every "
        "one of the 157 claims below a 5 percent false discovery rate, the "
        "largest q being 0.021. Nothing in the counts changes."],
       ["The margins are conventions and the equivalence rule is one-sided.",
        "Added: Supplementary Table S1 reports counts over a five-fold range "
        "of the margins and four marginal thresholds, and the two-sided "
        "equivalence form is reported in the text, which moves 2 of the 85 "
        "lineage-explained claims to inconclusive."],
       ["The permutation nulls are claimed for all masked cases.",
        "The frozen run covered the four pairs the scan classified as "
        "masked. Both nulls have since been run post hoc for crizotinib "
        "against ALK and dacomitinib against ERBB2, at 400 draws each: the "
        "masked classification arose in none of them and each increment "
        "exceeded every draw of the stricter null. Section 2.6 says which "
        "pairs the frozen run covered and Section 3.3 reports the rest as "
        "post hoc."],
       ["The dependency screens of Section 3.2 have no Methods.",
        "Added as Section 2.4: data, grouping rule, contrast, Welch test and "
        "Benjamini-Hochberg control."],
       ["The marginal-threshold table did not add up.",
        "It recounted labels that had been assigned with the threshold at "
        "0.01, so the 0.05 row listed 189 claims whose classes summed to 157. "
        "The rule is now reapplied at each threshold and every row sums to "
        "its own total; the surviving count is 12 at every threshold from "
        "0.05 to 0.001."],
       ["Confounded and genuine overstate what the test establishes.",
        "The estimand is now stated as incremental out-of-fold predictive "
        "value over a specified lineage encoding, in the abstract, Section "
        "2.2, the Discussion and the Limitations, and on your decision of 24 "
        "December the title now reads lineage-independent in place of "
        "genuine."]],
      widths=[5.4, 11.2])

P("7. What the robustness analyses added", bold=True, size=12, space=6)
table(["Objection a reviewer could raise", "What the analysis returned"],
      [["The test was only run on drug-target expression pairs, which is a "
        "narrow and almost tautological class.",
        "Run on five standard cytotoxics against the 1,000 most variable "
        "transcripts, 5,000 pairs, attrition is 99.6 percent. Higher than "
        "the 92 percent among target-expression claims, not lower."],
       ["Principal components would capture confounding better than a "
        "discrete lineage label.",
        "Components keep 5 to 10 of the 15 survivors where lineage keeps 13, "
        "and on a signal planted orthogonal to lineage, which no correct "
        "adjustment should touch, they recover only 76 to 84 percent. They "
        "adjust too much."],
       ["The masked claims rest on small within-lineage samples and could be "
        "driven by one outlier tissue.",
        "Dropping each lineage in turn, 83 drops in all, leaves every "
        "increment positive. Breast matters most for the ERBB2 pairs but "
        "does not carry them. The bootstrap lower bound is less steady: it "
        "stays above zero in 15 of 16 drops for afatinib, fewer for the "
        "others, and the manuscript says so."],
       ["Oncotree lineage is too coarse; a finer molecular subtype would "
        "absorb the signal.",
        "Partly true, and the paper now says so. DepMap has no PAM50 call, "
        "so the breast split uses its own receptor-status annotation: the "
        "ERBB2 correlation sits in the HER2-positive group and ERBB2 still "
        "adds over receptor status, though 45 models per panel leave those "
        "intervals spanning zero. A post hoc encoding by Oncotree primary "
        "disease, run on all 482 pairs, raises the median number of groups "
        "from 26 to 51, halves the increment on the surviving pairs and "
        "keeps 6 of the 15, with crizotinib against ALK absorbed "
        "altogether. Both are reported, and the limitations state that the "
        "surviving count is specific to the encoding."],
       ["The intervals hold the fold assignment fixed, so they understate "
        "the uncertainty.",
        "A post hoc interval pooling 15 fold assignments with 600 "
        "bootstrap draws in each widens the median half width of the 157 "
        "claims from 0.0129 to 0.0139 and moves 5 of them, 2 out of the "
        "surviving class. Reported in Section 3.3 and in the "
        "limitations."]],
      widths=[6.0, 10.6])

out = f"{ROOT}/{STAMP}_Submission_checklist.docx"
doc.save(out)
print("wrote", out)
