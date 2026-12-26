#!/usr/bin/env python3
"""Round 2b: wording fixes and the trim back under 5,000 words."""
import io, textwrap
M = "/mnt/project-files/paperb/build/code/13_manuscript.py"
lines = io.open(M, encoding="utf-8").read().split("\n")

def bounds(anchor):
    hit = [i for i, l in enumerate(lines) if anchor in l]
    if len(hit) != 1:
        raise SystemExit(f"anchor not unique ({len(hit)}): {anchor[:60]}")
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
    w = textwrap.wrap(" ".join(text.split()), 70, break_on_hyphens=False)
    out = ['P("' + w[0] + ' "'] + ['  "' + x + ' "' for x in w[1:-1]]
    out.append('  "' + w[-1] + '"' + tail + ")")
    lines[i:j + 1] = out

# Introduction: drop the sentence the next paragraph answers anyway
rewrite("The large cancer cell line panels have become",
    "The large cancer cell line panels have become the default proving "
    "ground for molecular biomarkers. A gene's expression is correlated "
    "against a drug's half-maximal inhibitory concentration across several "
    "hundred lines, and the pairing enters the literature as a candidate "
    "predictor of response.")

# 2.8: the design of the robustness analyses, without the detail Note 1 holds
rewrite("Four further analyses test the procedure rather than apply it",
    "Four further analyses test the procedure rather than apply it, and all "
    "are exploratory. The test was run on five standard cytotoxics against "
    "the 1,000 most variable transcripts, 5,000 pairs in all, with "
    "vinorelbine in place of vincristine, which release 8.5 does not carry. "
    "The lineage indicator was replaced by the leading principal components "
    "of the expression matrix, taken 5, 10 and 20 at a time, on all 482 "
    "pairs; because a claim that ought to fall shrinks under any adjustment "
    "that works, we added a null with a known answer, planting a signal "
    "built from the part of the marker orthogonal to lineage. The "
    "masked-class test was repeated dropping one lineage at a time, and the "
    "breast lines were split by receptor status as annotated in Model.csv, "
    "which is receptor status and not a PAM50 call.")

# 3.2: the closing paragraph, tightened
rewrite("A minority of eliminated hits behaves differently",
    "A minority of eliminated hits behaves differently. In the paralog "
    "screen 329 lost hits retained at least 80 percent of their effect, and "
    "in the genotype screen 840, where adjustment cost significance without "
    "materially changing the estimate.")

# 3.6: the benchmark, in one sentence
rewrite("One limitation of that study bears on the test",
    "Its pipeline benchmark, seven drug and gene pairs frozen in advance as "
    "positive controls, recovered two at the registered 0.01 threshold, and "
    "no part of the present argument rests on it.")

# Discussion: the mechanism, tightened
rewrite("The masked class was not anticipated in the design",
    "The masked class was not anticipated in the design and is the "
    "strongest argument for applying the procedure rather than relying on "
    "marginal analysis: a procedure that only deflates claims acts as a "
    "filter, while one that also recovers claims the marginal analysis "
    "rejects acts as a measurement instrument. The cases that hold are "
    "receptor tyrosine kinase inhibitors assayed against their own target's "
    "expression, and the mechanism is a sign reversal between components: "
    "ERBB2 is expressed in lineages that are not the most sensitive to its "
    "inhibitors, so the between-lineage and within-lineage components of "
    "the correlation have opposite signs and cancel in the marginal "
    "estimate. This is Simpson's paradox applied to a biomarker claim.")

src = "\n".join(lines)

# 3.3: plainer wording, and the count inside the claim family
subs = [
 ('"fall, by a median factor of {ratio:.2f} on the surviving pairs, which "\n'
  '  "is what confounding by disease inside a lineage looks like. Crizotinib "',
  '"fall, by a median factor of {ratio:.2f} on the surviving pairs, as "\n'
  '  "confounding by disease within a lineage would predict. Crizotinib "'),
 ('"pairs still surviving: nutlin-3a against MDM2, sapitinib and AZD8931 "',
  '"pairs, 5 of the 12 inside the claim family, still surviving: nutlin-3a "\n'
  '  "against MDM2, sapitinib and AZD8931 "'),
]
for old, new in subs:
    if old not in src:
        raise SystemExit("not found: " + old[:60])
    src = src.replace(old, new, 1)

io.open(M, "w", encoding="utf-8").write(src)
print("patched")
