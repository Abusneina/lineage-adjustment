import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
DELIV="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{DELIV}/{STAMP}_Compound_identity_counts.docx"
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
r=t.add_run("Compound identity: counts for the text"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Addendum to the target annotation audit of 16:32"); r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("Source",13,14)
P("The release compound table was checked against its stated checksum, which matched. It holds 621 rows and "
  "542 distinct names, and all 286 compounds of the scan are present in it.")

H("How many compounds the audit can reach")
P("Of the 286 compounds in the scan, 233 carry an InChI key and 187 carry a usable ChEMBL identifier. Every "
  "compound with an identifier also carries a key, so 53 carry neither and no structure-based check reaches "
  "them. These counts treat the entries none and several as absent; counting those strings as present gives a "
  "smaller figure, which is why a count of 44 appears elsewhere. The 53 are almost all code-named tool "
  "compounds from the Sanger panel.")
P("Where those 53 fall matters more than their number. One of the fifteen surviving pairs is affected, BAY "
  "AKT1 against AKT3, which is also one of the six compounds PRISM could not match, so the two gaps fall on "
  "the same claim. None of the four lineage-masked pairs is affected and neither is any of the six candidates "
  "in Table 2. Within the 157-claim family, 27 pairs over 23 compounds cannot be checked this way.")

H("The three shared structure keys are duplicate names, not salts")
P("Three InChI keys are each shared by two names in the scan. ChEMBL settles all three, and in every case the "
  "molecular weight of the entry equals the free-base weight, so none is a salt form recorded under a shared "
  "key.")
TBL([("Names in the scan","ChEMBL","What it is","What they contribute"),
 ("AZD8931 and sapitinib","CHEMBL2408045","One compound, free base",
  "Six pairs, including two of the fifteen surviving pairs, both against ERBB2, one per platform"),
 ("PFI-3 and PFI3","CHEMBL3752911","One compound, free base, a published chemical probe",
  "Four pairs, all classified lineage explained, against SMARCA4 and SMARCA2"),
 ("AZD6094 and savolitinib","CHEMBL3334567","One compound, free base; ChEMBL lists AZD6094 as a synonym",
  "Two pairs against MET, both no association, so no reported set changes")])

H("Distinct chemistry beside the pair counts")
P("Each pair remains a distinct combination of compound, target and platform, so the 482 does not change. "
  "What changes is the number of independent compounds behind each set.")
TBL([("Set","Pairs","Distinct compounds"),
 ("All tested pairs","482","283 compounds over 286 names"),
 ("Surviving","15","14"),
 ("Lineage masked","4","4"),
 ("Lineage explained","85","75"),
 ("Inconclusive","63","55"),
 ("Claim family","157","153 compound and target combinations"),
 ("Surviving inside the family","12","11 compound and target combinations")])

H("Two corrections to earlier reports")
P("First, the count of pairs that clear the margin at every level of the encoding curve has to be given in "
  "two parts, because the pairs come from two classes and one number would contradict Table 1. Of the fifteen "
  "surviving pairs, five hold at every level, over four distinct compounds: ABT-737 and venetoclax against "
  "BCL2, nutlin-3a against MDM2, and the two ERBB2 pairs that are the same compound under two names. "
  "Separately, one pair that the scan classified as lineage masked, afatinib against ERBB2, also clears the "
  "margin at every level. That is a result about the masked class and belongs beside the Table 2 candidates, "
  "not in the survivor count.")
P("Second, the synonym fault in the release does not reach the replication. Selumetinib, whose row lists "
  "AZD1480 as a synonym, is not in the scan at all, and the two AZD1480 pairs that PRISM tested were matched "
  "by primary name. Thirteen tested pairs did match through a synonym, and they remain a caveat on the "
  "replication: three seliciclib pairs, three for MK-8776, two for ipatasertib, and one each for fedratinib, "
  "selisistat, daporinad, RVX-208 and entospletinib. None is a surviving pair or a Table 2 candidate.")

H("The surviving pair that neither check reaches")
P("BAY AKT1 against AKT3 needs a sentence of its own in the limitation. It is one of the fifteen surviving "
  "pairs, it carries no structure identifier, so the annotation audit cannot confirm its target, and its "
  "compound has no match in PRISM, so the replication cannot test it. Of the fifteen, it stands on the "
  "thinnest footing, and the paper should say so rather than leave a reader to work it out.")

H("What the manuscript should say")
P("Report the distinct compound count beside the pair count wherever a set appears, starting with fifteen "
  "surviving pairs over fourteen compounds, and name the three one-compound-two-names cases once, saying "
  "that ChEMBL gives each a single entry at the free base weight so that a reader knows the point was "
  "checked. In Section 4.1, state that 53 of the 286 compounds carry no structure identifier, that one "
  "surviving pair is among them, and that the audit reaches the rest.")
doc.save(PATH); print(PATH)
