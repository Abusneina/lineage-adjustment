"""Renumber the supplementary items by first citation in the main text, and
put the supplement in that order (Adam, 26 Dec).

Old -> new
  Supplementary Note 2 (post hoc, cited in 3.3)      -> Note 1
  Supplementary Note 1 (robustness, cited in 3.7)    -> Note 2
  Supplementary Note 3 (post hoc checks, 3.8)        -> Note 3
  Figure S5 (3.3)                                    -> Figure S1
  Figures S1 to S4 (3.7)                             -> Figures S2 to S5
  Tables S2 to S5 (3.3)                              -> Tables S1 to S4
  Table S1 (3.7)                                     -> Table S5
"""
import re

SUPP = "code/19_supplementary.py"
MS = "code/13_manuscript.py"

TOKENS = [
    ("Supplementary Note 2", "@@N1@@"), ("Supplementary Note 1", "@@N2@@"),
    ("Supplementary Note 3", "@@N3@@"),
    ("Figure S5", "@@F1@@"), ("Figure S4", "@@F5@@"), ("Figure S3", "@@F4@@"),
    ("Figure S2", "@@F3@@"), ("Figure S1", "@@F2@@"),
    ("figureS5", "@@f1@@"), ("figureS4", "@@f5@@"), ("figureS3", "@@f4@@"),
    ("figureS2", "@@f3@@"), ("figureS1", "@@f2@@"),
    ("Table S5", "@@T4@@"), ("Table S4", "@@T3@@"), ("Table S3", "@@T2@@"),
    ("Table S2", "@@T1@@"), ("Table S1", "@@T5@@"),
    # the figure() helper in the supplement takes a bare level name
    ('("S4"', '("@@L5@@"'), ('("S3"', '("@@L4@@"'), ('("S2"', '("@@L3@@"'),
    ('("S1"', '("@@L2@@"'),
]
FINAL = {
    "@@N1@@": "Supplementary Note 1", "@@N2@@": "Supplementary Note 2",
    "@@N3@@": "Supplementary Note 3",
    "@@F1@@": "Figure S1", "@@F2@@": "Figure S2", "@@F3@@": "Figure S3",
    "@@F4@@": "Figure S4", "@@F5@@": "Figure S5",
    "@@f1@@": "figureS1", "@@f2@@": "figureS2", "@@f3@@": "figureS3",
    "@@f4@@": "figureS4", "@@f5@@": "figureS5",
    "@@T1@@": "Table S1", "@@T2@@": "Table S2", "@@T3@@": "Table S3",
    "@@T4@@": "Table S4", "@@T5@@": "Table S5",
    "@@L2@@": "S2", "@@L3@@": "S3", "@@L4@@": "S4", "@@L5@@": "S5",
}

def renumber(text):
    for old, tok in TOKENS:
        text = text.replace(old, tok)
    for tok, new in FINAL.items():
        text = text.replace(tok, new)
    return text

# ---- 1. reorder the supplement: the post hoc note comes first ----
s = open(SUPP, encoding="utf-8").read()
A0 = s.index("# ---------------- Supplementary Note 1 ----------------")
B0 = s.index("# ---------------- Supplementary Note 2 ----------------")
B1 = s.index("# ---------------- Supplementary Note 3 ----------------")
head, blockA, blockB, tail = s[:A0], s[A0:B0], s[B0:B1], s[B1:]

# the page break that opened the old Note 2 now opens the robustness note
blockB = blockB.replace("doc.add_page_break()\nP(\"Supplementary Note 2.", "P(\"Supplementary Note 2.", 1)
blockA = blockA.replace("# ---------------- Supplementary Note 1 ----------------\n",
                        "# ---------------- Supplementary Note 1 ----------------\ndoc.add_page_break()\n", 1)
s = head + blockB + blockA + tail
s = renumber(s)

# the opening orientation paragraph
s = s.replace(
 '''P("Supplementary Note 1 and the four figures below report the robustness ''',
 '''P("Supplementary Note 1 and Figure S1 report the post hoc analyses of the ''', 1)
open(SUPP, "w", encoding="utf-8").write(s)

# ---- 2. the manuscript's references to those items ----
m = open(MS, encoding="utf-8").read()
m = renumber(m)
open(MS, "w", encoding="utf-8").write(m)
print("supplement reordered and every supplementary number remapped")
