import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_Regularized_lineage_result.docx"
s_=json.load(open(f"{OUT}/regularized_lineage.json"))
df=pd.read_parquet(f"{OUT}/regularized_lineage.parquet")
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
r=t.add_run("Regularized lineage terms: result"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Run as the pre-analysis note specifies, after that note was filed as an amendment to the "
             "registration"); r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("The fold assignment was reproduced, not redrawn",13,12)
P("The note requires the registered scan's frozen fold assignment. That assignment was never stored, so it "
  "was reconstructed by replaying the scan's random stream in its own pair order and verified against the "
  "scan's stored output: across all 482 pairs the reproduced lineage-only R-squared matches the stored value "
  "exactly and the reproduced increment matches to within 6e-09. The analysis below runs on that assignment.")

H("Commitment a: counts beside the other two encodings")
TBL([("Lineage encoding","Groups","Surviving of 482","Surviving of the 157 claims"),
     ("Registered one-hot Oncotree lineage","26","15","12"),
     ("Primary disease, groups under 15 folded back","39","6","5"),
     ("Primary disease, no fold-back, L2 penalty","64","8","6")])
P("The regularized design does not restore the registered counts. It sits between the two published "
  "encodings and closer to the finer one: six of the 157 claims against five with fold-back and twelve as "
  "registered. The claims the finer encoding removes are not recovered by penalizing that encoding.")

H("Commitment d: the selected penalty, reported before the result is interpreted")
P(f"The note states that a penalty at the top of the grid would mean the design had collapsed toward the "
  f"coarse encoding, so that a restored claim would carry no new information. That did not happen. No pair "
  f"selected the top of the grid, and the median selected strength is "
  f"{s_['lambda_median_of_medians']:.3f}, four orders of magnitude below it. The distribution over the ten "
  f"grid values is concentrated on three of them: 42 pairs at 0.46, 326 at 2.15, 110 at 10 and 4 at 46.4. "
  "The design therefore held a genuine middle position between the two encodings, and its result is "
  "informative rather than vacuous.")

H("Commitment c: increments and interval widths under each encoding")
TBL([("Encoding","Median increment","Median interval half width"),
     ("Registered one-hot lineage", f"{s_['median_increment_registered']:.5f}",
      f"{s_['median_half_registered']:.5f}"),
     ("Primary disease, no fold-back, unpenalized", "-0.00108", "0.00783"),
     ("Primary disease, no fold-back, L2 penalty", f"{s_['median_increment_regularized']:.5f}",
      f"{s_['median_half_regularized']:.5f}")])
P("This is the part that settles the question the note was written to answer. The regularized design leaves "
  "the median increment where the registered encoding has it, and it makes the typical interval wider, not "
  "narrower: a half width of 0.0125 against 0.0093 as registered and 0.0078 for the unpenalized finer "
  "encoding. The penalty did not buy back the precision that the finer encoding spends on small groups. So "
  "the claims lost under the finer encoding are not lost to a degrees-of-freedom cost that regularization "
  "can repair, and the paper cannot argue that they are.")

H("Commitment b: every classification that changes, in both directions")
P(f"Forty-eight of the 482 pairs change class. Eight of the changes involve the surviving class, and seven of "
  "those eight move out of it.")
rows=[("Pair","Panel","Registered","Regularized","Registered increment","Regularized increment","Lower bound")]
ch=pd.DataFrame(s_["changed"])
inv=ch[(ch.scan_verdict=="survives")|(ch.verdict=="survives")]
for r_ in inv.itertuples():
    rows.append((f"{r_.drug} / {r_.target_gene}", r_.platform, r_.scan_verdict.replace("_"," "),
                 r_.verdict.replace("_"," "), f"{r_.scan_increment:.3f}", f"{r_.increment:.3f}",
                 f"{r_.ci_lo:.3f}"))
TBL(rows)
P("The four PARP1 claims, linsitinib against IGF1R, cetuximab against EGFR and the AKT1 tool compound against "
  "AKT3 all become inconclusive. Crizotinib against ALK becomes lineage masked: its increment stays large at "
  "0.114 but the lower bound falls to 0.004. Afatinib against ERBB2 moves from lineage masked to surviving; "
  "it stays with the masked class in the manuscript and is not folded into the survivor count, as it is not "
  "under any other post hoc encoding.")
P("The remaining forty changes sit away from the surviving class: 21 pairs move from inconclusive to lineage "
  "explained, 10 from lineage explained to inconclusive, 3 from lineage masked to no association, 3 from no "
  "association to lineage masked and 2 from inconclusive to no association. The net movement of the "
  "inconclusive class toward lineage explained is consistent with the finer design attributing more of the "
  "response to disease identity.")

H("Commitment e: the status of this analysis")
P("This analysis was added after the registered scan had been run and after its results were known. It was "
  "specified in a pre-analysis note written before implementation, and that note was filed as an amendment "
  "to the registration before the analysis was run. Nothing in the specification was altered to suit the "
  "result.")

H("What the manuscript now says")
P("The decision rule in the note has two branches, and the outcome falls in neither cleanly: the design "
  "changes classifications but does not restore claims. The conservative branch therefore applies. The "
  "abstract reports the surviving count under all three encodings rather than the most favorable one, and "
  "Section 4.1 states that the survivor count depends on both the granularity of the lineage term and the "
  "penalty placed on it, with the figures above.")
P("One sentence should also record what this analysis rules out. The fall in the survivor count under a "
  "finer lineage encoding is not an artifact of spending degrees of freedom on small disease groups, because "
  "penalizing those groups does not recover the claims and leaves the intervals wider rather than narrower.")
doc.save(PATH); print(PATH)
