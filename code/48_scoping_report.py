import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
DELIV="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{DELIV}/{STAMP}_Scoping_search_and_priority.docx"
doc=Document(); sec=doc.sections[0]
sec.page_width,sec.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(sec,m,Cm(2.2))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=13,sb=14):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC
def P(t): return doc.add_paragraph(t)
def Q(q,n):
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(0.7); p.paragraph_format.space_after=Pt(3)
    r=p.add_run(q); r.font.size=Pt(9); r.font.name="Consolas"
    r2=p.add_run(f"   returned {n}"); r2.font.size=Pt(9); r2.italic=True
def TBL(rows):
    tb=doc.add_table(rows=0,cols=len(rows[0])); tb.style="Table Grid"
    for i,row in enumerate(rows):
        c=tb.add_row().cells
        for cell,v in zip(c,row):
            r=cell.paragraphs[0].add_run(str(v)); r.font.size=Pt(9); r.bold=(i==0)
            cell.paragraphs[0].paragraph_format.space_after=Pt(1)

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Scoping search behind the priority claim"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("Question and method",13,12)
P("Has any published study quantified how many drug-target marker claims in a cancer cell line panel survive "
  "adjustment for the panel's lineage composition? Europe PMC was searched on 24 December 2026, which indexes "
  "PubMed together with preprint servers. Each query, the count it returned and the date are given below so "
  "the search can be rerun. A record was kept if it reported an association between a molecular marker and "
  "drug response across a cell line panel and addressed a panel-level variable as a confounder of that "
  "association.")

H("Queries as run")
Q('(lineage OR "tissue of origin" OR "cancer type") AND (confound* OR adjust*) AND ("drug response" OR '
  '"drug sensitivity") AND ("cell line")', "2,016 records, screened by title to the 25 most cited")
Q('(ABSTRACT:"tissue of origin" OR ABSTRACT:"lineage") AND (ABSTRACT:"confounder" OR ABSTRACT:"confounding") '
  'AND (ABSTRACT:"drug sensitivity" OR ABSTRACT:"drug response") AND (ABSTRACT:"cell lines")', "2 records")
Q('(ABSTRACT:"pan-cancer" OR ABSTRACT:"pancancer") AND (ABSTRACT:"cancer type" OR ABSTRACT:"tissue") AND '
  '(ABSTRACT:"drug sensitivity") AND (ABSTRACT:"cell lines") AND (ABSTRACT:"biomarkers")', "4 records")
Q('(ABSTRACT:"cancer type" OR ABSTRACT:"tissue type") AND (ABSTRACT:"covariate" OR ABSTRACT:"adjusted") AND '
  '(ABSTRACT:"pharmacogenomic" OR ABSTRACT:"GDSC" OR ABSTRACT:"CCLE") AND (ABSTRACT:"biomarker")', "0 records")
P("The broad query returns the panel resources themselves rather than studies of confounding, which is why "
  "the narrower abstract-field queries were run. Two of the four queries returned fewer than five records, so "
  "the search is better read as establishing that the framing is uncommon than as a complete census.")

H("What the search found")
rows=[("Study","What it conditions on","What it reports")]
rows.append(("Geeleher, Cox and Huang 2016, Genome Biology",
             "A cell line's general level of sensitivity to all drugs",
             "Shows the variable confounds biomarker discovery and re-evaluates biomarkers after conditioning "
             "on it"))
rows.append(("Iorio and colleagues 2016, Cell",
             "Cancer type, fitted as a covariate within the GDSC landscape analysis",
             "Reports pharmacogenomic interactions pan-cancer and within cancer types, without a count of "
             "claims removed by the covariate"))
rows.append(("Mikkonen, Rintala and Fortino 2026, iScience",
             "Hierarchical tumor subtype structure, with normal tissue references",
             "States that flat classification schemes lead to potential confounding of tumor-specific and "
             "tissue-of-origin signals, and reassigns 43 cell lines"))
TBL(rows)
P("No record reported the quantity this paper reports: the proportion of published-style marker-response "
  "claims that survive, are masked by, or are explained by the panel's lineage composition.")
P("The third record is worth more than a citation of convenience. Its abstract states that flat "
  "classification schemes lead to potential confounding of tumor-specific and tissue-of-origin signals, which "
  "is support for this paper's premise from a group that was not testing drug claims at all. It integrates "
  "802 cell lines with 5,612 tumors from The Cancer Genome Atlas and 8,939 non-cancerous tissues, and "
  "reassigns 43 cell lines to different subtypes. That last number matters for the encoding section: if the "
  "released annotation of a cell line can be wrong, a one-hot lineage encoding is imperfect for a second "
  "reason beyond its granularity. The classifications in this paper rest on the Oncotree assignments as "
  "released, and the text should say so where the encoding is discussed.")

H("What the priority claim should say")
P("The claim that this is the first such audit does not survive the search as written, because Geeleher and "
  "colleagues established the same logic a decade ago for a different panel-level confounder, and the GDSC "
  "landscape analysis fits cancer type as a covariate without reporting what it removes. The defensible "
  "statement is narrower and still worth making.")
P("Suggested wording: conditioning a cell line panel on a panel-level variable is not new. Geeleher and "
  "colleagues estimated each line's general level of sensitivity to all drugs, conditioned on it, and "
  "reported that biomarkers found that way were more likely to hold in clinical trials. That work is the "
  "precedent for the move and not for the confounder. What has not been reported is how many drug-target "
  "marker claims change class once lineage is adjusted for, which is the quantity this study provides.")
P("The introduction should cite Geeleher and colleagues as the precedent for the approach rather than leave "
  "it out, since a reviewer who knows that paper will otherwise read the omission as a priority claim made "
  "without checking.")

H("References checked")
P("Geeleher P, Cox NJ, Huang RS. Cancer biomarker discovery is improved by accounting for variability in "
  "general levels of drug sensitivity in pre-clinical models. Genome Biology 2016;17(1):190. "
  "doi:10.1186/s13059-016-1050-9. PMID 27654937.")
P("Iorio F, Knijnenburg TA, Vis DJ, et al. A Landscape of Pharmacogenomic Interactions in Cancer. Cell "
  "2016. doi:10.1016/j.cell.2016.06.017. PMID 27397505.")
P("Mikkonen J, Rintala TJ, Fortino V. Hierarchical modeling of tumor subtypes in cell lines using "
  "large-scale genomic datasets. iScience 2026;29(9):117315. doi:10.1016/j.isci.2026.117315. PMID 42699103.")
P("Each record was retrieved from Europe PMC and its volume, issue, pages, digital object identifier and "
  "PubMed identifier were then read from the PubMed record itself rather than from memory, and the two "
  "abstracts quoted above were read in full.")
doc.save(PATH); print(PATH)
