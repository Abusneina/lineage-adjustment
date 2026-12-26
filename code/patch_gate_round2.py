"""Gate round 2: science corrections, call-out values and figurative wording."""
import json
LOG = []

def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for old, new, note in pairs:
        assert old in s, f"NOT FOUND in {path}: " + " ".join(old.split())[:70]
        s = s.replace(old, new, 1)
        LOG.append((path.split("/")[-1], " ".join(old.split()),
                    " ".join(new.split()), note))
    open(path, "w", encoding="utf-8").write(s)

edit("code/13_manuscript.py", [
 # A1 the encoding series counts two masked pairs
 ('''  "the surviving count runs 12, 9, 11, 11, 7 and 7 on a fresh fold draw "
  "(Figure 3A), and five pairs hold at every level, over four distinct "
  "compounds (Figure 3B). "''',
  '''  "the count meeting the survival condition runs 12, 9, 11, 11, 7 and 7 on "
  "a fresh fold draw (Figure 3A). Those counts include afatinib against "
  "ERBB2, which meets the condition at every level, and CP724714 against "
  "ERBB2 at one level, both of which the frozen scan classifies as masked, "
  "so they are counted here but are not among the 15 surviving pairs of "
  "Table 1. Five of those 15 meet the condition at every level, over four "
  "distinct compounds (Figure 3B). "''',
  "3.8: states that the encoding series counts two pairs the frozen scan "
  "classifies as masked, which is why panel B does not add up to panel A"),

 # A2 power loss is a mean over six indicators
 ('''  "almost identical power: 0.609 against 0.574 at the smallest effect tested, "
  "and indistinguishable from a planted effect of 0.10 upward. Predicted "
  "attrition from power alone is 5 percent at the smallest effect and "
  "0.6 percent or less at every larger effect, against the 75 and 92 "
  "percent observed.")''',
  '''  "almost identical power at the smallest effect tested, 0.609 against "
  "0.574 averaged over the six indicators, and the two agree from a planted "
  "effect of 0.10 upward. Averaged the same way, the attrition predicted "
  "from power alone is 5.7 percent at the smallest effect and 0.6 percent "
  "or less at every larger one, against the 75 and 92 percent observed. The "
  "mean conceals a spread: at the smallest effect the loss runs from none "
  "for the NFE2L2 hotspot indicator to 17.7 percent for the KRAS hotspot "
  "indicator, so a power explanation is excluded on average and not for "
  "every indicator separately.")''',
  "3.2: gives the figure as a mean over six indicators and reports the "
  "largest single loss, 17.7 percent for the KRAS hotspot indicator"),

 ('''  "confounding the adjusted test is as powerful as the unadjusted one.")''',
  '''  "confounding the adjusted test has the same power as the unadjusted one "
  "on average across six indicators, with a loss of up to 17.7 percent on "
  "one of them at the smallest effect.")''',
  "Discussion: the power statement carries the spread behind the mean"),

 # A3 the renumbering left one wrong reference
 ('''  "and Supplementary Note 2 reports it. Splitting breast by the "''',
  '''  "and Supplementary Note 1 reports it. Splitting breast by the "''',
  "3.7: the crizotinib jackknife is in Supplementary Note 1, not Note 2"),

 # A4 the triple-negative statement is untrue for dacomitinib
 ('''  "way. The within-breast correlation of {:+.2f} to {:+.2f} sits in the "
  "HER2-positive group and is near zero in the triple-negative group, and "''',
  '''  "way. The within-breast correlation runs from {:+.2f} to {:+.2f} in the "
  "HER2-positive group and is weaker in the triple-negative group, where it "
  "runs from +0.06 to -0.30, and "''',
  "3.7: replaces near zero, which is untrue for dacomitinib at -0.17, with "
  "the measured range in the triple-negative group"),

])

# A5, done separately because the surrounding text differs
s = open("code/13_manuscript.py", encoding="utf-8").read()
o = ('  "pairs. Because a confounded claim loses significance under any adjustment "\n'
     '  "that removes variance, we added a null with a known expected outcome, "')
n = ('  "pairs. A claim can lose significance under an adjustment for reasons "\n'
     '  "other than confounding, so we added a null with a known expected "\n'
     '  "outcome, "')
assert o in s
s = s.replace(o, n, 1)
LOG.append(("13_manuscript.py", " ".join(o.split()), " ".join(n.split()),
            "2.8: drops a general claim that does not hold, and states the "
            "reason the planted null was added"))
open("code/13_manuscript.py", "w", encoding="utf-8").write(s)

json.dump(LOG, open("/tmp/gate2_log.json", "w"), indent=1)
print(f"{len(LOG)} edits applied")
