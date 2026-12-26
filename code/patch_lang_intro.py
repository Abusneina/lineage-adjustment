"""Language revision, part 1: Introduction."""
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
LOG = []

def rep(old, new, note=""):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:80]
    s = s.replace(old, new, 1)
    LOG.append((" ".join(old.split()), " ".join(new.split()), note))

rep('''P("It also has a structural weakness that is simple to state. Tissue "''',
    '''P("These associations are open to confounding by tissue lineage. Tissue "''',
    "Introduction: states the weakness instead of announcing it")

rep('''P("The problem is known in outline, and conditioning a panel on a "''',
    '''P("Conditioning a panel on a "''',
    "Introduction: drops the conversational opening")

rep('''  "annotation reaches the same premise from another direction, reporting "''',
    '''  "annotation supports the same premise, reporting "''',
    "Introduction: replaces the directional figure of speech")

rep('''  "metabolic gene is a poor guide to whether a cell depends on it "''',
    '''  "metabolic gene predicts dependency on it weakly "''',
    "Introduction: states the finding instead of evaluating it")

rep('''P("We set out such a test and apply it at panel scale. It is deliberately "
  "simple, because a procedure meant to be reused has to be auditable: "
  "out-of-fold cross-validation, a one-hot lineage design, a paired "
  "bootstrap, and a stated margin. Its output is a classification, not a p "
  "value, because the question a reader of a biomarker claim requires "
  "answered is categorical. The classification states what may be attributed "
  "to the gene: whether its expression carries information about the "
  "response beyond the lineage of the lines, whether lineage accounts for "
  "the association, or whether lineage conceals one.")''',
    '''P("We define such a test and apply it across the panel. To keep the "
  "procedure auditable and reusable, it uses only out-of-fold "
  "cross-validation, a one-hot lineage design, a paired bootstrap and two "
  "margins fixed in advance. Its output is a classification rather than a p "
  "value, since the quantity at issue is categorical: whether the marker's "
  "expression retains predictive value for the response beyond the lineage "
  "of the lines, whether lineage accounts for the association, or whether "
  "lineage conceals one.")''',
    "Introduction: describes the procedure instead of defending it, and "
    "corrects one margin to two")

open(p, "w", encoding="utf-8").write(s)
import json
json.dump(LOG, open("/tmp/lang_log_intro.json", "w"), indent=1)
print(f"{len(LOG)} introduction edits applied")
