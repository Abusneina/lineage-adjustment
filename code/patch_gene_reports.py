"""Reformats 13_manuscript.py for Gene Reports (Elsevier)."""
import sys
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
done = []

ABSTRACT_OLD_START = 'lead("Motivation. ",'
i = s.find(ABSTRACT_OLD_START)
j = s.find('# ======================= introduction', i)
assert i > 0 and j > i, "abstract block not located"

ABSTRACT_NEW = '''P("Tissue lineage predicts both which genes a cancer cell line expresses "
  "and how it responds to a drug, so a claim that expression of gene G "
  "predicts response to drug D can be carried by lineage alone, and no "
  "standing procedure asks whether such a claim survives adjustment for it. "
  "We define a five-step test of a marker's incremental out-of-fold "
  "predictive value over a one-hot lineage encoding, returning one of five "
  "classifications, and apply it to 482 drug and target-gene pairs in the "
  "Genomics of Drug Sensitivity in Cancer panel. Of the 157 claims with "
  "marginal support, 85 are explained by lineage, 12 retain predictive "
  "value beyond it, and 60 are inconclusive. Effect shrinkage, not lost "
  "power, accounts for that attrition, and the surviving count depends on "
  "how lineage is encoded: 12 as registered, 5 under a finer grouping by "
  "disease and 6 when that grouping is penalized. The claims that survive "
  "are those whose biology does not need lineage, among them BCL2 against "
  "its inhibitors, ERBB2 and MDM2, and an independent CRISPR dependency "
  "readout corroborates 8 of the 14 testable survivors. The test also "
  "recovers associations that lineage conceals, among them ERBB2 pairs that "
  "marginal analysis rejects, so adjustment adds claims as well as removing "
  "them. A gene-level biomarker claim drawn from a cell line panel "
  "therefore needs a lineage-adjusted estimate before it is read as "
  "evidence that the gene\\'s own product drives the response.", space=6)

P("Keywords: lineage confounding; drug response; cancer cell line panels; "
  "biomarker validation; gene expression; cross-validation", space=14)

'''
s = s[:i] + ABSTRACT_NEW + s[j:]
done.append("abstract rewritten as one paragraph, keywords added")

reps = [
 ('doc.add_heading("2 Methods", level=1)',
  'doc.add_heading("2 Materials and methods", level=1)'),
 ('doc.add_heading("Conflict of interest", level=1)\nP("None declared.", single=True, space=10)',
  'doc.add_heading("Declaration of competing interest", level=1)\n'
  'P("The author declares no competing financial or personal interests.",\n'
  '  single=True, space=10)\n\n'
  'doc.add_heading("Declaration of generative AI use", level=1)\n'
  'P("An AI assistant was used for analysis code and for drafting, under the "\n'
  '  "author\'s direction and review. The author reviewed and edited all "\n'
  '  "output and takes full responsibility for the content of this "\n'
  '  "manuscript.", single=True, space=10)'),
 ('# ======================= back matter =======================',
  'doc.add_heading("5 Conclusions", level=1)\n'
  'P("A marginal correlation between a gene\'s expression and a drug\'s "\n'
  '  "response in a cell line panel is not by itself evidence that the "\n'
  '  "gene\'s product drives that response. Of the 157 claims examined here, "\n'
  '  "most are explained by the lineage of the lines in which they were "\n'
  '  "measured, a minority hold after adjustment, and a further group is "\n'
  '  "concealed by lineage and appears only once it is adjusted for. The "\n'
  '  "test costs one additional least squares fit over the analysis a panel "\n'
  '  "already runs, so a lineage-adjusted estimate, reported with its "\n'
  '  "interval and the encoding it used, can accompany every marginal "\n'
  '  "correlation drawn from such a panel.")\n\n'
  '# ======================= back matter ======================='),
]
for o, n in reps:
    assert o in s, o[:60]
    s = s.replace(o, n, 1)
    done.append(n.split('"')[1][:48])

open(p, "w", encoding="utf-8").write(s)
for d in done:
    print("applied:", d)
