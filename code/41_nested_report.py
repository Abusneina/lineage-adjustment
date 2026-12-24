import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_Nested_interval.docx"
s_=json.load(open(f"{OUT}/nested_interval.json"))
d=pd.read_parquet(f"{OUT}/nested_interval.parquet")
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
t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("An interval that carries the fold draw as well"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Sensitivity analysis for the supplement. The scan's classifications are unchanged.")
r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("What was run",13,14)
P("The scan's interval resamples cell lines with the fold assignment held fixed, and Section 3.5 reports "
  "fold variability separately. This runs the fully nested version over all 482 pairs: within each of 500 "
  "bootstrap draws the fold assignment is redrawn, so a single interval carries both sources of variability. "
  "The classifications in Table 1 stay on the frozen fold assignment, as preregistered. Nothing here "
  "reclassifies a pair.")

H("Result")
P(f"Intervals widen modestly and uniformly. The median half width goes from "
  f"{s_['median_scan_half_width']:.4f} to {s_['median_nested_half_width']:.4f}, a median widening of "
  f"{s_['median_widening']:.2f}. Of the fifteen surviving pairs, fourteen still have a lower bound above the "
  "zero margin under the nested interval. One does not: linsitinib against IGF1R, whose lower bound moves "
  "from 0.0106 to 0.0067. Within the 157-claim family the count goes from twelve to eleven.")
P("That is the same pair the pooled fold-and-sampling interval moved earlier, so two different ways of "
  "carrying fold variability agree on which claim is the fragile one. Rucaparib against PARP1, which the "
  "pooled version also moved, holds here with a lower bound of 0.0170, so the two methods differ on that "
  "pair and neither should be reported as decisive on its own.")

H("How it should appear")
P("One supplementary table with the nested bounds beside the published ones, and one sentence in Section 3.5 "
  "saying that the fully nested interval widens the typical half width by about a fifth and leaves fourteen "
  "of the fifteen surviving pairs above the margin, with linsitinib against IGF1R the exception. The primary "
  "interval stays as preregistered.")
doc.save(PATH); print(PATH)
