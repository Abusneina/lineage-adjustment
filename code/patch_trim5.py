#!/usr/bin/env python3
"""Fifth pass: align Section 2.6 with the post hoc nulls and finish the trim."""
import io, textwrap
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

# 2.6: the two pairs now have the nulls, run post hoc.
rewrite("Fold assignment moves the estimate",
    "Fold assignment moves the estimate, and a method paper has to say by "
    "how much. Each reported pair was retested under 60 independent fold "
    "assignments, and we report the share of runs giving each "
    "classification. For the masked cases we added two further nulls built "
    "on the real marker and response vectors: the marker permuted freely, "
    "and the marker permuted within lineage, which keeps its "
    "between-lineage structure exactly and removes any within-lineage "
    "association. The second is the stricter test, because it asks whether "
    "lineage structure alone can fake the classification. Each ran 400 "
    "times per case, on the four pairs the scan classified as masked. The "
    "two pairs that meet the masked condition but clear the survival margin "
    "were outside that frozen set; Section 3.3 reports the same two nulls "
    "for them, run post hoc after review.")

# 2.7: the registration, without the detail Section 3.6 repeats.
rewrite("A preregistered study of glutaminase dependence",
    "A preregistered study of glutaminase dependence provides the worked "
    "example (OSF registration yqv85, DOI 10.17605/OSF.IO/YQV85). It asked "
    "whether a transcript-level readout of the glutamine pathway predicts "
    "glutaminase dependence or glutaminase-inhibitor response, with "
    "hypotheses, outcomes, covariates, equivalence margins and the analysis "
    "set fixed in advance, and every design change entered as a dated "
    "amendment before any score was read. The premise under test, that the "
    "balance of glutaminase to glutamine synthetase sets sensitivity, rests "
    "on single-cell-line work (Park et al., 2022; Tambay et al., 2025). Its "
    "results are reported as registered.")

# Introduction: the structural weakness, stated once.
rewrite("It also has a structural weakness",
    "It also has a structural weakness that is easy to state and easy to "
    "overlook. Tissue lineage is itself a powerful predictor of drug "
    "response, as the pharmacogenomic landscape of the Genomics of Drug "
    "Sensitivity in Cancer panel showed directly (Iorio et al., 2016), and "
    "it is the strongest determinant of which genes a cell expresses. Any "
    "marker whose expression tracks lineage will therefore correlate with "
    "the response to any drug whose activity tracks lineage, with no causal "
    "relation between the two. The correlation and its p value are computed "
    "correctly; the claim built on them may still be empty.")

io.open(P, "w", encoding="utf-8").write("\n".join(lines))
print("fifth pass done")
