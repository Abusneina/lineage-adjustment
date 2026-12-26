"""Language revision, part 5: Conclusions and remaining loose verbs."""
import json
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
LOG = []

def rep(old, new, note=""):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:80]
    s = s.replace(old, new, 1)
    LOG.append((" ".join(old.split()), " ".join(new.split()), note))

rep('''  "measured, a minority hold after adjustment, and a further group is "
  "concealed by lineage and appears only once it is adjusted for. The "
  "test costs one additional least squares fit over the analysis a panel "
  "already runs, so a lineage-adjusted estimate, reported with its "
  "interval and the encoding it used, can accompany every marginal "
  "correlation drawn from such a panel.")''',
    '''  "measured, a minority retain predictive value after adjustment, and a "
  "further group is concealed by lineage and is detected only once lineage "
  "is adjusted for. The test requires one additional least squares fit "
  "beyond the analysis already performed on such a panel, so a "
  "lineage-adjusted estimate, reported with its interval and the encoding "
  "used, can accompany every marginal correlation drawn from it.")''',
    "Conclusions: panels do not run analyses, and hold is replaced by the "
    "defined outcome")

open(p, "w", encoding="utf-8").write(s)
json.dump(LOG, open("/tmp/lang_log_concl.json", "w"), indent=1)
print(f"{len(LOG)} conclusions edits applied")
