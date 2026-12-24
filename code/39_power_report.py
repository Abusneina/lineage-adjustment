import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_Inconclusive_class_power.docx"
s_=json.load(open(f"{OUT}/inconclusive_power.json"))
inc=pd.read_parquet(f"{OUT}/inconclusive_power.parquet")
doc=Document(); sec=doc.sections[0]
sec.page_width,sec.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(sec,m,Cm(2.0))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=13,sb=14):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC
def P(t): return doc.add_paragraph(t)
def TBL(rows):
    tb=doc.add_table(rows=0,cols=len(rows[0])); tb.style="Table Grid"
    for i,row in enumerate(rows):
        c=tb.add_row().cells
        for cell,v in zip(c,row):
            r=cell.paragraphs[0].add_run(str(v)); r.font.size=Pt(9); r.bold=(i==0)
            cell.paragraphs[0].paragraph_format.space_after=Pt(1)

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("What the inconclusive class would need"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("The class holds two different situations",13,14)
P("Sixty claims in the family are classified as inconclusive, and the paper says only that they are "
  "unresolved rather than refuted. They are not all unresolved in the same way. In 43 of the 60 the increment "
  "sits above the zero margin and the interval is too wide to exclude it, so the pair is underpowered. In the "
  "other 17 the increment itself is at or below the margin, so more data would settle the pair as having no "
  "increment rather than one. Across all 482 pairs the split is 46 and 17.")

H("How much more data the underpowered pairs would need")
P("For each underpowered pair, the model count at which the interval would exclude the margin was computed "
  "by scaling the interval half width as the inverse square root of the sample size, holding the increment at "
  "its observed value. The pairs now carry a median of 676 models. The median requirement is about 3,570.")
TBL([("Models that would be needed","Pairs"),
     ("1,000 or fewer", s_["needed_under_1000"]),
     ("2,000 or fewer", s_["needed_under_2000"]),
     ("More than 5,000", s_["needed_over_5000"])])
P("The whole panel holds 975 models with a fitted dose response, so the median requirement of about 3,570 "
  "sits well beyond this resource. Four pairs would resolve at or below a thousand models: the EPHB4 tool "
  "compound against EPHB4 at about 690, quizartinib against FLT3 at about 900, ARRY-520 against KIF11 at "
  "about 910, and AZD8931 against EGFR at about 960. Sapitinib against EGFR follows at about 1,030, and "
  "since sapitinib and AZD8931 are the same compound, those two entries are one claim measured on two "
  "platforms, so the four pairs amount to three distinct claims. Two of them rest on compounds that carry no "
  "structure identifier. Those are the ones worth a targeted follow-up. At the other end several would need "
  "tens of thousands of models, and two more than a hundred thousand.")

H("The estimate is optimistic")
P("The inverse square root scaling was checked rather than assumed. Twenty-four pairs were refitted on a "
  "random half of their models, and the interval half width grew by a median factor of 1.59 where exact "
  "inverse square root scaling predicts 1.41. The intervals therefore widen faster than the rule assumes, so "
  "the model counts above are lower bounds on what would actually be required.")

H("What this gives the paper")
P("Section 3.1 can split the inconclusive class in one sentence rather than leaving it as a single label, and "
  "Section 4.1 can state what resolution would cost. The honest version is that the class is not a queue of "
  "claims waiting for slightly more data: for most of its members, the sample size that would settle them is "
  "several times the size of the panel, and for seventeen of the sixty the point estimate already sits below "
  "the margin. That is a statement about what a cell line panel of this size can and cannot decide, which is "
  "the paper's subject.")
doc.save(PATH); print(PATH)
