"""Language revision, part 4: Discussion, Limitations and Conclusions."""
import json
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()
LOG = []

def rep(old, new, note=""):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:80]
    s = s.replace(old, new, 1)
    LOG.append((" ".join(old.split()), " ".join(new.split()), note))

# metaphor and defensive wording, and the inverted-pair paragraph moved up
rep('''P("The masked class was not anticipated in the design and is the strongest "
  "argument for applying the procedure in place of marginal "
  "analysis: a procedure that only deflates claims acts as a filter, while "
  "one that also recovers claims the marginal analysis rejects acts as a "
  "measurement instrument. The cases that hold are receptor tyrosine kinase "
  "inhibitors assayed against their own target's expression, and the "
  "mechanism is a sign reversal between components: ERBB2 is expressed in "
  "lineages that are not the most sensitive to its inhibitors, so the "
  "between-lineage and within-lineage components have opposite signs and "
  "cancel in the marginal estimate.")''',
    '''P("The masked class was not anticipated in the design. A procedure that "
  "only removes claims reduces the set of reported associations, whereas one "
  "that also returns associations the marginal analysis rejects changes the "
  "set in both directions. The pairs classified as masked are receptor "
  "tyrosine kinase inhibitors assayed against their own target's expression, "
  "and the mechanism is a sign reversal between components: ERBB2 is "
  "expressed in lineages of lower sensitivity to its inhibitors, so the "
  "between-lineage and within-lineage components have opposite signs and "
  "cancel in the marginal estimate.")
P("The same mechanism accounts for each inverted pair, meaning a pair whose "
  "within-lineage association runs in the claimed direction while the "
  "panel-wide association does not: the marker is informative inside the "
  "tissue in which the drug's target is operative and uninformative outside "
  "it. Dacomitinib has been profiled directly, with HER2-amplified breast "
  "lines more likely to respond (Kalous et al., 2012), which our "
  "breast-restricted estimates reproduce.")''',
    "Discussion: removes the filter and instrument metaphor and the defensive "
    "claim, and brings the inverted-pair explanation next to the mechanism it "
    "refers to, with inverted defined")

# the old inverted-pair paragraph: keep only the ALK material that followed
rep('''P("The same explanation covers each inverted pair: the marker is informative "
  "inside the tissue in which the drug's target is operative and "
  "uninformative "
  "outside it. Dacomitinib has been profiled directly, with HER2-amplified "
  "breast lines far more likely to respond (Kalous et al., 2012), which our "
  "breast-restricted estimates reproduce. ALK adds a second mechanism, since "''',
    '''P("ALK adds a second mechanism, since "''',
    "Discussion: the duplicated opening of the moved paragraph removed")

rep('''  "the increment over lineage, which costs one model fit. A null marginal "''',
    '''  "the increment over lineage, which requires one additional model fit. A "
  "null marginal "''',
    "Discussion: states the computational requirement literally")

rep('''  "stability across fold assignments. And a surviving claim should be checked "
  "for specificity against the rest of the compound panel.")''',
    '''  "stability across fold assignments. And a surviving claim should be checked "
  "for specificity against the rest of the compound panel, since lineage "
  "adjustment does not detect a marker that predicts response to many "
  "unrelated compounds, the failure mode identified in Section 3.6.")''',
    "Discussion: carries the recommendation moved out of Section 3.6")

rep('''P("Two cases should be read with their post hoc behavior attached. "''',
    '''P("Two cases require the post hoc results that bear on them. "''',
    "Discussion: states what the cases require")

rep('''  "registered, absorbed entirely by the finer encoding, and lineage masked "''',
    '''  "registered, not retained under the finer encoding, and lineage masked "''',
    "Discussion: states the outcome instead of absorption")

rep('''  "lower bound falls to 0.004. The four PARP1 claims behave alike on two of "''',
    '''  "lower bound decreases to 0.004. The four PARP1 claims give the same "
  "outcome on two of "''',
    "Discussion: states the outcome instead of behaving alike")

rep('''  "at all. Taken together these question what PARP1 expression "
  "carries rather than whether the association is present, which fits "
  "sensitivity to PARP inhibition resting on repair capacity rather than on "
  "PARP1 abundance. No one of these checks is individually sufficient to "
  "demonstrate it.", space=8)''',
    '''  "at all. These results support the hypothesis, which they do not "
  "establish, that sensitivity to PARP inhibition reflects repair capacity "
  "rather than PARP1 abundance, so that PARP1 expression is a correlate of "
  "that capacity and not the determinant of response.", space=8)''',
    "Discussion: states the hypothesis directly and labels it as one")

# generalization and convergence statements moved out of Section 3.8
rep('''  "between them; penalizing the finer encoding recovers none of the claims it "
  "removes and leaves intervals wider, so the attrition under it is not a "
  "degrees-of-freedom artifact.''',
    '''  "between them; penalizing the finer encoding returns none of the claims it "
  "removes and leaves intervals wider, so the attrition under it is not a "
  "degrees-of-freedom artifact. Each surviving count therefore applies to "
  "the encoding stated with it. The copy number result, 6 surviving claims "
  "of 76 against 7.6 percent for expression, indicates that the attrition "
  "is a property of marker-response claims in this panel and not of "
  "expression markers alone, and the three statistical checks stress one "
  "dataset in several ways without replicating it, so their convergence is "
  "not independent confirmation.''',
    "Limitations: carries the three interpretive statements moved out of "
    "Sections 3.3 and 3.8")

rep('''  "encodings. A finer encoding is the harder test, since it spends degrees of "''',
    '''  "encodings. A finer encoding imposes a stricter requirement, since it "
  "spends degrees of "''',
    "Limitations: states the statistical cost instead of calling it harder")

rep('''  "and not refuted, and they divide: 43 carry an increment above the "''',
    '''  "and not refuted, and they separate into two groups: 43 have an increment "
  "above the "''',
    "Limitations: states the partition")

rep('''  "Section 3.8, and no dose-response panel of comparable size was reachable, "''',
    '''  "Section 3.8, and no dose-response panel of comparable size was available, "''',
    "Limitations: available rather than reachable")

rep('''P("The claim family tested, a drug against its own target's expression, is "
  "one of several shapes a biomarker claim takes. Section 3.8 reports copy "
  "number and mutation for the same targets and Supplementary Note 1 extends "
  "the test to variable transcripts against cytotoxics. Each shape carries "''',
    '''P("The claim family tested, a drug against its own target's expression, is "
  "one of several marker types. Section 3.8 reports copy number and mutation "
  "for the same targets and Supplementary Note 1 extends the test to "
  "variable transcripts against cytotoxics. Each marker type carries "''',
    "Limitations: one term, marker type, in place of claim shape")

rep('''  "so agreement between those two shapes is expected and not "''',
    '''  "so agreement between those two marker types is expected and not "''',
    "Limitations: same term")

rep('''  "in the same way. The mutation shape is also constrained by the release, "''',
    '''  "in the same way. The mutation marker type is also constrained by the "
  "release, "''',
    "Limitations: same term")

open(p, "w", encoding="utf-8").write(s)
json.dump(LOG, open("/tmp/lang_log_discussion.json", "w"), indent=1)
print(f"{len(LOG)} discussion edits applied")
