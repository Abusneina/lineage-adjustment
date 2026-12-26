"""Builds the submission checklist that goes with the package."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_LINE_SPACING

import os
ROOT = "/mnt/project-files/paperb/build"
STAMP = os.environ.get("STAMP", "2026-12-24_1415")

# Counts are measured from the built files, never typed in, so they cannot go
# stale when the text is rebuilt. Words are counted as a word processor counts
# them, by whitespace.
def _measure():
    from docx import Document as _D
    m = _D(f"{ROOT}/{STAMP}_Lineage_adjustment_manuscript.docx")
    abstract, on, body, inbody, refs, inrefs = [], False, 0, False, 0, False
    for q in m.paragraphs:
        t = q.text.strip()
        h = q.style.name
        if h == "Heading 1" and t == "Abstract":
            on = True
            continue
        if h == "Heading 1" and on:
            on = False
        if on and t and not t.startswith("Keywords:"):
            abstract.append(t)
        if h == "Heading 1" and t == "1 Introduction":
            inbody = True
        if h == "Heading 1" and t == "Data availability":
            inbody = False
        if h == "Heading 1" and t == "References":
            inrefs = True
            continue
        if inbody and t:
            body += len(t.split())
        if inrefs and t:
            refs += 1
    figs = sum(1 for q in m.paragraphs
               if q.text.strip().startswith("Figure ")
               and q.text.strip()[7:8].isdigit())
    sup = _D(f"{ROOT}/{STAMP}_Supplementary_data.docx")
    sup_figs = sum(1 for q in sup.paragraphs
                   if q.text.strip().startswith("Figure S"))
    return dict(abstract=len(" ".join(abstract).split()), body=body, refs=refs,
                tables=len(m.tables), figs=figs,
                sup_tables=len(sup.tables), sup_figs=sup_figs)


N = _measure()
print("measured from the built files:", N)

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


P("Submission package: BCL2, ERBB2 and MDM2 expression and drug response", bold=True, size=14,
  space=4)
P("Target journal: Gene Reports (Elsevier), research paper, submitted on "
  "the subscription option, which has no publication fee.", size=10,
  space=14)

P("1. What is in the package", bold=True, size=12, space=6)
table(["File", "What it is"],
      [[f"{STAMP}_Lineage_adjustment_manuscript.docx",
        f"The manuscript. {N['body']:,} words of text including captions, "
        f"{N['tables']} tables, {N['figs']} figures, {N['refs']} references. "
        f"The abstract is one unstructured paragraph of {N['abstract']} "
        f"words, inside the journal's 250-word cap."],
       [f"{STAMP}_Supplementary_data.docx",
        f"Supplementary Note 1 with the post hoc analyses of Section 3.3, "
        f"Supplementary Note 2 with the four robustness analyses and "
        f"Supplementary Table S5 on threshold sensitivity, Supplementary "
        f"Note 3 with the post hoc checks of Section 3.8, "
        f"{N['sup_tables']} tables in all and {N['sup_figs']} supplementary "
        f"figures."],
       [f"{STAMP}_Gene_Reports_highlights.docx",
        "Five highlights, each inside the journal's 85-character limit, to "
        "be uploaded as a separate file."],
       [f"{STAMP}_Cover_letter_Gene_Reports.docx",
        "One page, signed. A cover letter is compulsory at this journal and "
        "a submission without one can be rejected without review."],
       ["figures/figure1.png, figures/figure2.png, figures/figure3.png",
        "300 dpi, no titles inside the image. The supplementary figures are "
        "in the same folder."],
       ["release/", "Code and results staged as release v1.1.0, which is not "
        "yet public. The script that builds the cover letter is left out, "
        "since it contains your telephone number and signature."]],
      widths=[6.2, 10.4])

P("2. Length against the journal's limit", bold=True, size=12, space=6)
P(f"Gene Reports sets no word limit on a research paper and caps the "
  f"abstract at 250 words; this abstract has {N['abstract']}. References may "
  "stay in their present style, since the journal applies its own at the "
  "proof stage.", space=8)

P("3. Steps that are yours before you submit", bold=True, size=12,
  space=6)
table(["Step", "What to do"],
      [["Name the AI tool",
        "The publisher asks for the name of the AI tool in the declaration "
        "at the end of the manuscript. It now reads \"An AI assistant\"; "
        "replace that with the name and version you want to disclose, and "
        "check that the sentence in the cover letter agrees."],
       ["Release v1.1.0",
        "The data availability statement says that the figure and document "
        "scripts of this version are to be deposited as release v1.1.0. It "
        "needs your yes before it is published."],
       ["Cover letter date", "Change it to the day you submit."],
       ["Subscription option",
        "When the system asks how the article should be published, choose "
        "subscription and decline open access. That route has no fee."],
       ["Related manuscript",
        "The cover letter discloses the glutaminase manuscript under review "
        "at Medical Oncology. Confirm that this is still its status."]],
      widths=[4.2, 12.4])

out = f"{ROOT}/{STAMP}_Submission_checklist.docx"
doc.save(out)
print("wrote", out)
