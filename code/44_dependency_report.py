import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_Dependency_check_result.docx"
s_=json.load(open(f"{OUT}/dependency_check.json"))
d=pd.read_parquet(f"{OUT}/dependency_check.parquet")
c=pd.read_parquet(f"{OUT}/dependency_corr.parquet")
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
def TBL(rows,widths=None):
    tb=doc.add_table(rows=0,cols=len(rows[0])); tb.style="Table Grid"
    for i,row in enumerate(rows):
        cl=tb.add_row().cells
        for cell,v in zip(cl,row):
            r=cell.paragraphs[0].add_run(str(v)); r.font.size=Pt(9); r.bold=(i==0)
            cell.paragraphs[0].paragraph_format.space_after=Pt(1)

t=doc.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run("Dependency check: result"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Run to the plan written before the data were opened. No classification in Table 1 changes.")
r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("Coverage",13,14)
P(f"Chronos scores were available for 173 genes over 1,292 models, all of which also carry expression. "
  f"Of the 482 pairs, {s_['pairs_tested']} clear the floor of 300 models and {s_['pairs_below_floor']} do "
  f"not; {s_['genes_clearing_floor']} of the 173 genes appear in at least one tested pair. The two thinly "
  "screened genes, CECR2 and HIPK2, each carry a score in only 228 models, and each appears in a single pair "
  "that the scan classified as no association, so neither reaches any claim reported in the paper.")
P("One surviving pair falls below the floor: crizotinib against ALK, with 189 models shared between the "
  "dependency data and that compound's GDSC1 screen. It is reported as not tested, not as uncorroborated.")

H("Surviving pairs")
P(f"Of the fourteen tested, {s_['survivors_corroborated']} are corroborated, meaning the lower bound of the "
  "dependency increment clears the zero margin of 0.01.")
rows=[("Pair","Models","Expression increment","Dependency increment","Lower bound","Reading")]
for r_ in s_["survivor_detail"]:
    if r_.get("dep_increment") is None or pd.isna(r_.get("dep_increment")):
        rows.append((f"{r_['drug']} / {r_['target_gene']}", r_["n_models"],
                     f"{r_['scan_increment']:.3f}", "not tested", "", "below floor")); continue
    rows.append((f"{r_['drug']} / {r_['target_gene']}", r_["n_models"],
                 f"{r_['scan_increment']:.3f}", f"{r_['dep_increment']:.3f}",
                 f"{r_['dep_ci_lo']:.3f}", "corroborated" if r_["corroborated"] else "no corroboration"))
TBL(rows)

H("What the pattern is")
P("The six tested pairs without corroboration are the four PARP1 claims, dacomitinib against ERBB2 and the "
  "AKT1 tool compound against AKT3. For all four PARP1 pairs the dependency increment is not merely "
  "uncertain, it is essentially zero: 0.0003, -0.0003, 0.0010 and 0.0001. Dacomitinib's increment is 0.048, "
  "close to its expression increment of 0.048, with a lower bound of -0.008, so that pair is unresolved "
  "rather than negative.")
P("The per-target correlations explain the PARP1 result and should be reported with it. Across the 1,292 "
  "shared models the correlation between a target's expression and its dependency score is negative for "
  "every claim-bearing target except one, which is the expected direction, since a more negative Chronos "
  "score means a stronger dependency. PARP1 is the exception at +0.11.")
rows=[("Target","Models","Spearman correlation")]
for g in ["MDM2","IGF1R","BCL2","ERBB2","AKT3","PDGFRA","EGFR","ALK","PARP1"]:
    rr=c[c.target_gene==g]
    if len(rr): rows.append((g, int(rr.n_models.iloc[0]), f"{rr.spearman_rho.iloc[0]:+.3f}"))
TBL(rows)
P("Correlations are given per target with the model count beside each, not pooled, since an average across "
  "genes of different essentiality has no interpretation. The median across all 172 genes is -0.033, so most "
  "targets show little relation between the two readouts.")

H("What this does and does not license")
P("The four limits written before the data were opened hold. Corroboration shows that the target matters in "
  "those models, not that the drug acts through it. The two readouts come from overlapping models in one "
  "panel and share the same lineage structure, so eight of fourteen is not eight independent replications. "
  "Absence of corroboration is not evidence against a claim: for PARP1 the natural reading is that PARP1 "
  "expression and PARP1 dependency carry different information, which is consistent with PARP inhibitor "
  "sensitivity in these panels resting on repair capacity rather than on how much PARP1 a line makes. That "
  "is a statement about what the marker tracks, not a refutation of the association.")
P("One pair is worth naming for a second reason. Afatinib against ERBB2, which Table 1 classifies as lineage "
  "masked, is the one masked pair the dependency check corroborates, and it also cleared the margin at every "
  "level of the encoding curve. It stays in the masked class, and the discussion should say that it behaves "
  "like the surviving ERBB2 pairs on both post hoc checks.")

H("Placement")
P("A supplementary table with the columns above for all 421 tested pairs, a second with the per-target "
  "correlations, and two sentences in the discussion: eight of the fourteen testable surviving pairs are "
  "corroborated, and the four PARP1 claims are not, with the PARP1 correlation given as the reason to read "
  "that as a difference between the readouts rather than as a failure of the claim.")
doc.save(PATH); print(PATH)
