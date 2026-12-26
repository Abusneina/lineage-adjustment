"""Move Figure S6 into the main text as Figure 3 (Adam, 26 Dec)."""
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

edit("code/13_manuscript.py", [
 # the six-level series, reported in Section 3.8 where the figure sits
 ('''  "is not a degrees-of-freedom cost. Second, lineage alone explains a median "''',
  '''  "is not a degrees-of-freedom cost. Across six encoding levels, from the "
  "registered one-hot lineage encoding to primary disease with no fold-back, "
  "the surviving count runs 12, 9, 11, 11, 7 and 7 on a fresh fold draw, and "
  "five pairs hold at every level, over four distinct compounds (Figure 3). "
  "That draw returns 12 surviving pairs at the registered encoding where the "
  "frozen scan gives 15, and 10 of the 157 claims where the frozen scan "
  "gives 12, so differences of one or two levels sit inside the variation "
  "between fold draws. Second, lineage alone explains a median "''',
  "3.8: reports the six-level series and the fold-draw difference, so the "
  "figure's counts cannot be read as contradicting Table 1"),
])

# place the figure after that paragraph
s = open("code/13_manuscript.py", encoding="utf-8").read()
anchor = '''  "surviving claims of 76, which is 7.9 percent against 7.6 percent for "
  "expression.")
'''
assert anchor in s
fig3 = anchor + '''figure("figure3",
  "Figure 3. Surviving claims against the granularity of the lineage "
  "encoding. (A) Number of pairs classified as surviving at each encoding "
  "level, for all 482 pairs and for the 157-claim family, with the median "
  "number of groups in the design printed above each point. (B) The pairs "
  "that survive the registered scan, shown as surviving (filled) or not at "
  "each level. Levels run from the registered one-hot lineage encoding to "
  "Oncotree primary disease with no fold-back. Both panels use a fresh fold "
  "draw, which returns 12 surviving pairs at the registered encoding where "
  "the frozen scan of Table 1 gives 15.")
'''
s = s.replace(anchor, fig3, 1)
# the figure() helper takes its file from the FIG stamp; figure 3 is built
# in this run, so it carries the current stamp
s = s.replace('''def figure(name, caption_text):
    doc.add_picture(f"{OUT}/{FIG}_{name}.png", width=Cm(16.0))''',
'''def figure(name, caption_text):
    stamp = STAMP if name == "figure3" else FIG
    doc.add_picture(f"{OUT}/{stamp}_{name}.png", width=Cm(16.0))''', 1)
open("code/13_manuscript.py", "w", encoding="utf-8").write(s)
LOG.append(("13_manuscript.py", "(Figure S6 in the supplement)",
            "Figure 3, placed after the Section 3.8 paragraph that cites it",
            "Figure S6 becomes main-text Figure 3"))

edit("code/19_supplementary.py", [
 ('''     "disease with no fold-back, give 12, 9, 11, 11, 7 and 7 surviving pairs "
     "on a fresh fold draw (Figure S6). The series is non-monotone, interval "''',
  '''     "disease with no fold-back, give 12, 9, 11, 11, 7 and 7 surviving pairs "
     "on a fresh fold draw (Figure 3 of the main text). The series is "
     "non-monotone, interval "''',
  "Note 3 item 2: points to Figure 3 in place of Figure S6"),
 ('''doc.add_picture(f"{OUT}/{FIGS6}_figureS6.png", width=Cm(14.0))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph()
cr = cap.add_run(
    "Figure S6. Surviving claims against the granularity of the lineage "
    "encoding. Each point is the number of pairs classified as surviving at "
    "that encoding level, for all 482 pairs and for the 157-claim family, on "
    "a fresh fold draw. Levels run from the registered one-hot lineage "
    "encoding to Oncotree primary disease with no fold-back.")
cr.font.size = Pt(9)
cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
cap.paragraph_format.space_after = Pt(14)
''',
  '''# Figure S6 moved to the main text as Figure 3 on 26 Dec; S1 to S5 keep
# their numbers.
''',
  "Supplement: the figure is removed, S1 to S5 unchanged"),
])

json.dump(LOG, open("/tmp/lang_log_figure3.json", "w"), indent=1)
print(f"{len(LOG)} edits applied")
