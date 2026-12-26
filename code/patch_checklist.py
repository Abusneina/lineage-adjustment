#!/usr/bin/env python3
"""Bring the submission checklist up to the post hoc revision."""
import io
P = "/mnt/project-files/paperb/build/code/15_checklist.py"
s = io.open(P, encoding="utf-8").read()
subs = [
 ('"The manuscript. About 5,200 words of text, 2 tables, 2 figures, 15 "',
  '"The manuscript. 4,998 words of text, 2 tables, 2 figures, 15 "'),
 ('"Supplementary Note 1 with the four robustness analyses, "\n'
  '        "Supplementary Table S1 with the threshold sensitivity, and four "\n'
  '        "supplementary figures."',
  '"Supplementary Note 1 with the four robustness analyses, "\n'
  '        "Supplementary Table S1 with the threshold sensitivity, "\n'
  '        "Supplementary Note 2 with the post hoc analyses and their four "\n'
  '        "tables, and five supplementary figures."'),
 ('"tables to Supplementary Table S1. The text now runs 5,020 words, and the "\n'
  '  "abstract 145 words across the Motivation and Results headings, with 32 "',
  '"tables to Supplementary Table S1. The text now runs 4,998 words, and the "\n'
  '  "abstract 146 words across the Motivation and Results headings, with 32 "'),
 ('["The permutation nulls are claimed for all masked cases.",\n'
  '        "They were run on the four pairs the scan classified as masked, not "\n'
  '        "on crizotinib and dacomitinib. The paper now states that limit "\n'
  '        "instead of extending the result."],',
  '["The permutation nulls are claimed for all masked cases.",\n'
  '        "The frozen run covered the four pairs the scan classified as "\n'
  '        "masked. Both nulls have since been run post hoc for crizotinib "\n'
  '        "against ALK and dacomitinib against ERBB2, at 400 draws each: the "\n'
  '        "masked classification arose in none of them and each increment "\n'
  '        "exceeded every draw of the stricter null. Section 2.6 says which "\n'
  '        "pairs the frozen run covered and Section 3.3 reports the rest as "\n'
  '        "post hoc."],'),
 ('["Oncotree lineage is too coarse; a finer molecular subtype would "\n'
  '        "absorb the signal.",\n'
  '        "DepMap has no PAM50 call, so this uses its own receptor-status "\n'
  '        "annotation and says so. Inside breast the ERBB2 correlation sits "\n'
  '        "in the HER2-positive group, as the biology predicts, and ERBB2 "\n'
  '        "still adds over receptor status, though 45 models per panel leave "\n'
  '        "those intervals spanning zero."]],',
  '["Oncotree lineage is too coarse; a finer molecular subtype would "\n'
  '        "absorb the signal.",\n'
  '        "Partly true, and the paper now says so. DepMap has no PAM50 call, "\n'
  '        "so the breast split uses its own receptor-status annotation: the "\n'
  '        "ERBB2 correlation sits in the HER2-positive group and ERBB2 still "\n'
  '        "adds over receptor status, though 45 models per panel leave those "\n'
  '        "intervals spanning zero. A post hoc encoding by Oncotree primary "\n'
  '        "disease, run on all 482 pairs, raises the median number of groups "\n'
  '        "from 26 to 51, halves the increment on the surviving pairs and "\n'
  '        "keeps 6 of the 15, with crizotinib against ALK absorbed "\n'
  '        "altogether. Both are reported, and the limitations state that the "\n'
  '        "surviving count is specific to the encoding."],\n'
  '       ["The intervals hold the fold assignment fixed, so they understate "\n'
  '        "the uncertainty.",\n'
  '        "A post hoc interval pooling 15 fold assignments with 600 "\n'
  '        "bootstrap draws in each widens the median half width of the 157 "\n'
  '        "claims from 0.0126 to 0.0139 and moves 5 of them, 2 out of the "\n'
  '        "surviving class. Reported in Section 3.3 and in the "\n'
  '        "limitations."]],'),
]
for old, new in subs:
    if old not in s:
        raise SystemExit("not found: " + old[:60])
    s = s.replace(old, new, 1)

# add the record of review points to the file list
anchor = ('       [f"{STAMP}_Cover_letter_Bioinformatics.docx",')
addition = ('       [f"{STAMP}_Record_of_review_points.docx",\n'
            '        "The point-by-point record of the three review documents: '
            'what was "\n'
            '        "fixed earlier, what was fixed now, and what was declined '
            'with its "\n'
            '        "reason. For your file, not for submission."],\n')
s = s.replace(anchor, addition + anchor, 1)
io.open(P, "w", encoding="utf-8").write(s)
print("checklist patched")
