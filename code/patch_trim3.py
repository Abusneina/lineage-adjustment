#!/usr/bin/env python3
"""Third trim pass: remove duplicated passages, keeping every number."""
import io
import textwrap

P = "/mnt/project-files/paperb/build/code/13_manuscript.py"
lines = io.open(P, encoding="utf-8").read().split("\n")


def bounds(anchor):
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
    return i, j


def rewrite(anchor, text, tail=""):
    i, j = bounds(anchor)
    w = textwrap.wrap(" ".join(text.split()), 70)
    out = ['P("' + w[0] + ' "'] + ['  "' + x + ' "' for x in w[1:-1]]
    out.append('  "' + w[-1] + '"' + tail + ")")
    lines[i:j + 1] = out


def drop(anchor):
    i, j = bounds(anchor)
    del lines[i:j + 1]


# 3.6: this paragraph is the Discussion's fourth recommendation, stated twice.
drop("Lineage adjustment does not detect that failure mode")

# 3.6: fold the companion-check point into the paragraph it belongs to.
rewrite(
    "specificity test settles how to read it",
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
    "supply. Lineage adjustment does not detect this failure mode, and we "
    "recommend the panel-wide specificity check as its companion.")

# 3.2: the closing sentence restates the paragraph's own first two.
rewrite(
    "A minority of eliminated hits behaves differently",
    "A minority of eliminated hits behaves differently. In the paralog "
    "screen 329 lost hits retained at least 80 percent of their effect, and "
    "in the genotype screen 840. For these, adjustment cost statistical "
    "significance without materially changing the estimate, and they are "
    "candidates for re-evaluation as more cell line models become "
    "available.")

# 3.1: the chromatin illustration keeps its numbers in fewer words.
rewrite(
    "The claims explained by lineage are concentrated",
    "The claims explained by lineage are concentrated among tool compounds "
    "against chromatin targets. BRD4 against bromosporine, SMARCA2 and "
    "SMARCA4 against PFI3, EZH2 against GSK343 and DOT1L against SGC0946 "
    "each show marginal correlations between -0.22 and -0.25 at p below "
    "1e-8, and each adds less than 0.006 to out-of-fold R-squared once "
    "lineage is present.")

# 2.8: the design of the robustness analyses, without the result detail that
# Section 3.7 and Supplementary Note 1 carry.
rewrite(
    "Four further analyses test the procedure rather than apply it",
    "Four further analyses test the procedure rather than apply it, and all "
    "are exploratory. The test was run on five standard cytotoxics against "
    "the 1,000 most variable transcripts, 5,000 pairs in all, with "
    "vinorelbine in place of vincristine, which release 8.5 does not carry. "
    "The lineage indicator was replaced by the leading principal components "
    "of the expression matrix, computed on the 2,000 most variable "
    "transcripts and taken 5, 10 and 20 at a time, on all 482 pairs; "
    "because a claim that ought to fall shrinks under any adjustment that "
    "works, we added a null with a known answer, planting a signal built "
    "from the part of the marker orthogonal to lineage at three sizes in "
    "the first 100 pairs, 66 of which yielded a usable orthogonal "
    "component. The masked-class test was repeated dropping one lineage at "
    "a time, every lineage with at least 15 models in turn. The breast "
    "lines were split by receptor status as annotated in Model.csv, which "
    "is receptor status and not a PAM50 call.")

# 3.7: the same four analyses, reported in fewer words.
rewrite(
    "Four analyses test the procedure rather than apply it",
    "Four analyses test the procedure rather than apply it; Supplementary "
    "Note 1 reports them in full. The attrition is not peculiar to "
    "target-expression claims: on 5,000 pairs of five standard cytotoxics "
    "with the 1,000 most variable transcripts it runs at 99.6 percent "
    "(Figure S1). Principal components of the expression matrix, in place "
    "of the lineage indicator, keep 5 to 10 of the 15 survivors where "
    "lineage keeps 13, and recover only 76 to 84 percent of a signal "
    "planted orthogonal to lineage that no correct adjustment should shrink "
    "(Figure S2). Dropping one lineage at a time leaves every masked "
    "increment positive across all 83 drops (Figure S3), and splitting "
    "breast by receptor status places the ERBB2 correlation in the "
    "HER2-positive group without dissolving it, though at roughly 45 "
    "labelled models the intervals include zero (Figure S4). Varying the "
    "marginal threshold over a fifty-fold range leaves the surviving set "
    "unchanged, and varying the two margins over a five-fold range moves "
    "the surviving count among the 157 claims from 16 to 4, the "
    "inconclusive class absorbing the difference (Supplementary Table S1).")

# Data availability: same content, fewer words.
rewrite(
    "All primary data are public: DepMap Public 26Q3",
    "All primary data are public: DepMap Public 26Q3 and the Genomics of "
    "Drug Sensitivity in Cancer release 8.5 fitted dose response. The "
    "analysis code, the result tables for all 482 pairs with their q values "
    "and the threshold-sensitivity table behind Supplementary Table S1, and "
    "the scripts that reproduce every figure are at "
    "https://github.com/Abusneina/lineage-adjustment under an MIT license, "
    "archived at Zenodo (DOI [to be inserted on deposit]). The "
    "preregistration of the worked example is public at "
    "https://osf.io/yqv85 (DOI 10.17605/OSF.IO/YQV85), with its dated "
    "amendment record and its declaration of prior exposure.")

io.open(P, "w", encoding="utf-8").write("\n".join(lines))
print("trimmed a third time")
