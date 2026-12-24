import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_PRISM_replication_and_controls.docx"
pw=json.load(open(f"{OUT}/prism_power.json")); rp=json.load(open(f"{OUT}/prism_replication.json"))
doc=Document(); s=doc.sections[0]
s.page_width,s.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(s,m,Cm(2.0))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=13,sb=14):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC; return p
def P(t): return doc.add_paragraph(t)
def TBL(rows,widths=None):
    tb=doc.add_table(rows=0,cols=len(rows[0])); tb.style="Table Grid"
    for i,row in enumerate(rows):
        cells=tb.add_row().cells
        for c,v in zip(cells,row):
            r=c.paragraphs[0].add_run(str(v)); r.font.size=Pt(9); r.bold=(i==0)
            c.paragraphs[0].paragraph_format.space_after=Pt(1)
    return tb

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("PRISM replication, with the controls that say what it means"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Supersedes the result note of 16:20 the same day, whose reading of the failures was not yet supported")
r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("The question the controls had to settle",13,14)
P("The replication failed for most claims and the two panels' increments were uncorrelated. Read on its own, "
  "that is as consistent with the test being blind in PRISM as with the claims being specific to one panel. "
  "Three controls separate the two, and they give a third answer that neither reading anticipated.")

H("Control 1. Does lineage explain PRISM response at all")
P(f"In GDSC, a lineage-only model predicts response well: over {pw['lineage_only_gdsc']['n']} drug and platform "
  f"sets the pooled out-of-fold R-squared has a median of {pw['lineage_only_gdsc']['median']:.3f}, and "
  f"{pw['lineage_only_gdsc']['share_above_0.05']*100:.0f} percent of sets exceed 0.05. In PRISM the same model "
  f"over {pw['lineage_only_prism']['n']} compounds has a median of {pw['lineage_only_prism']['median']:.3f}, "
  f"below zero, and only {pw['lineage_only_prism']['share_above_0.05']*100:.0f} percent of compounds exceed "
  "0.05. For the nine surviving pairs the contrast is complete:")
TBL([("Compound","Lineage-only R2 in GDSC","Lineage-only R2 in PRISM")] + [
    ("Crizotinib","0.117","0.003"),("Linsitinib","0.046","-0.014"),("Navitoclax","0.208","-0.094"),
    ("Olaparib","0.297","-0.032"),("Rucaparib","0.214","-0.012"),("Niraparib","0.283","-0.008"),
    ("Talazoparib","0.200","-0.011"),("Venetoclax","0.381","-0.057"),("ABT737","0.255","-0.072")])
P("Lineage carries between 5 and 38 percent of the variance in the GDSC readout for these compounds and "
  "nothing in the PRISM readout. The likely mechanism is in the measurement: PRISM reports a log fold change "
  "against each line's own control in the same pool, which removes the between-line differences in growth and "
  "plating that a fitted half-maximal concentration retains. That is an interpretation of the design, not "
  "something these data prove.")

H("Control 2. Can the procedure detect anything inside PRISM")
P(f"The test was run fresh inside PRISM over every compound and every gene in the expression subset, "
  f"{pw['internal_scan']['fits']:,} fits, with no hypothesis carried over from GDSC. "
  f"{pw['internal_scan']['above_0.02']:,} fits exceed an increment of 0.02, {pw['internal_scan']['above_0.05']} "
  f"exceed 0.05, and the largest is {pw['internal_scan']['max_increment']:.3f}. Of the 25 strongest, "
  f"{pw['internal_scan']['top25_clearing_margin']} clear the zero margin on a full bootstrap interval, among "
  "them expression of ERBB2, AXL, PARP1, AKT3, HDAC6 and SGK2 against their own compounds. The procedure is "
  "not blind in PRISM.")

H("Control 3. How small an effect PRISM could have called")
P(f"The median half width of the PRISM interval is {pw['floor']['median_half_width']:.4f}, so an increment has "
  f"to reach about {pw['floor']['median_detectable_from']:.4f} before the lower bound clears the margin. For "
  f"the nine surviving pairs the floor runs from 0.017 to 0.053, and "
  f"{pw['floor']['survivors_above_floor']} of {pw['floor']['survivors_tested']} GDSC increments sit above their "
  "own PRISM floor. Had the effects been of the size GDSC reports, PRISM would have called nearly all of them.")

H("What the three together support")
P("The failures are not an artifact of a blind test, and they are not a clean refutation either. The test "
  "works in PRISM and the effects were large enough to find, so the absence is real in that readout. At the "
  "same time, the quantity being tested is not the same in the two panels. The scan asks what expression adds "
  "beyond lineage. In PRISM the lineage model is empty, so the adjustment that the whole procedure is built "
  "around is close to a null operation there, and the increment collapses to the raw predictive value of "
  "expression. A claim can therefore fail in PRISM without the GDSC classification being wrong.")
P("The defensible statement is narrow and worth making: the amount of lineage confounding in a cell line "
  "panel is a property of the readout as much as of the biology, and a procedure that adjusts for lineage "
  "cannot be validated on a panel whose readout has already removed it. A second panel with a comparable "
  "dose-response readout would settle the replication, and none is reachable here.")

H("What goes into the manuscript")
rows=[("Statement","Where")]
rows.append(("Replication was attempted in PRISM Repurposing 24Q2 primary, which covers 9 of the 15 surviving "
             "pairs and 292 of the 482 tested pairs.","Results, Limitations"))
rows.append(("Two pairs replicate, niraparib and talazoparib against PARP1; three are inconclusive; four are "
             "not replicated.","Results"))
rows.append(("Both pairs that replicate are among the claims the finer encoding removes, so no claim passes "
             "both checks.","Results, Discussion"))
rows.append(("190 of 482 pairs could not be tested, every one because the compound did not match a PRISM "
             "compound by name; the join has no structure column.","Limitations"))
rows.append(("Lineage explains a median of 0.146 of GDSC response and nothing of PRISM response, so the two "
             "panels do not pose the same question.","Results, Discussion"))
rows.append(("The procedure detects associations inside PRISM, so the failures are not an absence of power.",
             "Results"))
rows.append(("PRISM is the only second panel within reach; CTRPv2 and the NCI-60 data are not available here, "
             "so they are not named as the next test.","Limitations"))
TBL(rows)
doc.save(PATH); print(PATH)
