#!/usr/bin/env python3
"""Fourth trim pass to reach the word limit. Numbers and caveats all stay."""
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

rewrite("One limitation of that study bears on the test",
    "One limitation of that study bears on the test. Its pipeline benchmark, "
    "seven drug and gene pairs frozen in advance as positive controls, "
    "recovered two at the registered 0.01 threshold, and no part of the "
    "present argument rests on it.")

rewrite("Expression, copy number, somatic mutation calls",
    "Expression, copy number, somatic mutation calls, cell line annotation "
    "and CRISPR gene effect come from DepMap Public 26Q3. Gene effect is the "
    "Chronos score, whose bias behavior has been benchmarked against "
    "alternatives (Vinceti et al., 2024). Drug response is the natural "
    "logarithm of the half-maximal inhibitory concentration from the "
    "Genomics of Drug Sensitivity in Cancer release 8.5 fitted dose "
    "response, with GDSC2 preferred and GDSC1 used where a compound appears "
    "only there. Sanger identifiers are mapped to DepMap models through the "
    "model annotation file, and fibroblast and engineered lines are "
    "excluded. The dependency analyses use the 1,206 models carrying "
    "expression, copy number, mutation calls and gene effect together; the "
    "drug analyses use every model with the compound and the marker, between "
    "248 and 719 lines per compound.")

rewrite("Six compounds in the panel are annotated against BCL2",
    "Six compounds in the panel are annotated against BCL2, and they "
    "separate on biomarker behavior alone (Figure 2C). The three BH3 "
    "mimetics that bind BCL2 with high affinity all survive: ABT-737 with "
    "an increment of 0.140, navitoclax 0.130, and venetoclax 0.103. Of "
    "these, only venetoclax is BCL2-selective; ABT-737 and navitoclax also "
    "inhibit BCL-XL and BCL-W, so the class the test recovers is defined by "
    "engagement of BCL2 at high affinity rather than by selectivity for it. "
    "Sabutoclax and TW-37, both characterized as promiscuous BCL-2 family "
    "binders, are classified lineage explained, with increments of -0.000 "
    "and -0.004 despite marginal correlations of -0.30 and -0.27 at p below "
    "1e-15, and obatoclax shows no association. The test was given no "
    "compound annotation and separated the two groups from the response "
    "data alone, the strongest single piece of evidence here that its "
    "output corresponds to pharmacological structure rather than to "
    "artifacts of the fitting procedure.")

io.open(P, "w", encoding="utf-8").write("\n".join(lines))
print("trimmed a fourth time")
