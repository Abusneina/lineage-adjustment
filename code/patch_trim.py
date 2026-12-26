#!/usr/bin/env python3
"""Trim the manuscript to the Bioinformatics word limit.

Each replacement removes text that is duplicated elsewhere in the paper or in
the supplement. No result, number, caveat or limitation is dropped.
"""
import io
import re
import textwrap

P = "/mnt/project-files/paperb/build/code/13_manuscript.py"
src = io.open(P, encoding="utf-8").read()
lines = src.split("\n")


def para_bounds(anchor):
    """Line range of the P( ... ) call whose text contains anchor."""
    hit = [i for i, l in enumerate(lines) if anchor in l]
    if len(hit) != 1:
        raise SystemExit(f"anchor not unique ({len(hit)}): {anchor[:50]}")
    i = hit[0]
    while not lines[i].lstrip().startswith("P("):
        i -= 1
    depth = 0
    j = i
    while True:
        depth += lines[j].count("(") - lines[j].count(")")
        if depth <= 0 and j >= i:
            break
        j += 1
    return i, j


def rewrite(anchor, text, tail=""):
    i, j = para_bounds(anchor)
    body = " ".join(text.split())
    wrapped = textwrap.wrap(body, 70)
    out = ['P("' + wrapped[0] + ' "']
    for w in wrapped[1:-1]:
        out.append('  "' + w + ' "')
    out.append('  "' + wrapped[-1] + '"' + (tail or "") + ")")
    lines[i:j + 1] = out


# ----------------------------------------------------------- introduction
rewrite(
    "Running the test across an entire panel returned a class of result",
    "Running the test across an entire panel returned a class of result the "
    "design did not anticipate. Lineage does not only manufacture "
    "associations. In a small and pharmacologically coherent group of cases "
    "it conceals them, so that a marker with no marginal association adds "
    "substantial predictive value once lineage is in the model.")

# ------------------------------------------------------------ 2.4 screens
rewrite(
    "Genotype contrasts compare models carrying a hotspot mutation",
    "Section 3.2 applies the same adjustment to two classes of dependency "
    "association, reanalyzed on the 1,206 models carrying expression, copy "
    "number, mutation calls and gene effect together. Paralog-buffering "
    "contrasts follow De Kegel and Ryan (2019, 2021) in form: HGNC gene "
    "groups of 2 to 8 members supply the pairs, a model joins the "
    "low-partner group when the partner's expression falls in the bottom "
    "third of the panel, and the contrast is the difference in Chronos gene "
    "effect on the other family member. Genotype contrasts compare models "
    "carrying a hotspot mutation in one of 14 oncogenes, or a damaging "
    "mutation in one of 16 tumor suppressors, against the remainder. Both "
    "screens require at least 10 models on each side, and significance is a "
    "Welch t test with Benjamini-Hochberg control at 10 percent within each "
    "screen. The adjusted statistic is the same contrast computed on the "
    "residual of gene effect on the lineage indicators. These are "
    "reanalyses used to test the adjustment, not new dependency claims.")

# ------------------------------------------------------------------- 3.1
rewrite(
    "The third, BAY AKT1 against AKT3, runs opposite",
    "Fifteen of the 482 pairs are classified as surviving in all, the three "
    "outside the 157 having no marginal support in the claimed direction. "
    "Two of them, crizotinib against ALK and dacomitinib against ERBB2, also "
    "meet the masked condition and are classified as surviving only because "
    "Table 1 evaluates that condition first; both are reported with the "
    "masked cases in Section 3.3. The third, BAY AKT1 against AKT3, runs "
    "opposite to the claim and is reported with the reversed pairs there.")

# ------------------------------------------------------------------- 3.3
rewrite(
    "nulls were run on the four pairs the scan classified as masked",
    "The checks hold where they were run. Adding growth rate leaves the "
    "increments unchanged, and adding the expression of the compound's "
    "other named targets changes afatinib's from 0.056 to 0.052. The two "
    "permutation nulls were run on the four pairs the scan classified as "
    "masked: afatinib and CP724714 against ERBB2, ponatinib against PDGFRA "
    "and AZD3759 against EGFR. For each, the masked classification arose in "
    "none of 400 draws under either null, and the observed increment "
    "exceeded all 400 draws of the stricter one, an empirical p of 0.0025. "
    "The per-lineage detail follows the pharmacology: the ERBB2 cases are "
    "carried by breast and, for CP724714, by liver and esophagogastric "
    "lines (Figure 2A, 2B).")

# ------------------------------------------------------------------- 3.6
rewrite(
    "indeterminate classification is representative",
    "The claim that motivated the study is classified inconclusive rather "
    "than lineage-explained. The marginal association of the glutaminase to "
    "glutamine synthetase ratio with CB-839 response is in the claimed "
    "direction and significant at p of 0.005, but it explains 0.5 percent "
    "of the variance, and lineage itself returns a negative out-of-fold "
    "R-squared on this compound's panel. Neither the claim nor its lineage "
    "alternative predicts CB-839 response in these data, which is more "
    "informative than either a confirmed or a refuted association, and the "
    "indeterminate class covers 38 percent of the claims tested here.")

rewrite(
    "prespecified specificity test settles",
    "One registered secondary result had appeared to be a positive. A block "
    "of 225 measured metabolite pools predicted CB-839 response in an "
    "independent viability platform, adding 0.066 to cross-validated "
    "R-squared at p of 0.0006, with no effect on a second glutamine "
    "antagonist or on the functional readout. That study's own prespecified "
    "specificity test settles how to read it: fitted against 690 compounds "
    "on the same platform, the metabolite block reaches a "
    "Benjamini-Hochberg false discovery rate below 10 percent for 69 of "
    "them, while the one glutaminase inhibitor there sits at the 47th "
    "percentile of that distribution. A predictor that clears the bar for a "
    "tenth of an unrelated compound panel, and ranks near the median for "
    "the compound it was designed for, is more consistent with a general "
    "perturbation-response component than with compound-specific "
    "sensitivity, so the CB-839 result is not reported as a surviving "
    "positive. The comparison is a rank within the panel rather than a "
    "calibrated null, which random metabolite blocks of the same size would "
    "supply.")

rewrite(
    "Lineage adjustment does not detect that failure mode",
    "Lineage adjustment does not detect that failure mode. A marker can "
    "exceed the increment margin on one compound and still be no biomarker "
    "for it, if it exceeds the same margin on a tenth of every other "
    "compound in the panel. Fitting a claimed marker against the whole "
    "compound panel and reporting where the compound of interest ranks "
    "costs one pass over the data, and we recommend it as the companion "
    "check.")

rewrite(
    "One limitation of that study bears on the test. Its pipeline benchmark, ",
    "One limitation of that study bears on the test. Its pipeline "
    "benchmark, seven drug and gene pairs frozen in advance as positive "
    "controls, recovered two at the registered 0.01 threshold, and no part "
    "of the present argument rests on it: the evidence that the procedure "
    "detects signal is the 15 surviving pairs, the SLFN11 claims of Section "
    "3.1 and the separation of the BCL-2 compounds in Section 3.4.")

# ------------------------------------------------------------- discussion
rewrite(
    "Two analyses argue against the alternative explanation",
    "Among drug-target expression claims with marginal statistical support "
    "in a large cell line panel, 54 percent are attributable to lineage and "
    "8 percent retain predictive value beyond it, with the remaining 38 "
    "percent unresolved at the stated margins. These proportions describe "
    "this claim family under these margins and should not be extrapolated "
    "to other biomarker classes. Two analyses argue against the alternative "
    "explanation, that adjustment is simply costing power: standard errors "
    "contract under adjustment rather than inflate, and in a null built to "
    "contain no confounding the adjusted test is as powerful as the "
    "unadjusted one. A marker that adds incremental value may still be a "
    "proxy for copy number, mutation, subtype or growth rate, and a marker "
    "attributed to lineage may still be a legitimate lineage-restricted "
    "biomarker.")

rewrite(
    "The same explanation covers each inverted pair",
    "The same explanation covers each inverted pair: the marker is "
    "informative inside the tissue where the drug's target does the work "
    "and uninformative outside it. Dacomitinib has been profiled directly, "
    "with HER2-amplified breast lines far more likely to respond and HER2 "
    "transcript quantitatively associated with response (Kalous et al., "
    "2012), which our breast-restricted estimates reproduce. ALK adds a "
    "second mechanism, since crizotinib inhibits neuroblastoma lines "
    "carrying R1275Q-mutated or amplified wild-type ALK while F1174L lines "
    "are resistant through increased affinity for ATP (Bresler et al., "
    "2011), so expression predicts response only once the variant is held "
    "fixed.", tail=", space=8")

src2 = "\n".join(lines)
old_tail = ('  f"claims carried by lineage outnumber claims that add predictive value by "\n'
            '  f"about seven to one. That ratio describes this claim family at these "\n'
            '  f"margins and is not an estimate of a population proportion; the 60 "\n'
            '  f"inconclusive claims are unresolved rather than refuted.")')
new_tail = ('  f"those carried by lineage outnumber those that add predictive value by "\n'
            '  f"about seven to one, a ratio specific to this claim family at these "\n'
            '  f"margins; the 60 inconclusive claims are unresolved rather than "\n'
            '  f"refuted.")')
if old_tail not in src2:
    raise SystemExit("3.1 tail not found")
src2 = src2.replace(old_tail, new_tail, 1)

io.open(P, "w", encoding="utf-8").write(src2)
print("trimmed")
