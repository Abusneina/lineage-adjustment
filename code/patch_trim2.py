#!/usr/bin/env python3
"""Second trim pass. Wording only: every number, caveat and limitation stays."""
import io
import textwrap

P = "/mnt/project-files/paperb/build/code/13_manuscript.py"
src = io.open(P, encoding="utf-8").read()
lines = src.split("\n")


def rewrite(anchor, text, tail=""):
    hit = [i for i, l in enumerate(lines) if anchor in l]
    if len(hit) != 1:
        raise SystemExit(f"anchor not unique ({len(hit)}): {anchor[:50]}")
    i = hit[0]
    while not lines[i].lstrip().startswith("P("):
        i -= 1
    depth, j = 0, i
    while True:
        depth += lines[j].count("(") - lines[j].count(")")
        if depth <= 0 and j >= i:
            break
        j += 1
    w = textwrap.wrap(" ".join(text.split()), 70)
    out = ['P("' + w[0] + ' "'] + ['  "' + x + ' "' for x in w[1:-1]]
    out.append('  "' + w[-1] + '"' + tail + ")")
    lines[i:j + 1] = out


rewrite(
    "The problem is known in outline",
    "The problem is known in outline. Studies that model drug response or "
    "gene dependency routinely include lineage among their covariates, and "
    "work on metabolic gene essentiality has reported that expression of a "
    "metabolic gene is a poor guide to whether a cell depends on it (Lagziel "
    "et al., 2019). What is missing is the inverse operation: a stated "
    "procedure that takes a claim already in the literature and returns a "
    "categorical assessment of whether it persists after adjustment.")

rewrite(
    "Every model is an ordinary least squares fit",
    "Every model is an ordinary least squares fit with a ridge term of 1e-6 "
    "for numerical stability, on an intercept, the lineage indicators and, "
    "where present, the standardized marker. Lineage is entered as a full "
    "set of indicator columns beside the intercept rather than with a "
    "reference level, which the ridge term makes identifiable and which "
    "leaves the out-of-fold prediction unchanged. A lineage present only in "
    "a held-out fold takes the coefficient zero and is predicted at the "
    "intercept. No variable selection or tuning is performed. The quantity "
    "estimated is the marker's incremental out-of-fold predictive value over "
    "this encoding, and nothing in the procedure licenses a causal or "
    "clinical reading of it.")

rewrite(
    "Adjustment removes variance, so a hit can be lost",
    "Adjustment removes variance, so a hit can be lost because its effect "
    "was confounded or because the adjusted test had less power to detect "
    "it. These mean opposite things and must be separated before any "
    "attrition figure is reported. The drop in the test statistic factorizes "
    "exactly: the logarithm of the ratio of adjusted to unadjusted absolute "
    "t equals the logarithm of the effect ratio plus the logarithm of the "
    "inverse standard error ratio, the first term effect shrinkage and the "
    "second standard-error inflation.")

rewrite(
    "Alongside this we built a null in which confounding is absent",
    "Alongside this we built a null in which confounding is absent by "
    "construction. Dependency values are permuted within lineage strata, "
    "which destroys any gene-level signal while preserving the lineage "
    "structure of the data exactly, and a known effect is then planted on "
    "the real group indicator. Comparing the power of the two tests over a "
    "grid of planted effects gives the attrition that pure power loss "
    "predicts; attrition above that level is confounding. The calibration "
    "ran over six real group indicators, six planted effects and 300 "
    "permutations per cell.")

rewrite(
    "Three hold at a share of 0.80 or above",
    "Three hold at a share of 0.80 or above: afatinib and dacomitinib "
    "against ERBB2 expression, and crizotinib against ALK. The latter two "
    "also carry a lower bound above the survival margin, so Table 1 "
    "classifies them as surviving, but the substance of both is a masked "
    "claim, since neither has marginal support in the claimed direction and "
    "both run in that direction within lineages. CP724714 against ERBB2 "
    "falls just short at 0.72 and is reported as supporting; ponatinib "
    "against PDGFRA and AZD3759 against EGFR do not hold.")

rewrite(
    "The masked class was not anticipated in the design",
    "The masked class was not anticipated in the design and is the "
    "strongest argument for applying the procedure rather than relying on "
    "marginal analysis: a procedure that only deflates claims acts as a "
    "filter, while one that also recovers claims the marginal analysis "
    "rejects acts as a measurement instrument. The cases that hold are "
    "receptor tyrosine kinase inhibitors assayed against their own target's "
    "expression, and the mechanism is a sign reversal between components: "
    "ERBB2 and ALK are expressed in lineages that are not the most "
    "sensitive to their inhibitors, so the between-lineage and "
    "within-lineage components of the correlation have opposite signs and "
    "cancel in the marginal estimate. This is Simpson's paradox applied to "
    "a biomarker claim, and the remedy is the standard adjustment.")

rewrite(
    "Four recommendations follow",
    "Four recommendations follow. A reported marginal correlation between a "
    "marker and a response in a cell line panel should carry the increment "
    "over lineage, which costs one model fit. A null marginal correlation "
    "should not be read as refuting a claim without the within-lineage "
    "estimate. A classification should be reported with its stability "
    "across fold assignments, because at small effects the label moves. And "
    "a surviving claim should be checked for specificity against the rest "
    "of the compound panel.")

rewrite(
    "All analyses are associational and were performed",
    "All analyses are associational and were performed in immortalized cell "
    "lines, so they do not address whether any of these markers predicts "
    "response in patients. The estimand is incremental out-of-fold "
    "predictive value over a specified lineage encoding, which is neither "
    "causal validity nor clinical qualification, and the classification "
    "labels should be read in that sense. The 60 claims classified as "
    "inconclusive are unresolved at these margins rather than refuted. The "
    "scan's intervals come from a paired bootstrap of the analysis set with "
    "the fold assignment held fixed, so they carry sampling variability in "
    "the cell lines and not the fold split; Section 3.5 reports that "
    "separately, and the post hoc interval of Section 3.3 pools the two. "
    "Independent replication in a second pharmacogenomic panel was not "
    "performed in this study, so discovery and validation are not separated "
    "here; ten of the surviving compounds appear in the primary PRISM "
    "Repurposing screen and the cell lines shared with it were not checked, "
    "which makes that the natural next test rather than a result we report. "
    "Lineage is modeled as a one-hot encoding of the Oncotree lineage, "
    "which is coarse, and the surviving count depends on that choice: the "
    "post hoc finer encoding of Section 3.3 keeps six of the fifteen "
    "surviving pairs and absorbs crizotinib against ALK altogether. A finer "
    "encoding is also the harder test, since it spends degrees of freedom "
    "on groups of 15 models, and we report both rather than choose between "
    "them. The claim family tested, a drug against its own target's "
    "expression, is one of several shapes a biomarker claim takes; "
    "Supplementary Note 1 extends the test to variable transcripts against "
    "cytotoxics, where attrition is higher still, but neither shape settles "
    "what happens to the rest. Compound target annotation is taken from the "
    "release and not curated independently, so a mislabeled target produces "
    "a meaningless pair. The two margins are conventions, not derived "
    "quantities; Supplementary Table S1 reports counts across a five-fold "
    "range of them, and the ordering by increment does not depend on them. "
    "Finally, the survey of prior work reported in Section 1 rests on "
    "targeted literature searches rather than a systematic review, so we "
    "claim no exhaustive priority for the procedure.", tail=", space=14")

src = "\n".join(lines)

# ---- the two post hoc paragraphs, inside their format strings ------------
pairs = [
 ('"The two pairs reported as masked in substance were left without the three "\n'
  '  "checks in the frozen analysis, and we ran them afterwards. Everything in "\n'
  '  "this paragraph and the next is post hoc: no preregistration covers it, the "\n'
  '  "frozen scan is unchanged, and the counts reported above stand as "\n'
  '  "deposited. For crizotinib against ALK the masked classification arose in "\n'
  '  "{cz_free} of {nd} draws under free permutation of the marker and {cz_win} "\n'
  '  "of {nd} under permutation within lineage, and the observed increment "\n'
  '  "exceeded every draw of the stricter null, giving an empirical p of "\n'
  '  "{cz_p:.4f}. ',
  '"The two pairs reported as masked in substance carried none of the three "\n'
  '  "checks in the frozen analysis, so we ran them afterwards. This paragraph "\n'
  '  "and the next are post hoc: no preregistration covers them and the frozen "\n'
  '  "scan is unchanged. For crizotinib against ALK the masked classification "\n'
  '  "arose in {cz_free} of {nd} draws under free permutation of the marker and "\n'
  '  "{cz_win} of {nd} within lineage, with the increment above every draw of "\n'
  '  "the stricter null, an empirical p of {cz_p:.4f}. '),
 ('"leave-one-lineage-out jackknife is less reassuring for crizotinib. Only "\n'
  '  "{cz_nlin} lineages carry the 15 models the jackknife requires; the "\n'
  '  "increment stays positive in all {cz_nlin} drops, between {cz_lo:.4f} and "\n'
  '  "{cz_hi:.4f}, but the lower bound stays above zero in only {cz_ok} of them, "\n'
  '  "and dropping lymphoid lines alone takes the increment to {cz_min:.4f}. "',
  '"jackknife is less reassuring for crizotinib. Only {cz_nlin} lineages carry "\n'
  '  "the 15 models it requires; the increment stays positive in all "\n'
  '  "{cz_nlin} drops, between {cz_lo:.4f} and {cz_hi:.4f}, but its lower bound "\n'
  '  "clears zero in only {cz_ok}, and dropping lymphoid lines alone takes it to "\n'
  '  "{cz_min:.4f}. "'),
 ('"widen. Crizotinib against ALK does not hold there at all: on {cz_n} models "\n'
  '  "spread over {cz_g} disease groups its increment falls from {cz_c:.4f} to "\n'
  '  "{cz_f:.4f} with a lower bound of {cz_fl:.4f}, so the finer encoding "\n'
  '  "absorbs it. The claim it recovers is real at the lineage encoding and "\n'
  '  "fragile below it, and the surviving count should be read as specific to "\n'
  '  "the encoding named in the method."',
  '"widen. Crizotinib against ALK does not hold there: on {cz_n} models over "\n  "{cz_g} "\n'
  '  "disease groups its increment falls from {cz_c:.4f} to {cz_f:.4f}, lower "\n'
  '  "bound {cz_fl:.4f}. The claim is real at the lineage encoding and fragile "\n'
  '  "below it, and the surviving count should be read as specific to the "\n'
  '  "encoding named in the method."'),
]
for old, new in pairs:
    if old not in src:
        raise SystemExit("post hoc fragment not found: " + old[:60])
    src = src.replace(old, new, 1)

io.open(P, "w", encoding="utf-8").write(src)
print("trimmed again")
