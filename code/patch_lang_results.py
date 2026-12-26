"""Language revision, part 3: Results report results only."""
import json
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
LOG = []

def rep(old, new, note=""):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:80]
    s = s.replace(old, new, 1)
    LOG.append((" ".join(old.split()), " ".join(new.split()), note))

rep('''  f"pattern. In both the standard-error term has the wrong sign for a power "
  f"explanation: adjusted standard errors are about 3 percent smaller, "''',
    '''  f"pattern. In both the standard-error term is inconsistent with a power "
  f"explanation: adjusted standard errors are about 3 percent smaller, "''',
    "3.2: states the statistical direction instead of a judgment")

rep('''P("A minority of eliminated hits behaves differently. In the paralog "
  "screen 329 lost hits retained at least 80 percent of their effect, and "
  "in the genotype screen 840, where adjustment cost significance without "
  "materially changing the estimate.")''',
    '''P("In a minority of eliminated hits the estimate was retained while "
  "significance was lost: 329 lost hits in the paralog screen and 840 in "
  "the genotype screen retained at least 80 percent of their effect size.")''',
    "3.2: reports the result instead of describing behavior")

rep('''  "falls just short at 0.72; ponatinib "''',
    '''  "reaches 0.72, below the 0.80 threshold; ponatinib "''',
    "3.3: gives the value against the stated threshold")

rep('''P("The checks hold where they were run. Adding growth rate leaves the "''',
    '''P("Two covariate checks and both permutation nulls were applied to these "
  "cases. Adding growth rate leaves the "''',
    "3.3: names what was done instead of asserting that checks hold")

rep('''  "behaved the same way at {dc_p:.4f}.''',
    '''  "gave an empirical p of {dc_p:.4f}.''',
    "3.3: reports the statistic instead of a behavioral comparison")

rep('''  "pairs. Their intervals do not widen; the increments themselves fall, by a "
  "median factor of {ratio:.2f}, as confounding by disease within a lineage "
  "would predict. Crizotinib against ALK falls furthest, from {cz_c:.4f} to "''',
    '''  "pairs. Their intervals do not widen; the increments themselves decrease, "
  "by a median factor of {ratio:.2f}. Crizotinib against ALK shows the "
  "largest decrease, from {cz_c:.4f} to "''',
    "3.3: interpretation of the decrease moved to the Discussion")

rep('''  "disease groups. Section 3.8 reports both of these beside a third encoding "
  "and a nested interval; the surviving count should be read as specific to "
  "the encoding named in the method.".format(''',
    '''  "disease groups. Section 3.8 reports both of these beside a third encoding "
  "and a nested interval.".format(''',
    "3.3: how to read the count moved to the Discussion")

rep('''P("One registered secondary result had appeared to be a positive. A block "''',
    '''P("One registered secondary result was reported as a positive. A block "''',
    "3.6: states what was reported")

rep('''  "The result is therefore not reported as a surviving positive. Lineage adjustment does not detect this failure "
  "mode, and we recommend the panel-wide specificity check as its companion.")''',
    '''  "The result is therefore not reported as a surviving positive.")''',
    "3.6: the recommendation moved to the Discussion")

rep('''P("Its pipeline benchmark, seven drug and gene pairs frozen in advance as "
  "positive controls, recovered two at the registered 0.01 threshold, and "
  "no part of the present argument rests on it.")''',
    '''P("Its pipeline benchmark, seven drug and gene pairs frozen in advance as "
  "positive controls, recovered two at the registered 0.01 threshold.")''',
    "3.6: the statement about dependence moved to the Limitations")

rep('''  "expression, so the result is a property of marker-response claims in this "
  "panel rather than of expression markers alone.")''',
    '''  "expression.")''',
    "3.8: the generalization moved to the Discussion")

rep('''  "targets. These checks stress one dataset in several ways and do not "
  "replicate it, so their convergence is not independent confirmation.",
  space=14)''',
    '''  "targets.",
  space=14)''',
    "3.8: the statement about what convergence means moved to the Discussion")

rep('''    "Figure 1. What lineage adjustment does to a biomarker claim. (A) "''',
    '''    "Figure 1. Lineage adjustment of transcript-level biomarker claims. (A) "''',
    "Figure 1 legend: descriptive title")

open(p, "w", encoding="utf-8").write(s)
json.dump(LOG, open("/tmp/lang_log_results.json", "w"), indent=1)
print(f"{len(LOG)} results edits applied")
