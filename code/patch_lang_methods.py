"""Language revision, part 2: Methods, including the model equations."""
import json
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
LOG = []

def rep(old, new, note=""):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:80]
    s = s.replace(old, new, 1)
    LOG.append((" ".join(old.split()), " ".join(new.split()), note))

# 2.2: define the three models explicitly and use L
rep('''P("Let y be the response, standardized within drug, x the claimed marker, and "
  "L a one-hot encoding of lineage. All model fitting is five-fold "
  "cross-validated, and every R-squared is computed from pooled out-of-fold "
  "predictions, so a predictor with no incremental information scores at or "
  "below "
  "zero.")''',
    '''P("Let y be the response, standardized within drug, x the claimed marker "
  "and L a one-hot encoding of lineage. Three models are fitted: y on L, y "
  "on x, and y on L and x together. Writing R2(.) for the coefficient of "
  "determination computed from pooled out-of-fold predictions, the quantity "
  "estimated is the increment D = R2(L, x) - R2(L). All model fitting is "
  "five-fold cross-validated, so a predictor that adds no out-of-fold "
  "predictive value yields an increment at or below zero.")''',
    "Methods 2.2: gives the three models and defines the increment, so L is used")

rep('''  "out-of-fold predictive value over this encoding, and nothing in the "
  "procedure licenses a causal or clinical reading of it.")''',
    '''  "out-of-fold predictive value over this encoding. The procedure supports "
  "no causal or clinical interpretation of that quantity.")''',
    "Methods 2.2: removes the banned quantifier and the licensing metaphor")

# Table 1 cell
rep('''        "Nothing to explain"],''',
    '''        "No marginal association to explain"],''',
    "Table 1: replaces the banned quantifier with the condition itself")

# 2.5
rep('''  "it. These mean opposite things and must be separated before any "''',
    '''  "it. These two explanations have different implications and must be "
  "separated before any "''',
    "Methods 2.5: states the distinction instead of calling it an opposition")

# 2.6
rep('''  "association. The second is the stricter test, because it asks whether "
  "lineage structure alone can reproduce the classification.''',
    '''  "association. The second is the stricter test, since it establishes "
  "whether lineage structure alone reproduces the classification.''',
    "Methods 2.6: replaces the conversational construction")

# 2.7
rep('''  "amendment before any score was read.''',
    '''  "amendment entered before any result was computed.''',
    "Methods 2.7: states what was fixed, without the reading metaphor")

# 2.8
rep('''  "pairs; because a claim that ought to fall shrinks under any adjustment "
  "that works, we added a null with a known answer, planting a signal "
  "built from the part of the marker orthogonal to lineage.''',
    '''  "pairs. Because a confounded claim loses significance under any adjustment "
  "that removes variance, we added a null with a known expected outcome, "
  "planting a signal built from the part of the marker orthogonal to "
  "lineage.''',
    "Methods 2.8: states the statistical reason rather than what a claim ought to do")

open(p, "w", encoding="utf-8").write(s)
json.dump(LOG, open("/tmp/lang_log_methods.json", "w"), indent=1)
print(f"{len(LOG)} methods edits applied")
