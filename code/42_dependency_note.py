import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
DELIV="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{DELIV}/{STAMP}_Dependency_check_plan.docx"
doc=Document(); sec=doc.sections[0]
sec.page_width,sec.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(sec,m,Cm(2.5))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=13,sb=14):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC
def P(t): return doc.add_paragraph(t)
def N(i,t):
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(0.8); p.paragraph_format.space_after=Pt(4)
    p.add_run(i+" ").bold=True; p.add_run(t)

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Plan for the dependency check"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Written before the Chronos data were opened"); r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("What is being asked",13,14)
P("For a pair that survives lineage adjustment, does the models' CRISPR dependency on the target gene relate "
  "to their response to the drug? The idea is that if a drug's effect runs through its annotated target, "
  "models that need the target should be the models the drug kills.")

H("What this can and cannot establish, written before the result is seen")
N("1.","A dependency relationship would show that the target matters in those models. It would not show that "
  "the drug acts through the target. Nothing in these data distinguishes a drug that inhibits its annotated "
  "target from one that kills the same models for another reason.")
N("2.","This is not independent replication. The dependency scores and the drug response come from "
  "overlapping models in the same panel and carry the same lineage structure, so agreement between the two "
  "readouts is not the agreement of two independent experiments. The lineage adjustment is applied to the "
  "dependency analysis for the same reason it is applied to the response analysis.")
N("3.","Weak agreement is not evidence against the expression claim. A drug with activity beyond its "
  "annotated target, or a target whose loss is tolerated in culture, would both produce weak agreement while "
  "the expression claim stayed true. The check can corroborate; it cannot refute.")
N("4.","A gene screened in few models gives a noisy dependency score, which reads as a weak dependency "
  "whatever the biology. The missing-value fraction per gene is therefore reported beside every result, and "
  "the floor below is set in advance.")

H("The analysis")
N("a.","Scope. The fifteen surviving pairs first, then the four lineage-masked pairs and the six candidates "
  "of Table 2, then the rest of the claim family if the first two are informative.")
N("b.","Primary quantity. The lineage-adjusted increment from adding the target's Chronos dependency score "
  "to a lineage-only model of drug response, computed exactly as the scan computes the expression increment: "
  "five-fold cross-validation on a one-hot Oncotree lineage design, pooled out-of-fold R-squared, 2,000 "
  "paired bootstrap draws, seed 20261224, numerical ridge 1e-6.")
N("c.","Second quantity. The Spearman correlation between the target's expression and its dependency score "
  "across the shared models, which says whether the marker and the dependency carry the same information in "
  "the first place. This is reported per target with its model count beside it, never pooled across targets, "
  "since a correlation averaged over genes of different essentiality carries no interpretation.")
N("d.","Model floor. The scan itself imposed no floor beyond the panel and the PRISM replication used 100, "
  "so a floor here is a choice of this analysis rather than an inherited rule. The primary floor is 300 "
  "models carrying a dependency score, an expression value and a drug response. Before anything is "
  "interpreted, the number of the 172 target genes and the number of pairs that clear 300 are reported. If "
  "that leaves too few pairs to support a statement, the analysis is repeated at a floor of 100 and both are "
  "given, so that a null result cannot be mistaken for biology when it came from the floor.")
N("e.","Reading. An increment whose lower bound clears the zero margin of 0.01 is reported as corroboration. "
  "Anything else is reported as no corroboration found, with the interval, and never as evidence against the "
  "claim.")

H("Reporting commitment")
P("Every pair in scope is reported with its model count, the missing-value fraction of its gene, both "
  "quantities with intervals, and the reading above, whichever way it falls. Counts are given in the order "
  "used throughout this revision: pairs first, then distinct compounds, then distinct claims, since the same "
  "compound appears under two names in three places in the release.")
P("The result changes no classification in Table 1 and enters the paper as a supplementary analysis with one "
  "sentence in the discussion.")
doc.save(PATH); print(PATH)
