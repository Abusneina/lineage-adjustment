"""Register, scope and reporting corrections on the Gene Reports version."""
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
n = 0

E = [
# --- 1. worked example: name the panel and the compound, soften the inference
('''  "independent viability platform, adding 0.066 to cross-validated R-squared "
  "at p of 0.0006. That study's own prespecified specificity test settles how "
  "to read it: fitted against 690 compounds on the same platform, the "
  "metabolite block clears a false discovery rate of 10 percent for 69 of "
  "them, while the one glutaminase inhibitor sits at the 47th percentile. "
  "That is more consistent with a general perturbation-response component "
  "than with compound-specific sensitivity, so the result is not reported as "
  "a surviving positive.''',
 '''  "independent viability platform, adding 0.066 to cross-validated R-squared "
  "at p of 0.0006. That study's own prespecified specificity test qualifies "
  "the reading: fitted against 690 compounds of the GDSC panel, the "
  "metabolite block clears a false discovery rate of 10 percent for 69 of "
  "them, and BPTES, the only glutaminase inhibitor in that panel, falls at "
  "the 47th percentile of the same distribution. The specificity test and "
  "the positive come from different panels, so the comparison is indicative "
  "and not a direct control, and it is more consistent with a general "
  "perturbation-response component than with compound-specific sensitivity. "
  "The result is therefore not reported as a surviving positive.'''),
# --- 2. the five convergent pairs, named from the convergence table
('''P("Five surviving pairs clear the encoding, interval and dependency checks "
  "together: nutlin-3a against MDM2, three BCL2 compounds, and sapitinib "
  "against ERBB2, which is also AZD8931 under a second release name. Four of "''',
 '''P("Five surviving pairs clear the encoding, interval and dependency checks "
  "together: nutlin-3a against MDM2, ABT-737 and venetoclax against BCL2, "
  "and sapitinib and AZD8931 against ERBB2, which are one compound under two "
  "release names. Navitoclax against BCL2 holds at four of the six encoding "
  "levels and is not among them. Four of "'''),
# --- 3 and 4. abstract: give the denominator, drop the interpretation
('''  "disease and 6 when that grouping is penalized. The claims that survive "
  "are those whose biology does not need lineage, among them BCL2 against "
  "its inhibitors, ERBB2 and MDM2, and an independent CRISPR dependency "
  "readout corroborates 8 of the 14 testable survivors. The test also "''',
 '''  "disease and 6 when that grouping is penalized. Of the 15 pairs across all "
  "482 that survive as registered, an independent CRISPR dependency readout "
  "corroborates 8 of the 14 that could be tested, among them claims for "
  "BCL2, ERBB2 and MDM2 against their own inhibitors, while all four PARP1 "
  "claims stay flat on that readout. The test also "'''),
# --- scope: tie the opening to gene function, and fix the register
('''P("The large cancer cell line panels have become the default proving "
  "ground for molecular biomarkers. A gene's expression is correlated "
  "against a drug's half-maximal inhibitory concentration across several "
  "hundred lines, and the pairing enters the literature as a candidate "
  "predictor of response.")''',
 '''P("The large cancer cell line panels are the principal resource in which "
  "molecular biomarkers are evaluated. A gene's expression is correlated "
  "against a drug's half-maximal inhibitory concentration across several "
  "hundred lines, and the pairing enters the literature as a candidate "
  "predictor of response and, by implication, as evidence that the gene's "
  "product participates in the response. Such claims are how the function of "
  "many genes in drug action is currently inferred, so whether they hold "
  "determines what is attributed to a gene.")'''),
('''  "correctly; the claim built on them may still be empty.")''',
 '''  "correctly; the inference about the gene is not thereby supported.")'''),
('''P("It also has a structural weakness that is easy to state and easy to "
  "overlook.''',
 '''P("It also has a structural weakness that is readily stated and routinely "
  "disregarded.'''),
# --- last introduction paragraph: classification wording and the reader tie
('''  "bootstrap, and a stated margin. Its output is a classification rather than "
  "a p value, because the question a reader of a biomarker claim wants "
  "answered is categorical.")''',
 '''  "bootstrap, and a stated margin. Its output is a classification, not a p "
  "value, because the question a reader of a biomarker claim requires "
  "answered is categorical. The classification states what may be attributed "
  "to the gene: whether its expression carries information about the "
  "response beyond the lineage of the lines, whether lineage accounts for "
  "the association, or whether lineage conceals one.")'''),
# --- register
('''P("Fold assignment moves the estimate, and a method paper has to say by "
  "how much.''',
 '''P("Fold assignment moves the estimate, and the magnitude of that movement "
  "is quantified here.'''),
('''  "lineage structure alone can fake the classification.''',
 '''  "lineage structure alone can reproduce the classification.'''),
('''P("Nine analyses were run after the registered scan, each reported whichever "
  "way it fell;''',
 '''P("Nine analyses were run after the registered scan, each reported with its "
  "outcome as obtained;'''),
('''  "PARP1 abundance. No single check would have shown that.", space=8)''',
 '''  "PARP1 abundance. No one of these checks is individually sufficient to "
  "demonstrate it.", space=8)'''),
('''  "inside the tissue where the drug's target does the work and uninformative "''',
 '''  "inside the tissue in which the drug's target is operative and "
  "uninformative "'''),
('''  "that adjustment is simply costing power: standard errors contract under "''',
 '''  "that adjustment reduces power: standard errors contract under "'''),
('''  "3,570 models against a panel of 975, so most are beyond this resource.")''',
 '''  "3,570 models against a panel of 975, so the majority are beyond this "
  "resource.")'''),
('''  "most are explained by the lineage of the lines in which they were "''',
 '''  "the majority are explained by the lineage of the lines in which they were "'''),
('''  "predictions, so a predictor that adds nothing scores at or below "''',
 '''  "predictions, so a predictor with no incremental information scores at or "
  "below "'''),
# --- name link between the text and Table 2
('''  "assignments separates them (Table 2).")''',
 '''  "assignments separates them (Table 2, in which dacomitinib appears under "
  "its release name PF-00299804).")'''),
# --- further reductions of the contrastive construction
('''P("Four further analyses test the procedure rather than apply it, and all "''',
 '''P("Four further analyses test the procedure itself, not its application, and all "'''),
('''P("Four analyses test the procedure rather than apply it; Supplementary "''',
 '''P("Four analyses test the procedure itself; Supplementary "'''),
('''  "targets. These checks stress one dataset in several ways rather than "
  "replicate it,''',
 '''  "targets. These checks stress one dataset in several ways and do not "
  "replicate it,'''),
('''doc.add_heading("3.2 The attrition reflects confounding rather than lost "''',
 '''doc.add_heading("3.2 Confounding, not lost power, accounts for the "'''),
('''  "argument for applying the procedure rather than relying on marginal "''',
 '''  "argument for applying the procedure in place of marginal "'''),
('''  "freedom on small groups, and we report all three rather than choose "''',
 '''  "freedom on small groups, and all three are reported without a choice "'''),
('''  "so agreement between those two shapes is expected rather than "''',
 '''  "so agreement between those two shapes is expected and not "'''),
('''  "rather than refuted, and they divide: 43 carry an increment above the "''',
 '''  "and not refuted, and they divide: 43 carry an increment above the "'''),
]

for old, new in E:
    assert old in s, "NOT FOUND: " + old[:70].replace("\n", " ")
    s = s.replace(old, new, 1)
    n += 1

open(p, "w", encoding="utf-8").write(s)
print(f"applied {n} edits to the manuscript")
