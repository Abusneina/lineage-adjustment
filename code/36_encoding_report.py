import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_Encoding_curve.docx"
s_=json.load(open(f"{OUT}/encoding_curve.json"))["levels"]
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
r=t.add_run("How the result depends on the lineage encoding"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("What was run",13,14)
P("Section 4.1 concedes that the lineage term is coarse and that the surviving count depends on the choice. "
  "Rather than defend one encoding, the test was rerun at six levels of granularity over all 482 pairs: the "
  "published Oncotree lineage, then Oncotree primary disease with groups below 50, 30, 15 and 5 models folded "
  "back into their lineage, then primary disease with no fold-back. Everything else is unchanged except the "
  "bootstrap, which is 1,000 draws rather than 2,000 for a run of this size, and the fold assignment, which "
  "is drawn afresh.")
order=["lineage","disease_fold50","disease_fold30","disease_fold15","disease_fold5","disease_nofold"]
names=["Oncotree lineage","Disease, fold below 50","Disease, fold below 30","Disease, fold below 15",
       "Disease, fold below 5","Disease, no fold-back"]
TBL([("Encoding","Median groups","Surviving pairs","Of the 157 family","Median increment",
      "Median half width","Median lineage R2")] +
    [(n, f"{s_[L]['median_groups']:.0f}", s_[L]["survivors_all"], s_[L]["survivors_family"],
      f"{s_[L]['median_increment']:+.4f}", f"{s_[L]['median_half_width']:.4f}",
      f"{s_[L]['median_lineage_r2']:.3f}") for n,L in zip(names,order)])

H("What the curve shows")
P("The count falls as the encoding gets finer, from 12 surviving pairs at the published encoding to 7 with no "
  "fold-back, and within the claim family from 10 to 5. The fall is not smooth. Folding below 50 gives 9 "
  "while folding below 30 gives 11, so granularity alone does not order the outcomes; which groups are folded "
  "matters as much as how many there are.")
P("Two quantities stay almost flat while the count moves. The median interval half width narrows slightly, "
  "from 0.0089 to 0.0078, so the finer encodings are not simply noisier. The median out-of-fold R-squared of "
  "the lineage-only model stays between 0.138 and 0.143 at every level, so the base model explains about as "
  "much however it is cut. What changes is how many pairs clear the margin once the design has spent its "
  "degrees of freedom.")

H("The claims that hold at every level")
P("Five pairs survive at all six encodings: ABT-737 against BCL2, venetoclax against BCL2, nutlin-3a against "
  "MDM2, and the two ERBB2 pairs that carry the same compound under two names, AZD8931 and sapitinib. That is "
  "five pairs over four distinct compounds and three targets. Two pairs, olaparib and talazoparib against "
  "PARP1, survive only at the published encoding. Three never survive in this rerun: crizotinib against ALK, "
  "linsitinib against IGF1R and rucaparib against PARP1.")

H("A caveat that has to travel with the curve")
P("The fold assignment is drawn afresh here, so the first point of the curve is 12 rather than the 15 of the "
  "frozen scan. The reproduction check already reported this: on a rerun with a new fold draw, 467 of the 482 "
  "classifications agree and the surviving count moves by one or two. Differences of that size along the "
  "curve, such as 12 against 11, are inside the run-to-run variation the paper reports in Section 3.5. The "
  "drop at the two finest levels, from 11 to 7, is larger than that variation. The curve supports the "
  "statement that the fine encodings cost claims; it does not support reading any single step as a result.")

H("How this should enter the paper")
P("As one supplementary figure and one supplementary table, with three sentences in Section 3.3 giving the "
  "range rather than one finer encoding. The sentence that now reports 5 of 12 under a single finer encoding "
  "should give the range across the curve and say that five pairs hold at every level, over four compounds. "
  "Section 4.1 then states that the dependence was measured rather than conceded.")
doc.add_picture("out/2026-12-24_1636_figureS6.png", width=Inches(6.3))
doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
cap=doc.add_paragraph()
r=cap.add_run("Figure S6. Left, pairs classified as surviving at six levels of lineage granularity, for all "
  "482 pairs and for the 157-claim family; the number above each point is the median count of design groups. "
  "Right, the fifteen pairs the frozen scan classified as surviving, filled where the pair survives at that "
  "encoding in this rerun.")
r.font.size=Pt(9); r.italic=True
doc.save(PATH); print(PATH)
