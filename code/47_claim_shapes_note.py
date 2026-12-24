import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
DELIV="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{DELIV}/{STAMP}_Claim_shapes_plan.docx"
doc=Document(); sec=doc.sections[0]
sec.page_width,sec.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(sec,m,Cm(2.5))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=13,sb=14):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC
def P(t): return doc.add_paragraph(t)
def N(i,t):
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(0.8); p.paragraph_format.space_after=Pt(4)
    p.add_run(i+" ").bold=True; p.add_run(t)

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Plan for the copy number and mutation claim shapes"); r.bold=True; r.font.size=Pt(15)
r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Written before either dataset was opened"); r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("What is being asked",13,14)
P("The scan tests one claim shape: a target's expression predicting response to a drug that hits it. A "
  "reviewer can reasonably ask whether the lineage-adjustment result is a property of expression markers or "
  "of marker-response claims generally. Two further shapes answer that: the target's copy number, and the "
  "target's mutation status.")

H("Kept separate from the expression scan")
P("Each shape is classified in its own right and reported with its own denominator. The 482 pairs are an "
  "expression denominator and the preregistration covers expression, so a copy number pair and an expression "
  "pair are not added into one count of claims, and no classification in Table 1 changes. The comparison the "
  "paper draws is between the proportions each shape yields, not between pooled totals.")

H("What each shape can be confounded by that expression cannot")
P("Lineage is not the only structure in these two, and the lineage adjustment does not reach the rest of it. "
  "Saying so is part of the result, since a shape that looks more robust may only be carrying a confounder "
  "the test does not model.")
N("Copy number.","A gene's copy number is shared with its neighbors along the whole chromosome arm, so an "
  "association attributed to one gene can belong to any gene on that arm, or to arm-level aneuploidy itself. "
  "Whole-genome doubling and overall ploidy shift the segment calls for every gene at once. Copy number "
  "also drives expression, so a copy number marker for a target is partly the expression marker already "
  "tested, which makes agreement between the two shapes expected rather than confirmatory.")
N("Mutation.","Mutation status is binary and usually rare, so a handful of mutant lines can carry an "
  "association on their own. A frequently mutated gene is mutated disproportionately in hypermutated lines, "
  "so total mutational burden, mismatch repair deficiency and POLE status act on every gene's call at once. "
  "Mutation frequency varies strongly by lineage in a way the one-hot design absorbs only in part, since it "
  "models the mean response per lineage rather than the mutation rate. Pooling hotspot and loss-of-function "
  "variants into one indicator mixes two different effects on the protein.")

H("The analysis")
N("a.","Same procedure, same constants. Five-fold cross-validation on a one-hot Oncotree lineage design, "
  "pooled out-of-fold R-squared, paired percentile bootstrap, seed 20261224, zero margin 0.01, equivalence "
  "margin 0.02, the five classifications evaluated in the preregistered order.")
N("b.","Copy number marker. The target's gene-level relative copy number, standardized, in place of "
  "expression. Arm-level aneuploidy and ploidy are not adjusted for; they are named as an unadjusted "
  "confounder in the text.")
N("c.","Mutation marker. A binary indicator per model for the target gene, reported separately for any "
  "damaging variant and for hotspot variants where the annotation supports the split. A pair is tested only "
  "where at least 15 models carry the variant and at least 15 do not, mirroring the stratum floor used in "
  "the scan, and pairs below that are reported as not tested with their positive count.")
N("d.","Model floor. The same requirement as the scan for the number of models carrying both the marker and "
  "a response value, with the count reported per shape.")
N("e.","Reporting. The proportion of pairs in each class is given per shape, beside the expression scan's "
  "proportions, with the number of pairs each shape could test. If a shape yields a higher surviving "
  "proportion, the confounders above are given in the same paragraph as the number, not in a later caveat.")

H("What a result would and would not license")
P("A similar proportion across shapes would say that the lineage-adjustment result is a property of "
  "marker-response claims in this panel rather than of expression markers alone. A different proportion "
  "would not by itself say which shape is more reliable, because the three shapes differ in how much "
  "structure beyond lineage they carry, and only the expression shape is preregistered here.")
doc.save(PATH); print(PATH)
