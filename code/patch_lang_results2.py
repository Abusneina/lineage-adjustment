"""Language revision, part 7: interpretation left in Results, and paragraph order."""
import json
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
LOG = []

def rep(old, new, note=""):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:80]
    s = s.replace(old, new, 1)
    LOG.append((" ".join(old.split()), " ".join(new.split()), note))

# 3.3: an uncited statement about the literature, which the Discussion
# already carries with its citation
rep('''P("Crizotinib against ALK is the largest of these estimates. ALK expression "
  "and rearrangement are established biomarkers of crizotinib response, yet "
  "the marginal correlation across the panel is absent, and the association "
  "appears only once lineage is in the model.")''',
    '''P("Crizotinib against ALK is the largest of these estimates. Its marginal "
  "correlation across the panel is absent and the association appears only "
  "once lineage is in the model.")''',
    "3.3: the uncited claim about established biomarkers is removed from "
    "Results; the Discussion states it with its citation")

rep('''  "all 400 draws of the stricter one, an empirical p of 0.0025. The "
  "per-lineage detail follows the pharmacology: the ERBB2 cases are carried "
  "by breast and, for CP724714, by liver and esophagogastric lines (Figure "
  "2A, 2B).")''',
    '''  "all 400 draws of the stricter one, an empirical p of 0.0025. In the "
  "per-lineage estimates the ERBB2 cases are carried by breast and, for "
  "CP724714, by liver and esophagogastric lines (Figure 2A, 2B).")''',
    "3.3: reports where the signal sits instead of interpreting it")

# 3.6: the interpretation of the specificity test moves to the Discussion
rep('''  "the positive come from different panels, so the comparison is indicative "
  "and not a direct control, and it is more consistent with a general "
  "perturbation-response component than with compound-specific sensitivity. "
  "The result is therefore not reported as a surviving positive.")''',
    '''  "the positive come from different panels, so the comparison is indicative "
  "and not a direct control. The result is therefore not reported as a "
  "surviving positive.")''',
    "3.6: the reading of the specificity test moves to the Discussion")

# 3.8: Results report the measurement, Limitations draw the conclusion
rep('''  "is not a degrees-of-freedom cost. Second, a second pharmacogenomic panel cannot "
  "adjudicate these claims, because lineage alone explains a median "
  "out-of-fold R-squared of 0.146 here against -0.042 in the primary PRISM "
  "Repurposing screen.''',
    '''  "is not a degrees-of-freedom cost. Second, lineage alone explains a median "
  "out-of-fold R-squared of 0.146 in this panel against -0.042 in the "
  "primary PRISM Repurposing screen, so the second panel carries almost no "
  "lineage structure for the test to adjust for.''',
    "3.8: states the measured difference in place of the conclusion drawn "
    "from it, which Section 4.1 states")

# Discussion: the ALK sentence belongs with the pair it extends, before the
# recommendations
rep('''  "breast-restricted estimates reproduce.")
P("Four recommendations follow.''',
    '''  "breast-restricted estimates reproduce. ALK adds a second mechanism, since "
  "crizotinib inhibits neuroblastoma lines carrying R1275Q-mutated or "
  "amplified wild-type ALK while F1174L lines resist through increased "
  "affinity for ATP (Bresler et al., 2011), so expression predicts response "
  "only once the variant is held fixed.")
P("Four recommendations follow.''',
    "Discussion: the ALK mechanism joins the paragraph it extends")

rep('''  "unrelated compounds, the failure mode identified in Section 3.6.")
P("ALK adds a second mechanism, since "
  "crizotinib inhibits neuroblastoma lines carrying R1275Q-mutated or "
  "amplified wild-type ALK while F1174L lines resist through increased "
  "affinity for ATP (Bresler et al., 2011), so expression predicts response "
  "only once the variant is held fixed.", space=8)''',
    '''  "unrelated compounds, the failure mode identified in Section 3.6. There "
  "the metabolite block that predicted response to a glutaminase inhibitor "
  "cleared the same threshold for 69 of 690 compounds, which is more "
  "consistent with a general perturbation-response component than with "
  "compound-specific sensitivity.", space=8)''',
    "Discussion: carries the reading of the specificity test taken out of "
    "Section 3.6, in the recommendation it supports")

open(p, "w", encoding="utf-8").write(s)
json.dump(LOG, open("/tmp/lang_log_results2.json", "w"), indent=1)
print(f"{len(LOG)} edits applied")
