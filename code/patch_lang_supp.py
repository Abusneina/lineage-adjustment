"""Language revision, part 6: supplement, cover letter, highlights."""
import json
LOG = []

def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for old, new, note in pairs:
        assert old in s, f"NOT FOUND in {path}: " + " ".join(old.split())[:80]
        s = s.replace(old, new, 1)
        LOG.append((path.split("/")[-1], " ".join(old.split()),
                    " ".join(new.split()), note))
    open(path, "w", encoding="utf-8").write(s)

# ---- manuscript: Supplementary Note 1 text lives in 13_manuscript.py
edit("code/13_manuscript.py", [
 ('''  "of the lineage-adjusted one (Figure S2A, S2B). Shrinkage alone would not "
  "settle the comparison, since a claim that ought to fall shrinks under any "
  "adjustment that works, but the planted signal does. Built from the part of "
  "the marker orthogonal to lineage, it is unconfounded by construction, so "
  "the correct answer is to recover it whole; at the largest planted size the "''',
  '''  "of the lineage-adjusted one (Figure S2A, S2B). A decrease in the estimate "
  "does not by itself distinguish the two adjustments, since a confounded "
  "claim decreases under either; the planted signal does distinguish them. "
  "Built from the part of the marker orthogonal to lineage, it is "
  "unconfounded by construction, so full recovery is the expected outcome; "
  "at the largest planted size the "''',
  "Supplementary Note 1: states the statistical reasoning without the "
  "ought-to-fall and correct-answer constructions"),
])

# ---- supplement
edit("code/19_supplementary.py", [
 ('''     "also moves, while the two methods differ on rucaparib against PARP1, so "
     "neither is quoted alone (nested_interval.parquet)."),''',
  '''     "also moves, while the two methods differ on rucaparib against PARP1, so "
     "both intervals are reported (nested_interval.parquet)."),''',
  "Note: states what was done instead of what is not quoted"),
 ('''     "inconclusive and six are unmatched. A positive control establishes that "
     "the test is not blind in that panel: an internal scan of 48,267 fits in "''',
  '''     "inconclusive and six are unmatched. A positive control establishes that "
     "the test detects increments in that panel: an internal scan of 48,267 "
     "fits in "''',
  "Note: states the detection property instead of blindness"),
 ('''    ("7. Copy number as a claim shape.",''',
  '''    ("7. Copy number as a marker type.",''',
  "Note title: one term, marker type"),
 ('''    ("8. Mutation as a claim shape.",''',
  '''    ("8. Mutation as a marker type.",''',
  "Note title: one term, marker type"),
 ('''     "two shapes is expected and not confirmatory (cn_shape.parquet)."),''',
  '''     "two marker types is expected and not confirmatory "
     "(cn_shape.parquet)."),''',
  "Note: same term"),
])

# ---- cover letter
edit("code/14_cover_letter.py", [
 ('''P("Two findings go beyond that count. The attrition is not the price of a "
  "stricter test: effect shrinkage accounts for 103 to 109 percent of the "''',
  '''P("Two further findings bear on that count. The attrition is not "
  "attributable to reduced power: effect shrinkage accounts for 103 to 109 "
  "percent of the "''',
  "Cover letter: states the finding instead of the price metaphor"),
 ('''  "lineage conceals an association that marginal analysis rejects, the "
  "clearest being afatinib against ERBB2, which holds in all 60 fold "
  "assignments and under the finer grouping.", space=8)''',
  '''  "lineage conceals an association that marginal analysis rejects. Afatinib "
  "against ERBB2 is the most consistent of these, retaining a positive lower "
  "bound in all 60 fold assignments and under the finer grouping.",
  space=8)''',
  "Cover letter: states the criterion instead of clearest"),
 ('''P("The work fits Gene Reports because it yields biological insight about "
  "genes and not a tool alone: it separates the gene-level expression claims "''',
  '''P("The work fits Gene Reports because it yields biological insight about "
  "genes as well as a procedure: it separates the gene-level expression "
  "claims "''',
  "Cover letter: states both contributions"),
])

# ---- highlights
edit("code/55_highlights.py", [
 ('''    "Lineage can carry a gene-expression biomarker claim on its own",''',
  '''    "Tissue lineage alone can account for a gene-expression biomarker claim",''',
  "Highlight 1: states the statistical claim"),
 ('''    "Lineage also conceals real associations, which adjustment recovers",''',
  '''    "Adjustment also returns associations that the marginal test rejects",''',
  "Highlight 5: removes the claim that the concealed associations are real"),
])

json.dump(LOG, open("/tmp/lang_log_supp.json", "w"), indent=1)
print(f"{len(LOG)} edits applied across supplement, letter and highlights")
