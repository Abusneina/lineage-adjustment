"""Corrections found when re-reading the 2026-12-25_1522 build."""
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
E = [
# 1. heading damaged by the previous automated edit
('''doc.add_heading("3.2 Confounding, not lost power, accounts for the "
                "precision", level=2)''',
 '''doc.add_heading("3.2 Confounding, not lost power, accounts for the "
                "attrition", level=2)'''),
# 2. PARP1 and PRISM: two replicate, one fails, one is inconclusive
('''  "lower bound falls to 0.004. The four PARP1 claims move together across "
  "three checks: they are the only surviving pairs that replicate in PRISM, "
  "none is corroborated by the dependency readout, and all fall under the "
  "finer encoding. Taken together these question what PARP1 expression "''',
 '''  "lower bound falls to 0.004. The four PARP1 claims behave alike on two of "
  "the three checks: none is corroborated by the dependency readout and all "
  "fall under the finer encoding. In the second panel they divide, with "
  "niraparib and talazoparib replicating, rucaparib failing and olaparib "
  "inconclusive, and they are the only surviving pairs that replicate there "
  "at all. Taken together these question what PARP1 expression "'''),
# 3. the replication counts belong in the main text
('''  "Repurposing screen, and an independent dependency readout corroborates 8 "
  "of the 14 testable surviving pairs while leaving all four PARP1 claims "
  "flat.''',
 '''  "Repurposing screen. Of the 15 surviving pairs, nine were matched and "
  "tested in that panel: two replicate, four fail and three are "
  "inconclusive, while six carry no matched compound. An independent "
  "dependency readout corroborates 8 of the 14 testable surviving pairs "
  "while leaving all four PARP1 claims flat.'''),
# 5. the introduction should not assert what the field routinely does
('''P("It also has a structural weakness that is readily stated and routinely "
  "disregarded.''',
 '''P("It also has a structural weakness that is simple to state.'''),
]
n = 0
for old, new in E:
    assert old in s, "NOT FOUND: " + old[:70].replace("\n", " ")
    s = s.replace(old, new, 1)
    n += 1
open(p, "w", encoding="utf-8").write(s)
print(f"applied {n} edits")
