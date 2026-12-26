import re
p="code/13_manuscript.py"; s=open(p,encoding="utf-8").read()
def rep(old,new,label):
    global s
    if old not in s:
        if new.strip() and new[:60] in s:
            print("already applied:",label); return
        raise AssertionError(f"ANCHOR MISSING: {label}")
    s=s.replace(old,new,1); print("patched:",label)

# ---------- abstract ----------
rep('''lead("Results. ",
     "We define a five-step test of a marker's incremental out-of-fold "
     "predictive value over a one-hot lineage encoding, returning one of five "
     "classifications, and apply it to 482 drug and target-gene pairs in the "
     "Genomics of Drug Sensitivity in Cancer panel. Of the 157 claims with "
     "marginal support in the claimed direction, 85 are explained by lineage, "
     "12 retain predictive value beyond it, and 60 are inconclusive. Effect "
     "shrinkage, not lost power, accounts for that attrition. Under a finer "
     "grouping by disease, 5 of the 12 hold. The test also recovers claims "
     "that lineage conceals.", space=4)''',
'''lead("Results. ",
     "We define a five-step test of a marker's incremental out-of-fold "
     "predictive value over a one-hot lineage encoding, returning one of five "
     "classifications, and apply it to 482 drug and target-gene pairs in the "
     "Genomics of Drug Sensitivity in Cancer panel. Of the 157 claims with "
     "marginal support in the claimed direction, 85 are explained by lineage, "
     "12 retain predictive value beyond it, and 60 are inconclusive. Effect "
     "shrinkage, not lost power, accounts for that attrition. The surviving "
     "count depends on the lineage encoding: 12 under the registered one-hot "
     "encoding, 5 under a finer grouping by disease, and 6 when that finer "
     "grouping is penalized. Four claims over three compounds fail no post "
     "hoc check. A copy number marker for the same targets yields the same "
     "surviving proportion. The test also recovers claims that lineage "
     "conceals.", space=4)''', "abstract results")

# ---------- introduction: precedent and premise ----------
rep('P("The problem is known in outline. Studies that model drug response or "',
    'P("The problem is known in outline, and conditioning a panel on a "\n'
    '  "panel-level variable has a direct precedent: Geeleher et al. (2016) "\n'
    '  "estimated each line\'s general level of sensitivity to all drugs, "\n'
    '  "conditioned on it, and reported that biomarkers found that way were "\n'
    '  "more likely to hold in clinical trials. Independent work on cell line "\n'
    '  "annotation reaches the same premise from another direction, reporting "\n'
    '  "that flat classification schemes confound tumor-specific and "\n'
    '  "tissue-of-origin signals (Mikkonen et al., 2026). Studies that model "\n'
    '  "drug response or "',
    "introduction precedent")

# ---------- new results subsection ----------
anchor = '''# ======================= discussion =======================
doc.add_heading("4 Discussion", level=1)'''
new_section = '''doc.add_heading("3.8 Post hoc checks", level=2)
P("Nine further analyses were run after the registered scan, each reported "
  "whichever way it fell. Two were specified in notes written before they were "
  "implemented, and the regularized encoding below was filed as an amendment "
  "to the registration before it was run.")
lead("Encoding and regularization. ",
     "The surviving count moves with the lineage encoding. The registered "
     "one-hot encoding over 26 lineages keeps 15 of 482 pairs and 12 of the "
     "157 claims; a primary-disease encoding with groups under 15 models "
     "folded back keeps 6 and 5; the same encoding with no fold-back and an "
     "L2 penalty on the lineage block, with the strength chosen by an inner "
     "cross-validation inside each training fold, keeps 8 and 6. The penalty "
     "did not collapse the design toward the coarse encoding: no pair "
     "selected the top of the ten-value grid and the median selected strength "
     "was 2.15. It also did not recover precision, since the median interval "
     "half width rose to 0.0125 against 0.0093 as registered and 0.0078 for "
     "the unpenalized finer encoding. The fall under a finer encoding is "
     "therefore not a degrees-of-freedom cost that regularization repairs. A "
     "curve over six encoding levels (Supplementary Figure S6) is "
     "non-monotone, so which groups are folded matters as much as how many.")
lead("Intervals and power. ",
     "An interval that redraws the fold assignment inside each bootstrap draw "
     "widens the median half width from 0.0093 to 0.0110 and leaves 14 of the "
     "15 surviving pairs above the margin, linsitinib against IGF1R "
     "excepted. Of the 60 inconclusive claims, 43 carry an increment above "
     "the margin with an interval too wide to exclude it and 17 have a point "
     "estimate at or below the margin. For the 43, the median model count at "
     "which the interval would exclude the margin is about 3,570 against a "
     "panel of 975, and a half-sample refit widened intervals by a factor of "
     "1.59 where exact inverse square root scaling predicts 1.41, so those "
     "counts are lower bounds.")
lead("A second panel and a second readout. ",
     "In the primary PRISM Repurposing screen, 292 of the 482 pairs could be "
     "matched and tested: two surviving pairs replicate, four fail and three "
     "are inconclusive, with six unmatched. A positive control shows the test "
     "is not blind in that panel, but lineage alone explains a median "
     "out-of-fold R-squared of 0.146 in this panel against -0.042 in PRISM, "
     "so PRISM carries almost no lineage structure to adjust for and the "
     "comparison cannot adjudicate these claims. Replacing expression with "
     "the target's CRISPR dependency score corroborates 8 of the 14 testable "
     "surviving pairs. The four PARP1 claims are not corroborated, with flat "
     "increments, and PARP1 is the only claim-bearing target whose expression "
     "correlates positively with its own dependency score, at 0.11 against "
     "negative values from -0.07 to -0.44 for the rest.")
lead("Other claim shapes. ",
     "Applied to the same targets' copy number, with each shape keeping its "
     "own denominator, the test returns 6 surviving claims of 76, which is "
     "7.9 percent against 7.6 percent for expression. Four of the seven "
     "surviving copy number pairs are also expression survivors. On mutation "
     "status, damaging variants in a drug's own target are too rare to test: "
     "22 of 482 pairs clear a floor of 15 mutant and 15 wild-type models and "
     "none falls in the claim family. Hotspot columns exist for only 34 of "
     "the 173 targets, and within that subset three BRAF pairs survive, with "
     "increments of 0.042 to 0.131, each of which the expression scan "
     "classified as no association or lineage explained.")
lead("Convergence. ",
     "Five surviving pairs clear all three encoding, interval and dependency "
     "checks: nutlin-3a against MDM2, three BCL2 compounds and sapitinib "
     "against ERBB2, which is also AZD8931 under a second name. Four of the "
     "five fail no check at all, over three distinct compounds and three "
     "targets. These checks stress one dataset in several ways rather than "
     "replicate it, so convergence is not independent confirmation.",
     space=14)

# ======================= discussion =======================
doc.add_heading("4 Discussion", level=1)'''
rep(anchor, new_section, "section 3.8")

# ---------- discussion: crizotinib and PARP1 ----------
rep('''doc.add_heading("4.1 Limitations", level=2)''',
'''P("Two cases should be read with their post hoc behavior attached. "
  "Crizotinib against ALK carries the largest increment in the scan at 0.138 "
  "and takes a different class under each of three encodings: surviving as "
  "registered, absorbed entirely by the finer encoding, and lineage masked "
  "under the regularized one, where the increment stays at 0.114 but the "
  "lower bound falls to 0.004. The four PARP1 claims move together across "
  "three checks: they are the only surviving pairs that replicate in PRISM, "
  "none is corroborated by the dependency readout, and all fall under the "
  "finer encoding. Taken together these question what PARP1 expression "
  "carries rather than whether the association is present, which fits "
  "sensitivity to PARP inhibition resting on repair capacity rather than on "
  "PARP1 abundance. No single check would have shown that.", space=8)

doc.add_heading("4.1 Limitations", level=2)''', "crizotinib and PARP1")

# ---------- limitations ----------
rep('''"separately, and the post hoc interval of Section 3.3 pools the two. "
  "Independent replication in a second pharmacogenomic panel was not "
  "performed in this study, so discovery and validation are not separated "
  "here; the primary PRISM Repurposing screen covers many of these "
  "compounds and is the natural next test, and the cell lines shared with "
  "it were not checked. "
  "Lineage is modeled as a one-hot encoding of the Oncotree lineage, "
  "which is coarse, and the surviving count depends on that choice: the "
  "post hoc finer encoding of Section 3.3 keeps 6 of the 15 "
  "surviving pairs and absorbs crizotinib against ALK altogether. A finer "
  "encoding is also the harder test, since it spends degrees of freedom "
  "on groups of 15 models, and we report both rather than choose between "
  "them. The claim family tested, a drug against its own target's "
  "expression, is one of several shapes a biomarker claim takes; "
  "Supplementary Note 1 extends the test to variable transcripts against "
  "cytotoxics, where attrition is higher still, but neither shape settles "
  "what happens to the rest. Compound target annotation is taken from the "
  "release and not curated independently, so a mislabeled target produces "
  "a meaningless pair.''',
'''"separately, and Section 3.8 reports an interval that carries both. "
  "The comparison with a second panel does not adjudicate these claims, for "
  "the reason given in Section 3.8, and no dose-response panel of comparable "
  "size was reachable, so discovery and validation are not separated here. "
  "Lineage is modeled as a one-hot encoding of the Oncotree lineage, "
  "which is coarse, and the surviving count depends on both the granularity "
  "of that term and the penalty placed on it, as Section 3.8 reports across "
  "three encodings. A finer "
  "encoding is also the harder test, since it spends degrees of freedom "
  "on small groups, and we report all three rather than choose between "
  "them; penalizing the finer encoding does not recover the claims it "
  "removes and leaves intervals wider rather than narrower, so the "
  "attrition under it is not a degrees-of-freedom artifact. The encoding "
  "rests on the Oncotree assignments as released, and reassignment of cell "
  "line annotations is itself an active problem (Mikkonen et al., 2026). "
  "The claim family tested, a drug against its own target's "
  "expression, is one of several shapes a biomarker claim takes; Section 3.8 "
  "reports copy number and mutation shapes for the same targets, and "
  "Supplementary Note 1 extends the test to variable transcripts against "
  "cytotoxics, where attrition is higher still. The mutation shape is "
  "constrained by the release rather than by the method: hotspot columns "
  "exist for only 34 of the 173 targets, so where a mechanism is discussed "
  "in terms of an activating variant the absence of a hotspot test is a "
  "property of the data. Copy number carries structure the lineage term "
  "does not reach, since a gene's value is shared along its chromosome arm "
  "and shifts with ploidy, and it drives expression, so agreement between "
  "those two shapes is expected rather than confirmatory. Mutation status "
  "carries mutational burden and repair status in the same way. Compound "
  "target annotation is taken from the "
  "release and not curated independently, so a mislabeled target produces "
  "a meaningless pair; a check against ChEMBL confirmed 14 of the 18 "
  "claim-bearing compound-target pairs, found no mechanism record for three, "
  "and did not confirm ponatinib against PDGFRA, which rests on binding data.''',
    "limitations body")

rep('''"Finally, the survey of prior work reported in Section 1 rests on "
  "targeted literature searches rather than a systematic review, so we "
  "claim no exhaustive priority for the procedure.", space=14)''',
'''"Finally, the survey of prior work rests on a structured but not "
  "systematic search of Europe PMC, recorded in the supplement with its "
  "queries and counts. Conditioning a panel on a panel-level variable is not "
  "new (Geeleher et al., 2016); what has not been reported before is how "
  "many drug-target marker claims change class once lineage is adjusted for, "
  "and that is the quantity claimed here.", space=14)''', "priority claim")

# ---------- references ----------
rep('''    "Iorio, F., Knijnenburg, T.A., Vis, D.J. et al. (2016) A landscape of "''',
'''    "Geeleher, P., Cox, N.J. and Huang, R.S. (2016) Cancer biomarker "
    "discovery is improved by accounting for variability in general levels of "
    "drug sensitivity in pre-clinical models. Genome Biol., 17, 190. "
    "doi:10.1186/s13059-016-1050-9",
    "Iorio, F., Knijnenburg, T.A., Vis, D.J. et al. (2016) A landscape of "''',
    "reference Geeleher")
rep('''    "Neggers, J.E., Paolella, B.R., Asfaw, A. et al. (2020) Synthetic lethal "''',
'''    "Mikkonen, J., Rintala, T.J. and Fortino, V. (2026) Hierarchical modeling "
    "of tumor subtypes in cell lines using large-scale genomic datasets. "
    "iScience, 29, 117315. doi:10.1016/j.isci.2026.117315",
    "Neggers, J.E., Paolella, B.R., Asfaw, A. et al. (2020) Synthetic lethal "''',
    "reference Mikkonen")

open(p,"w",encoding="utf-8").write(s); print("done")
