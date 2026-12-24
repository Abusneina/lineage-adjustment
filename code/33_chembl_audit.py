import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
DELIV="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{DELIV}/{STAMP}_Target_annotation_audit.docx"
doc=Document(); s=doc.sections[0]
s.page_width,s.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(s,m,Cm(2.0))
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
r=t.add_run("Audit of the compound target annotation"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("What was checked",13,14)
P("Section 4.1 states that compound target annotation is taken from the release and not curated. Every "
  "compound that carries a reported claim was checked against the ChEMBL mechanism of action table: the "
  "fifteen surviving pairs, the four lineage-masked pairs and the six candidates in Table 2. The release's own "
  "compound file was also inspected for duplicate chemistry and for identifier errors.")

H("Result for the claim-bearing compounds")
TBL([("Compound","Target in the scan","ChEMBL mechanism targets","Outcome"),
 ("Crizotinib","ALK","MET, ALK, EML4-ALK, NPM-ALK, ROS1, MST1R","confirmed"),
 ("Linsitinib","IGF1R","IGF1R, insulin receptor","confirmed"),
 ("Navitoclax","BCL2","BCL2, BCL-XL, BCL-W","confirmed"),
 ("Venetoclax","BCL2","BCL2 only","confirmed, and the selectivity claim holds"),
 ("Olaparib","PARP1","PARP1, PARP2, PARP3","confirmed"),
 ("Rucaparib","PARP1","PARP1, PARP2, PARP3","confirmed"),
 ("Niraparib","PARP1","PARP1, PARP2","confirmed"),
 ("Talazoparib","PARP1","PARP1, PARP2","confirmed"),
 ("Sapitinib and AZD8931","ERBB2","ERBB2, ERBB3, EGFR","confirmed, and the two names are one compound"),
 ("Dacomitinib (PF-00299804)","ERBB2","EGFR, ERBB2, ERBB4","confirmed"),
 ("Afatinib","ERBB2","EGFR, ERBB2, ERBB4","confirmed"),
 ("CP724714","ERBB2","ERBB2","confirmed"),
 ("Cetuximab","EGFR","EGFR","confirmed"),
 ("AZD3759","EGFR","EGFR","confirmed"),
 ("Ponatinib","PDGFRA","BCR-ABL fusion protein only","not confirmed by the mechanism table"),
 ("ABT-737","BCL2","no mechanism record","not checkable"),
 ("Nutlin-3a (-)","MDM2","no mechanism record","not checkable"),
 ("BAY AKT1","AKT3","no identifier in the release","not checkable")])
P("Fourteen of the eighteen are confirmed. One is not confirmed and three cannot be checked. Absence from "
  "the mechanism table is weak evidence, because that table records the mechanisms behind approvals and "
  "advanced trials rather than full polypharmacology. Ponatinib is a multi-kinase inhibitor whose activity "
  "against PDGFRA is well documented in the binding data, so the Table 2 entry should be described as "
  "supported by activity data rather than by the mechanism table.")

H("Three faults in the release annotation")
P("First, duplicate chemistry under two names. AZD8931 and sapitinib carry the same structure key, "
  "DFJSJLGUIXFDJP-UHFFFAOYSA-N, and ChEMBL resolves both to CHEMBL2408045. They enter the scan as separate "
  "compounds and contribute six of the 482 pairs, including two of the fifteen surviving pairs, both against "
  "ERBB2 and one on each platform. The paper's fifteen surviving pairs therefore rest on fourteen distinct "
  "compounds. The same holds for PFI-3 and PFI3, one structure under two names, which contribute four pairs, "
  "all four classified as lineage explained.")
P("Second, an identifier collision. The release gives AST-1306 the ChEMBL identifier CHEMBL568150, which "
  "belongs to AS605240, a different compound with a different structure key and a different target class. "
  "AST-1306 contributes two pairs to the scan, both classified as no association, so no reported claim "
  "depends on it, but any analysis that joined on that identifier would have taken the wrong compound.")
P("Third, a wrong synonym. One selumetinib row lists AZD1480 as a synonym. AZD1480 is a separate JAK "
  "inhibitor with its own entry and its own two pairs in the scan. A join that follows synonyms would merge "
  "them. This matters beyond the release: the PRISM compound join matched twenty compounds by synonym, and "
  "those matches inherit whatever errors the synonym fields carry.")

H("What this changes in the manuscript")
P("Section 4.1 can state that the annotation was checked for the claims the paper reports rather than left "
  "unchecked, with the counts above. The survivor count should be given as fifteen pairs over fourteen "
  "compounds, since one compound appears twice under two names. The Table 2 entry for ponatinib needs the "
  "wording change described above. None of the three faults removes a surviving claim.")

H("What is still open")
P("A count across all 286 compounds in the scan, of how many carry a ChEMBL identifier, how many carry only "
  "a structure key and how many carry neither, needs the release's compound file as a table rather than as "
  "pages of text. The same table would give the number of pairs that duplicate chemistry under different "
  "names across the whole scan, which is probably larger than the two cases found by hand. That file is small "
  "and sits in the other channel, so the count can be added before the rebuild.")
doc.save(PATH); print(PATH)
