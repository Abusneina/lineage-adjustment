import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{OUT}/{STAMP}_PRISM_replication_rule.docx"
doc=Document(); s=doc.sections[0]
s.page_width,s.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(s,m,Cm(2.5))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=13,sb=14):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC; return p
def P(t): return doc.add_paragraph(t)
def N(i,t):
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(0.8); p.paragraph_format.space_after=Pt(4)
    p.add_run(i+" ").bold=True; p.add_run(t); return p

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Replication rule for the PRISM Repurposing test"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Written before any PRISM response value was read"); r.font.size=Pt(11); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("Status of this file",13,16)
P("This rule is fixed before the PRISM matrix is opened. At the time of writing, the only facts in hand about "
  "the PRISM subset are its shape and its join report, supplied by the channel that prepared it: 279 compounds "
  "by 541 shared models, 9 of the 15 surviving pairs' compounds matched. No response value, no correlation and "
  "no increment has been read.")

H("What is tested")
P("Each pair classified as surviving in the frozen scan, where the compound matched a PRISM compound and the "
  "pair clears the model floor below. The test is the same procedure as the scan, run on the PRISM response in "
  "place of the GDSC response.")

H("The procedure, unchanged from the scan")
N("1.","Five-fold cross-validation on the frozen fold assignment rule, pooled out-of-fold R-squared, a one-hot "
  "Oncotree lineage design, numerical ridge 1e-6, 2000 paired bootstrap draws, seed 20261224.")
N("2.","The increment is the gain in pooled out-of-fold R-squared from adding the target gene's expression to "
  "the lineage-only model, as in the scan.")
N("3.","Model floor: at least 100 models with both an expression value and a PRISM response for that compound. "
  "The scan's floor is 150; PRISM shares 541 models with the panel, so a lower floor is set in advance rather "
  "than chosen after seeing which pairs clear it. Pairs below 100 are reported as not tested.")

H("What counts as replicated")
N("Replicated.","The lower bound of the increment's interval lies above the zero margin of 0.01, the same "
  "condition the scan uses to classify a pair as surviving.")
N("Not replicated.","The upper bound of the interval lies below the equivalence margin of 0.02. The second "
  "panel then supports no increment beyond lineage for that pair.")
N("Inconclusive in PRISM.","The interval spans the margin. The second panel neither supports nor removes the "
  "claim.")
N("Not tested.","The compound did not match a PRISM compound, or the pair falls below the model floor, or the "
  "response column is empty for too many shared models. This is not evidence in either direction and is "
  "reported as a gap, not as a failure.")

H("What is not required")
P("Numerical agreement between the two increments is not required and is not expected. PRISM measures pooled "
  "viability as a single-dose log fold change over about five days; GDSC measures a fitted dose response "
  "summarized as a half-maximal concentration. Two readouts of different quantities on different scales give "
  "different effect sizes for the same underlying association. The increment pair is reported for every tested "
  "claim, and a difference in magnitude is described as a difference between assays unless the PRISM interval "
  "excludes an increment altogether.")

H("Direction")
P("In both panels a lower value means a more sensitive model, so the sign convention of the marginal "
  "association carries over without inversion. The increment itself is a gain in explained variance and "
  "carries no sign. Where the marginal association in PRISM runs opposite to the claimed direction, that is "
  "reported beside the increment.")

H("Compound identity")
P("The join supplied by the preparing channel matched 259 compounds by name and 20 by synonym, dropping 24 as "
  "ambiguous. A name match is not an identity check. Before any surviving pair is tested, its matched PRISM "
  "compound is checked against ChEMBL, and the pair is dropped from the replication set if the two are not the "
  "same chemical entity. Dropped pairs are reported as not tested, with the reason.")

H("Reporting commitment")
P("Every tested pair is reported with its shared model count, both increments with their intervals, and its "
  "outcome under the four categories above. The six surviving compounds that PRISM does not cover are named, "
  "so that the reader sees which claims the second panel leaves unanswered. The outcome is reported whichever "
  "way it falls, including the case where a claim the manuscript reports as surviving is not replicated.")
doc.save(PATH); print(PATH)
