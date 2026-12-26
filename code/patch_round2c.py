#!/usr/bin/env python3
"""Round 2c: provenance wording and the remaining corrections in the other
documents."""
import io

def sub(path, pairs):
    s = io.open(path, encoding="utf-8").read()
    for old, new in pairs:
        if old not in s:
            if new.split('"')[1][:30] in s:
                print("  already applied:", old[:40].replace("\n", "|"))
                continue
            raise SystemExit(f"{path}: not found: {old[:60]}")
        s = s.replace(old, new, 1)
    io.open(path, "w", encoding="utf-8").write(s)
    print("patched", path)

# ---------------------------------------------------------- supplement
sub("code/19_supplementary.py", [
 ('P("The analyses in this note were run after an independent review of the "\n'
  '  "submitted draft. No preregistration covers them, and none of them changes "\n'
  '  "the frozen scan, whose counts stand as deposited.',
  'P("The analyses in this note were added during revision, after the main "\n'
  '  "scan was frozen and before submission. No preregistration covers them, "\n'
  '  "and none of them changes the frozen scan, whose counts stand as "\n'
  '  "deposited.'),
 ('"review of the submitted draft and change no part of the frozen "\n'
  '  "scan.", size=10, space=14)',
  '"revision, after the main scan was frozen, and change no part of "\n'
  '  "it.", size=10, space=14)'),
 ('"depend on folds and should agree to rounding.", size=10, space=6)',
  '"depend on folds and should agree to rounding. The rebuilt fit "\n'
  '  "reproduces the deposited classification for 467 of the 482 pairs and "\n'
  '  "returns 14 survivors against 15; linsitinib against IGF1R, rucaparib "\n'
  '  "against PARP1 and dacomitinib against ERBB2 are among the pairs that "\n'
  '  "move, each of them close to a margin.", size=10, space=6)'),
 ('"assignments with 500 bootstrap draws in each.", size=10, space=6)',
  '"assignments with 500 bootstrap draws in each. The jackknife is a fresh "\n'
  '  "run on new fold draws, so its count of drops with a lower bound above "\n'
  '  "zero differs from the frozen run reported in Supplementary Note 1: 13 "\n'
  '  "of 17 here against 11 of 17 there for dacomitinib.", size=10, space=6)'),
])

# -------------------------------------------------------- cover letter
sub("code/14_cover_letter.py", [
 ('"across a five-fold range of both margins. Analyses added after an "\n'
  '  "independent review, and labeled post hoc in the paper, report two "\n'
  '  "permutation nulls, covariate checks and a jackknife for the two masked "\n'
  '  "cases, an interval that pools fold assignment with sampling "\n'
  '  "variability, and a finer lineage encoding under which six of the "\n'
  '  "fifteen surviving pairs hold.", space=8)',
  '"across a five-fold range of both margins. Analyses added during "\n'
  '  "revision, after the scan was frozen and labeled post hoc in the paper, "\n'
  '  "report two permutation nulls, covariate checks and a jackknife for the "\n'
  '  "two masked cases, an interval that pools fold assignment with sampling "\n'
  '  "variability, and a finer grouping by disease under which 5 of the 12 "\n'
  '  "hold.", space=8)'),
 ('"And the test recovers a class that runs the other way, in which lineage "\n'
  '  "conceals an association that marginal analysis rejects; three such cases "\n'
  '  "hold across 60 fold assignments, including the established crizotinib and "\n'
  '  "ALK relationship.", space=8)',
  '"And the test recovers a class that runs the other way, in which lineage "\n'
  '  "conceals an association that marginal analysis rejects; the clearest are "\n'
  '  "the two ERBB2 inhibitors, afatinib and dacomitinib, which hold across 60 "\n'
  '  "fold assignments and under the finer grouping.", space=8)'),
])

# ----------------------------------------------------------- checklist
sub("code/15_checklist.py", [
 ('"Gene expression section. Revised 24 December 2026 after an independent "\n'
  '  "review of the 12:00 package.", size=10, space=14)',
  '"Gene expression section. Revised 24 December 2026, after the critiques "\n'
  '  "you pasted were checked against the result tables.", size=10, space=14)'),
])

# ------------------------------------------------------- review record
sub("code/23_review_record.py", [
 ('P("Three documents were reviewed against the submission package: an "\n'
  '  "independent critical review of the 02:25 draft, a register and language "\n'
  '  "audit of the same draft, and a four-phase revision plan.',
  'P("Three pasted critiques were checked against the submission package: a "\n'
  '  "critical review of the 02:25 draft, a register and language audit of "\n'
  '  "the same draft, and a four-phase revision plan. None of them is a "\n'
  '  "journal review; nothing has been submitted.'),
 ('"review are labeled post hoc in the manuscript.", size=10, space=12)',
  '"the scan was frozen are labeled post hoc in the manuscript.", size=10,\n'
  '  space=12)'),
 ('("28", "The independent review\'s own results, among them 68 percent "',
  '("28", "The critiques\' own results, among them 68 percent "'),
])
