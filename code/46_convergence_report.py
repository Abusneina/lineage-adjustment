import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_Convergence_table.docx"
df=pd.read_parquet(f"{OUT}/convergence.parquet")
doc=Document(); sec=doc.sections[0]
sec.orientation=WD_ORIENT.LANDSCAPE
sec.page_width,sec.page_height=Cm(29.7),Cm(21.0)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(sec,m,Cm(1.8))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(10.5)
st.paragraph_format.space_after=Pt(7); st.paragraph_format.line_spacing=1.1
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=12.5,sb=12):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC
def P(t): return doc.add_paragraph(t)

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Convergence of the five post hoc checks across the surviving pairs")
r.bold=True; r.font.size=Pt(14); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(9.5); r.italic=True

hdr=["Pair","Panel","Increment","Encoding levels","Nested interval","Dependency","Statistical checks passed","PRISM (separate panel)","Target annotation (provenance)"]
tb=doc.add_table(rows=0,cols=len(hdr)); tb.style="Table Grid"
c=tb.add_row().cells
for cell,v in zip(c,hdr):
    r=cell.paragraphs[0].add_run(v); r.bold=True; r.font.size=Pt(8.5)
    cell.paragraphs[0].paragraph_format.space_after=Pt(1)
for rr in df.itertuples():
    c=tb.add_row().cells
    vals=[rr.pair, rr.platform, f"{rr.increment:.3f}", rr.encoding, rr.nested,
          rr.dependency, f"{rr.passed} of {rr.testable}", rr.prism, rr.chembl]
    for cell,v in zip(c,vals):
        r=cell.paragraphs[0].add_run(str(v)); r.font.size=Pt(8.5)
        cell.paragraphs[0].paragraph_format.space_after=Pt(1)
cap=doc.add_paragraph()
r=cap.add_run("The count covers the three statistical checks only: the encoding curve, the nested interval and "
  "the dependency analysis. PRISM is reported beside them because it is a separate experiment whose control "
  "analysis shows it cannot adjudicate these claims, and the target annotation is a provenance check on what "
  "a compound hits, not a test of whether an association is lineage-independent. Not tested is distinct from "
  "a failure throughout: a pair reads not tested where PRISM could not match its compound, where fewer than "
  "300 models carry a dependency score, or where ChEMBL returns no mechanism record. The encoding column "
  "counts the six levels of the curve, run on a fresh fold draw, which gives twelve survivors at the "
  "published encoding rather than the frozen fifteen, so a difference of one level is inside that variation.")
r.font.size=Pt(8.5); r.italic=True

H("The checks are not independent")
P("The encoding curve, the nested interval and the dependency analysis all draw on the same panel and "
  "overlapping models, and the dependency scores carry the same lineage structure as the drug response. "
  "Convergence across them therefore means that a claim survives several ways of stressing one dataset, not "
  "that it has been replicated. The only separate experiment available, PRISM, cannot adjudicate, since "
  "lineage alone explains almost none of the variance in its readout. This limitation belongs in the "
  "discussion beside the table rather than in answer to a reviewer.")

H("What the table shows")
P("Five of the fifteen surviving pairs clear all three statistical checks: nutlin-3a against MDM2, ABT-737 "
  "against BCL2, venetoclax against BCL2, sapitinib against ERBB2 and AZD8931 against ERBB2. Sapitinib and "
  "AZD8931 are the same compound under two names, screened on two platforms, so those five pairs are four "
  "distinct compounds and three distinct targets.")
P("Four of the five have no failed check anywhere, including PRISM: nutlin-3a against MDM2, ABT-737 against "
  "BCL2 and the two ERBB2 pairs. ABT-737's PRISM result is inconclusive rather than negative. That is four "
  "pairs over three distinct compounds and three distinct targets. Venetoclax against BCL2 is the fifth; it "
  "clears all three statistical checks and fails only PRISM.")
P("That set, and not the count of fifteen, is what the paper should put forward as its positive result, "
  "stated in the abstract as pairs, distinct compounds and distinct targets together. Its targets are MDM2, "
  "BCL2 and ERBB2, and the annotation of each compound was confirmed separately.")

H("The PARP1 pattern")
P("The four PARP1 claims behave alike and unlike anything else in the table. Niraparib and talazoparib "
  "replicate in PRISM, which no other surviving pair does. All four fail dependency corroboration with flat "
  "increments. All four fall at the finer encoding levels, talazoparib and olaparib holding at one of six and "
  "rucaparib at none. No single check would have shown this. Taken together they question what the marker "
  "carries rather than whether the association is there, which matches PARP1 expression being the one "
  "claim-bearing target whose expression correlates positively with its own dependency score.")

H("Crizotinib against ALK")
P("This pair carries the largest increment in the table and clears one of the two statistical checks that "
  "reach it. It holds under the nested interval, it fails PRISM, it clears none of the six "
  "encoding levels, and the dependency check cannot test it because only 189 models carry both a dependency "
  "score and that compound's GDSC1 screen. The main text already carries its permutation null and its "
  "jackknife, and its target annotation is confirmed; this table is where a reader sees that the claim rests "
  "on 264 models and a lineage design that cannot be refined without losing it.")
doc.save(PATH); print(PATH)
