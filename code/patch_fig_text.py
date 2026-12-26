"""Text that rests on the redrawn panels: counts, captions, the survival
rule and the two cytotoxic survivors."""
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
 # the figures carry the stamp of this run
 ('''FIG = "2026-12-23_2130"''', '''FIG = os.environ.get("FIGSTAMP", STAMP)''',
  "the main figures carry the stamp of the run that drew them"),
 ('''SUPP = "2026-12-24_1130"''', '''SUPP = os.environ.get("FIGSTAMP", STAMP)''',
  "the supplementary figures likewise"),

 # 3.3 now that every lineage is shown
 ('''  "all 400 draws of the stricter one, an empirical p of 0.0025. In the "
  "per-lineage estimates the ERBB2 cases are carried by breast and, for "
  "CP724714, by liver and esophagogastric lines (Figure 2A, 2B).")''',
  '''  "all 400 draws of the stricter one, an empirical p of 0.0025. Among "
  "lineages carrying at least 15 models, the within-lineage correlation runs "
  "in the claimed direction in 12 of 16 for afatinib and 10 of 17 for "
  "CP724714, and the largest estimates are in breast for both and in liver "
  "for CP724714; the lineages running the other way are small or weak, the "
  "largest being kidney at 0.30 on 20 models for CP724714 (Figure 2A, 2B).")''',
  "3.3: reports every lineage, now that the panels show them all"),

 ('''    "Figure 2. Masked claims and an internal control. (A, B) Spearman "
    "correlation of target expression with the logarithm of the half-maximal "
    "inhibitory concentration within each lineage carrying at least 15 "
    "models, for two masked cases, with the panel-wide correlation marked. "
    "Lineage sizes are given in parentheses. (C) Increment in out-of-fold "
    "R-squared over lineage, with 95 percent bootstrap intervals, for the six "
    "compounds annotated against BCL2.")''',
  '''    "Figure 2. Masked claims and an internal control. (A, B) Spearman "
    "correlation of target expression with the logarithm of the half-maximal "
    "inhibitory concentration within each lineage carrying at least 15 "
    "models, for two masked cases, with the panel-wide correlation marked. "
    "Every such lineage is shown; those running in the claimed direction are "
    "colored and the rest are gray. Lineage sizes are given in parentheses. "
    "(C) Increment in out-of-fold R-squared over lineage, with 95 percent "
    "bootstrap intervals, for the six compounds annotated against BCL2.")''',
  "Figure 2 caption: says that every lineage is shown and what the colors "
  "mean"),

 # 3.7: name the two cytotoxic pairs that survive
 ('''  "the 1,000 most variable transcripts it runs at 99.6 percent (Figure S1). "''',
  '''  "the 1,000 most variable transcripts it runs at 99.6 percent, the two "
  "survivors being SLFN11 against cisplatin and against doxorubicin "
  "(Figure S1). "''',
  "3.7: names the two surviving pairs, which the panel now marks"),

 # Supplementary Note 1: the survival rule and the two survivors
 ('''  "{} carry a marginal association significant at 0.01 in the direction of "
  "sensitivity and {} of those clear the survival threshold, an attrition of "''',
  '''  "{} carry a marginal association significant at 0.01 in the direction of "
  "sensitivity and {} of those survive, an attrition of "''',
  "Note 1: survive, since the rule is stated in the next sentence"),
 ('''  "cells, so its response varies mostly between lineages, as does a "
  "transcript selected for variability across the panel.".format''',
  '''  "cells, so its response varies mostly between lineages, as does a "
  "transcript selected for variability across the panel. Survival requires "
  "the lower bound of the 95 percent interval to exceed the zero margin, not "
  "the point estimate, so of the 65 pairs whose increment exceeds that margin "
  "only 2 survive: SLFN11 against cisplatin, 0.0935 with a lower bound of "
  "0.0519, and SLFN11 against doxorubicin, 0.0374 with a lower bound of "
  "0.0123. Both agree with the SLFN11 result of Section 3.1.".format''',
  "Note 1: states the rule the figure plots and names the two survivors"),
])

edit("code/19_supplementary.py", [
 ('''    ("S1", "Figure S1. The test applied to five standard cytotoxics against "
           "the 1,000 most variable transcripts. (A) Pairs with a marginal "
           "association significant at 0.01 in the direction of sensitivity, "
           "and the number of those that survive adjustment for lineage. (B) "
           "Marginal correlation against the out-of-fold increment over "
           "lineage, for the marginal hits, with the survival threshold "
           "marked."),''',
  '''    ("S1", "Figure S1. The test applied to five standard cytotoxics against "
           "the 1,000 most variable transcripts. (A) Pairs with a marginal "
           "association significant at 0.01 in the direction of sensitivity, "
           "with the number surviving adjustment for lineage marked on each "
           "bar and printed beside it. (B) Marginal correlation against the "
           "out-of-fold increment over lineage, for the marginal hits, with "
           "the zero margin of 0.01 marked. Survival requires the lower bound "
           "of the 95 percent interval to exceed that margin, not the point "
           "estimate, so most pairs plotted above the line do not survive; "
           "the two that do are marked and named."),''',
  "S1 caption: states the rule the panel plots and points to the two "
  "survivors"),
 ('''    "at least 15 models, with the panel-wide correlation marked by the "
    "dashed line. Lineage sizes are given in parentheses. (C) "
    "Leave-one-lineage-out jackknife: the point marks the increment with "
    "that lineage removed and the line runs to the lower bound of its 95 "
    "percent interval. The dotted line marks the zero margin of 0.01.")''',
  '''    "at least 15 models, with the panel-wide correlation marked by the "
    "dashed line. Every such lineage is shown; those running in the claimed "
    "direction are colored and the rest are gray. Lineage sizes are given in "
    "parentheses. (C) Leave-one-lineage-out jackknife, the two compounds in "
    "separate blocks: the point marks the increment with that lineage "
    "removed and the line runs to the lower bound of its 95 percent "
    "interval. The dotted line marks the zero margin of 0.01.")''',
  "S5 caption: every lineage, the colors, and the two blocks in panel C"),
])

json.dump(LOG, open("/tmp/fig_log_text.json", "w"), indent=1)
print(f"{len(LOG)} text edits applied")
