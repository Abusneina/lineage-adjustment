import os, json
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
OUT="/mnt/project-files/paperb/build/out"; DELIV="/mnt/project-files/paperb/out"
STAMP=os.environ["STAMP"]; PATH=f"{DELIV}/{STAMP}_Claim_shapes_result.docx"
cs=json.load(open(f"{OUT}/cn_shape.json")); ms=json.load(open(f"{OUT}/mutation_shape.json"))
mut=pd.read_parquet(f"{OUT}/mutation_shape.parquet")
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
r=t.add_run("Copy number and mutation as claim shapes"); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=ACC
t2=doc.add_paragraph(); t2.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t2.add_run("Run to the plan written before either dataset was opened. No classification in Table 1 changes.")
r.font.size=Pt(10); r.italic=True
t3=doc.add_paragraph(); t3.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  24 December 2026"); r.font.size=Pt(10); r.italic=True

H("The comparison that matters",13,12)
P("A reviewer can ask whether the lineage-adjustment result is a property of expression markers rather than of "
  "marker-response claims generally. The proportions answer that, and each shape keeps its own denominator.")
TBL([("Shape","Claims in the family","Survive lineage adjustment","Proportion"),
     ("Expression (the preregistered scan)", 157, 12, "7.6 percent"),
     ("Copy number", 76, 6, "7.9 percent"),
     ("Mutation, damaging flag", 0, 0, "not estimable"),
     ("Mutation, hotspot flag", 5, 3, "3 of 5 claims")])
P("The copy number shape yields almost exactly the proportion the expression shape yields, from a different "
  "measurement of the same targets in the same panel. That is the useful finding: the result is a property of "
  "marker-response claims in this panel, not an artifact of expression. The mutation shape cannot support a "
  "proportion at all, for reasons given below.")

H("Copy number")
P(f"All 482 pairs cleared the model floor, over {cs['distinct_genes_tested']} genes, with "
  f"{cs['claim_family']} in the claim family. Across the 482: {cs['verdicts'].get('no_association')} no "
  f"association, {cs['verdicts'].get('lineage_explained')} lineage explained, "
  f"{cs['verdicts'].get('inconclusive')} inconclusive, {cs['verdicts'].get('survives')} surviving and "
  f"{cs['verdicts'].get('lineage_masked',0)} lineage masked.")
rows=[("Pair","Panel","Models","Increment","Lower bound","Highest relative copy number","Expression verdict")]
for r_ in cs["survivors"]:
    rows.append((f"{r_['drug']} / {r_['target_gene']}", r_["platform"], r_["n_models"],
                 f"{r_['increment']:.3f}", f"{r_['ci_lo']:.3f}", f"{r_['max_relative_cn']:.1f}",
                 r_["scan_verdict"].replace("_"," ")))
TBL(rows)
P("Four of the seven are the pairs the expression scan also calls surviving: the three BCL2 compounds and "
  "sapitinib against ERBB2. Two are pairs the expression scan calls lineage masked, afatinib and CP724714 "
  "against ERBB2, and one is a pair it calls no association, gefitinib against EGFR. So the two shapes agree "
  "on the apoptosis claims and the copy number shape finds the ERBB2 and EGFR claims that the expression "
  "shape placed in other classes.")
P("Provenance and scale. The data were cut from a locally archived copy of the 26Q3 download, identified by "
  "the recorded checksum of the source file; the release page could not be read today, so this is not a fresh "
  "download. Values are relative linear copy number, from about 1e-06 to 213, not log2 ratios. No threshold "
  "was applied. The marker is log2 of the value plus one, which keeps it continuous as the scan treats "
  "expression and puts it on the scale the release usually distributes. Eighty model identifiers appear more "
  "than once with different sequencing identifiers and different values, so the entry the release marks as "
  "the default was taken for each model, leaving 1,763.")
P("The 21 values above 50 are not one aberrant model. They sit in ERBB2, EGFR, FGFR2, CDK4, CDK6 and MDM2, "
  "which are the genes focal amplification is known to reach, and they are spread across models. They were "
  "therefore kept. The ERBB2 and EGFR survivors carry maxima of 89.7 and 34.3, so those claims rest on "
  "amplified lines, which is what an amplification marker should rest on.")

H("What copy number can be confounded by that expression cannot")
P("A gene's copy number is shared along the whole chromosome arm, so an association attributed to one gene "
  "may belong to any gene on that arm or to arm-level aneuploidy. Whole-genome doubling and overall ploidy "
  "shift every gene's value together. Neither is adjusted for here, and the lineage term does not reach "
  "either. Copy number also drives expression, so agreement between these two shapes is expected rather than "
  "confirmatory, and the overlap reported above should not be read as two independent confirmations.")

H("Mutation")
P(f"The two sources are matrices of counts, not variant tables. There is no variant classification, "
  f"consequence or protein change in either, and none was inferred. The only values present are 0, 1 and 2. "
  f"A non-zero count is treated as mutated and 1 and 2 are treated alike; both are choices of this analysis. "
  f"The damaging call is the release's own classification, not one re-derived here, since the per-variant "
  f"consequences live in a file this study does not hold. A pair was tested only where at least 15 models "
  f"carried the variant and at least 15 did not.")
P(f"On the damaging flag, {ms['damaging']['pairs_tested']} of 482 pairs could be tested, over "
  f"{ms['damaging']['distinct_genes_tested']} genes, and none of them falls in the claim family. All "
  f"{ms['damaging']['pairs_tested']} are classified as no association. For 460 pairs one group held fewer "
  "than 15 models, which is the ordinary situation for a drug's own target: damaging variants in these genes "
  "are rare.")
P(f"On the hotspot flag, only {ms['hotspot_genes_in_release']} of the 173 genes have a column at all, so the "
  f"hotspot analysis covers a defined subset and not every target. {ms['hotspot']['pairs_tested']} pairs "
  f"could be tested, over {ms['hotspot']['distinct_genes_tested']} genes, with 5 in the claim family.")
mh=mut[(mut.flag=="hotspot")&(mut.tested==True)].sort_values("increment",ascending=False)
rows=[("Pair","Panel","Models","Mutant lines","Increment","Lower bound","Verdict","Expression verdict")]
for r_ in mh.itertuples():
    rows.append((f"{r_.drug} / {r_.target_gene}", r_.platform, int(r_.n_models), int(r_.n_mutant),
                 f"{r_.increment:.3f}", f"{r_.ci_lo:.3f}", r_.verdict.replace("_"," "),
                 r_.scan_verdict.replace("_"," ")))
TBL(rows)
P("Three BRAF pairs survive lineage adjustment: PLX-4720, dabrafenib and a RAF tool compound, with increments "
  "of 0.074, 0.131 and 0.042. Two further BRAF pairs are inconclusive. The expression scan placed every one "
  "of these in no association or lineage explained. This is worth stating plainly in the discussion: where "
  "the marker shape matches the biology, as an activating hotspot does for BRAF, the procedure recovers the "
  "association, and it does so for a marker whose distribution across lineages is strongly skewed. The "
  "framework is not biased against finding associations.")

H("What mutation can be confounded by that expression cannot")
P("Mutation status is binary and usually rare, so a small number of mutant lines can carry an association on "
  "its own. A frequently mutated gene is mutated disproportionately in hypermutated lines, so total "
  "mutational burden, mismatch repair deficiency and polymerase proofreading status act on every gene's call "
  "at once; none is adjusted for here. Mutation frequency varies strongly by lineage in a way the one-hot "
  "design absorbs only in part, since it models the mean response per lineage rather than the mutation rate. "
  "Pooling variants into one indicator mixes effects that differ in direction.")

H("Hotspot coverage of the claim-bearing targets")
P("Of the nine genes carrying a surviving or masked claim, four have a hotspot column in the release: ALK, "
  "BCL2, EGFR and ERBB2. Five do not: PARP1, MDM2, IGF1R, AKT3 and PDGFRA. Where the discussion explains a "
  "claim in terms of an activating variant, that absence is a property of the release and not of the biology, "
  "and the text should say so rather than leave a reader to infer that a hotspot test was run and failed.")

H("Placement")
P("One supplementary table per shape and one paragraph in the discussion giving the three proportions side by "
  "side, with the confounders named in the same paragraph as the numbers. The BRAF result deserves its own "
  "two sentences. The preregistration covers expression, so neither shape changes a classification in Table "
  "1 and neither count is added to the 482.")
doc.save(PATH); print(PATH)
