import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/out"; STAMP=os.environ["STAMP"]
PATH=f"{OUT}/{STAMP}_Preanalysis_note_regularized_lineage_terms.docx"
doc=Document(); s=doc.sections[0]
s.page_width,s.page_height=Cm(21.0),Cm(29.7)
for m in ("left_margin","right_margin","top_margin","bottom_margin"): setattr(s,m,Cm(2.5))
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(11)
st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
ACC=RGBColor(0x6B,0x21,0x6B)
def H(t,sz=13,sb=14):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(sb); p.paragraph_format.keep_with_next=True
    r=p.add_run(t); r.bold=True; r.font.size=Pt(sz); r.font.color.rgb=ACC; return p
def P(t): return doc.add_paragraph(t)
def N(i,t):
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Cm(0.8); p.paragraph_format.space_after=Pt(4)
    p.add_run(i+" ").bold=True; p.add_run(t); return p

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Pre-analysis note: regularized lineage terms"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Proposed amendment to OSF registration 10.17605/OSF.IO/YQV85"); r.font.size=Pt(11)
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("Why this note exists first",13,16)
P("The registered scan encodes lineage as a one-hot design over Oncotree lineage. A post hoc analysis "
  "already reported in the manuscript replaces that with Oncotree primary disease, folding groups below 15 "
  "models back into their lineage. Under that finer encoding the increment falls for most pairs and 6 of the "
  "15 surviving pairs hold, which is 5 of the 12 inside the claim family.")
P("Part of that fall is a loss of precision rather than a loss of signal, because each small group spends a "
  "degree of freedom. A regularized lineage design would separate the two. It could also restore claims that "
  "the finer encoding removes, which means it could move a reported count in the direction that favors the "
  "paper. An analysis with that property is written down before it is run, and its outcome is reported "
  "whichever way it falls. This note is that record. It is written before the analysis is implemented and "
  "before any result from it is seen.")

H("The analysis")
N("1.","Design. The lineage block of the design matrix becomes the Oncotree primary disease encoding with no "
  "fold-back, so every disease group present in the analysis set gets its own column, including groups with "
  "fewer than 15 models.")
N("2.","Penalty. The lineage block carries an L2 penalty with a single scalar strength. The expression term "
  "and the intercept are unpenalized, apart from the numerical ridge of 1e-6 already used throughout.")
N("3.","Choosing the penalty. The strength is chosen inside each training fold by an inner 5-fold "
  "cross-validation over a fixed grid of 10 values spaced logarithmically from 1e-3 to 1e3, selecting the "
  "value with the lowest inner mean squared error. No value is chosen with any knowledge of the outer fold.")
N("4.","Everything else is unchanged. Five outer folds, pooled out-of-fold R-squared, the same frozen fold "
  "assignment as the registered scan, 2000 paired bootstrap draws, seed 20261224, the zero margin at 0.01, "
  "the equivalence margin at 0.02, and the same order of evaluation for the five classifications.")
N("5.","Scope. All 482 drug and target-gene pairs, with the 157-claim family reported separately, exactly as "
  "the registered scan reports them.")
N("6.","Comparator. The three encodings are reported side by side: the registered lineage encoding, the "
  "post hoc primary-disease encoding with fold-back, and this regularized primary-disease encoding.")

H("What will be reported, whatever the outcome")
N("a.","The count of surviving pairs under the regularized design, for the 482 and for the 157, beside the "
  "counts already published for the other two encodings.")
N("b.","The identity of every pair whose classification changes, in both directions, including any of the "
  "nine claims that the finer encoding removes and this design restores.")
N("c.","The median increment and the median interval half width under each of the three encodings, so that a "
  "reader can see whether a restored claim comes from a larger increment or only from a narrower interval.")
N("d.","The selected penalty strength per pair, summarized, since a penalty at the top of the grid means the "
  "design has collapsed toward the coarse encoding and a restored claim then carries no new information.")
N("e.","A statement that this analysis was added after the registered scan was run and after its results were "
  "known, and that it was specified in this note before being implemented.")

H("What this analysis cannot do")
P("It cannot make an encoding-dependent claim encoding-independent. If a claim holds under the registered "
  "encoding and under this one but not under the unpenalized finer encoding, the correct reading is that the "
  "evidence depends on how much the fitting procedure is allowed to borrow across related diseases. The "
  "manuscript will say that in those words rather than report the claim as restored.")

H("Decision rule for the manuscript")
P("If the regularized design changes no classification, the result is reported in one sentence in the "
  "post hoc section and the abstract is left as it stands. If it restores claims, the abstract reports the "
  "count under all three encodings rather than the most favorable one, and Section 4.1 states that the "
  "survivor count depends on both the granularity of the lineage term and the penalty placed on it.")

H("Status")
P("Written before implementation. The analysis has not been run. It will be run only after this note is "
  "filed as an amendment to the OSF registration, and the filing is the author's own step.")
doc.save(PATH); print(PATH)
