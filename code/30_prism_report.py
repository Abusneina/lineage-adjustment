import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{DELIV}/{STAMP}_PRISM_replication_result.docx"
d=pd.read_parquet(f"{OUT}/prism_replication.parquet")
summ=json.load(open(f"{OUT}/prism_replication.json"))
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

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Replication of the scan in the PRISM Repurposing primary screen"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("The result in one paragraph",13,14)
P("Two of the nine surviving pairs that PRISM covers replicate under the rule fixed before the data were "
  "opened: niraparib against PARP1 and talazoparib against PARP1. Three are inconclusive in PRISM and four are "
  "not replicated, among them crizotinib against ALK, navitoclax against BCL2, venetoclax against BCL2 and "
  "rucaparib against PARP1. Six of the fifteen surviving compounds are absent from the matched set, so nine "
  "pairs is the whole of what the second panel can reach. Across all 292 pairs that could be tested, the "
  "increment in GDSC and the increment in PRISM are uncorrelated, Spearman rho 0.036, p = 0.54.")

H("Each surviving pair")
rows=[("Pair","Models","GDSC increment","PRISM increment","PRISM interval","Outcome")]
for r in summ["survivors"]:
    nm=f"{r['drug']} / {r['target_gene']} ({r['platform']})"
    if r["prism_outcome"]=="not_tested":
        rows.append((nm,"-", f"{r['scan_increment']:+.4f}","-","-","not tested, compound unmatched"))
    else:
        rows.append((nm,f"{int(r['prism_n'])}",f"{r['scan_increment']:+.4f}",
                     f"{r['prism_increment']:+.4f}",
                     f"[{r['prism_ci_lo']:+.4f}, {r['prism_ci_hi']:+.4f}]",
                     r["prism_outcome"].replace("_"," ").replace("in prism","in PRISM")))
tb=doc.add_table(rows=0,cols=6); tb.style="Table Grid"
for i,row in enumerate(rows):
    cells=tb.add_row().cells
    for c,v in zip(cells,row):
        run=c.paragraphs[0].add_run(v); run.font.size=Pt(9); run.bold = (i==0)
        c.paragraphs[0].paragraph_format.space_after=Pt(1)

H("What the categories mean")
P("Replicated means the lower bound of the PRISM increment lies above the zero margin of 0.01, the same "
  "condition the scan uses. Not replicated means the upper bound lies below the equivalence margin of 0.02, so "
  "the second panel supports no increment beyond lineage. Inconclusive means the interval spans the margin. "
  "These three categories, the model floor of 100 and the commitment to report the outcome either way were "
  "fixed in a dated note before any PRISM value was read.")

H("Whether the second panel had anything to measure")
P("A readout with no dynamic range would produce non-replication by itself, so the activity of the nine "
  "compounds was checked. All nine kill a substantial share of the shared models: the fraction of models below "
  "a log fold change of -0.5 runs from 0.09 for linsitinib to 0.64 for talazoparib, and the standard deviation "
  "of the response runs from 0.42 to 1.27. Across the whole matrix, 212 of 279 compounds kill more than a tenth "
  "of the models. Non-replication here is not an absence of signal to explain.")

H("The panel-wide picture")
P("Of the 482 pairs, 292 could be tested and 190 could not, every one of those because the compound did not "
  "match a PRISM compound by name. No pair fell below the model floor; the median shared model count is 383. "
  "Among the 292, three reach the replicated category: the two PARP1 claims above and lapatinib against ERBB2, "
  "which the scan classified as no association. Within the 157-claim family, 88 could be tested, of which 2 "
  "replicate, 19 are inconclusive and 67 are not replicated.")
P("The two increments do not track each other across the tested pairs. The rank correlation is 0.036 with a p "
  "value of 0.54, and the median increment is close to zero in both panels. PRISM intervals are slightly wider "
  "than the scan's, with a median half width of 0.0122 against 0.0095.")

H("How to read this")
P("PRISM measures viability at a single dose after about five days; GDSC fits a dose response curve and "
  "summarizes it as a half-maximal concentration. Two readouts of different quantities will not agree "
  "numerically, and the rule written in advance does not ask them to. What the rule does ask is whether the "
  "lineage-adjusted increment is present at all in the second panel, and for most claims it is not. The "
  "rank correlation near zero says the same thing at panel scale: the increment, as the scan measures it, does "
  "not carry from one assay to the other. The conservative reading is that a claim should not be called "
  "lineage-independent on one panel alone.")

H("What this leaves unanswered")
P("Six of the fifteen surviving pairs cannot be reached: dacomitinib and the two sapitinib entries against "
  "ERBB2, nutlin-3a against MDM2, the AKT3 claim and cetuximab against EGFR. Cetuximab is an antibody, so the "
  "PRISM small-molecule screen would not carry it. The other five may be present under different names, since "
  "the join rests on compound names alone and the file carries no structure column. Three of them have common "
  "alternative names, so the join should be retried before they are described as absent. Five of the nine "
  "pairs that were tested are PARP1 claims, so the replication speaks mainly to that target class and to BCL2, "
  "and it reaches neither of the two ERBB2 cases that the manuscript leads with.")

H("What has to change in the manuscript")
P("Section 4.1 can no longer say that replication in a second panel was not performed. The abstract and the "
  "discussion have to carry the outcome, in the same way they carry the 5 of 12 under the finer encoding. The "
  "claim that survives this and the finer encoding together is narrow: of the twelve family claims, the two "
  "PARP1 pairs that replicate here both fall under the finer encoding, and the pairs that hold under the finer "
  "encoding are the ERBB2 and BCL2 cases, of which PRISM reaches only BCL2 and does not support it. No single "
  "claim in the paper now passes both checks.")
doc.save(PATH); print(PATH)
