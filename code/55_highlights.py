"""Builds the Gene Reports highlights file (3 to 5 bullets, 85 characters each)."""
import os
from docx import Document
from docx.shared import Pt, Cm

STAMP = os.environ.get("STAMP", "2026-12-24_2015")
ROOT = "/mnt/project-files/paperb/build"

BULLETS = [
    "BCL2, ERBB2 and MDM2 expression predicts drug response beyond lineage",
    "Tissue lineage alone can account for a gene-expression biomarker claim",
    "Of 157 claims with marginal support, 85 are explained by lineage",
    "CRISPR knockout screens corroborate 8 of the 14 testable surviving pairs",
    "Lineage conceals an association of ERBB2 expression with afatinib response",
]

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(2.5))
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11)

h = doc.add_paragraph()
r = h.add_run("Highlights")
r.bold = True
r.font.size = Pt(13)

for b in BULLETS:
    n = len(b)
    assert n <= 85, f"{n} characters: {b}"
    print(f"  {n:>2} characters: {b}")
    doc.add_paragraph(b, style="List Bullet")

out = f"{ROOT}/{STAMP}_Gene_Reports_highlights.docx"
doc.save(out)
print("wrote", out)
