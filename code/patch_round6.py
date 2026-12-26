"""Moves each figure to the paragraph that first cites it."""
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()

CAP1 = ('"Figure 1. What lineage adjustment does to a biomarker claim. (A) "\n'
        '    "Classifications among the 157 drug and target-gene pairs with a marginal "\n'
        '    "association significant at 0.01 in the claimed direction. (B) "\n'
        '    "Decomposition of the median drop in log absolute t after adjustment, "\n'
        '    "into effect shrinkage and the change in standard error, for two "\n'
        '    "dependency screens. (C) Power of the unadjusted and adjusted tests "\n'
        '    "against a planted effect that is unconfounded by construction, averaged "\n'
        '    "over six group indicators and 300 permutations per cell."')
CAP2 = ('"Figure 2. Masked claims and an internal control. (A, B) Spearman "\n'
        '    "correlation of target expression with the logarithm of the half-maximal "\n'
        '    "inhibitory concentration within each lineage carrying at least 15 "\n'
        '    "models, for two masked cases, with the panel-wide correlation marked. "\n'
        '    "Lineage sizes are given in parentheses. (C) Increment in out-of-fold "\n'
        '    "R-squared over lineage, with 95 percent bootstrap intervals, for the six "\n'
        '    "compounds annotated against BCL2."')

# 1. a helper, placed just after the table helper
helper = '''

def figure(name, caption_text):
    """Places a figure and its caption as one block that no page break splits.

    Each figure sits immediately after the paragraph that first cites it, as
    Table 1 and Table 2 do.
    """
    doc.add_picture(f"{OUT}/{FIG}_{name}.png", width=Cm(16.0))
    img = doc.paragraphs[-1]
    img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img.paragraph_format.space_before = Pt(10)
    img.paragraph_format.keep_with_next = True
    cap = doc.add_paragraph()
    cr = cap.add_run(caption_text)
    cr.font.size = Pt(9)
    cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    cap.paragraph_format.space_after = Pt(14)
    cap.paragraph_format.keep_together = True

'''
anchor = '\n\n# ======================= title block ======================='
assert anchor in s, "title block anchor"
s = s.replace(anchor, helper + "\n# ======================= title block =======================", 1)

# 2. Figure 1 after the Section 3.1 paragraph that cites Figure 1A
a1 = '''  f"than refuted.")'''
assert a1 in s, "3.1 paragraph end"
s = s.replace(a1, a1 + '\nfigure("figure1",\n    ' + CAP1 + ')', 1)

# 3. Figure 2 after the Section 3.3 paragraph that cites Figure 2A and 2B
a2 = '''  "by breast and, for CP724714, by liver and esophagogastric lines (Figure "
  "2A, 2B).")'''
assert a2 in s, "3.3 paragraph end"
s = s.replace(a2, a2 + '\nfigure("figure2",\n    ' + CAP2 + ')', 1)

# 4. drop the collected block between Sections 3.7 and 3.8
i = s.find("# ======================= figures =======================")
j = s.find('doc.add_heading("3.8 Post hoc checks", level=2)')
assert i > 0 and j > i, "figure block not located"
s = s[:i] + s[j:]

open(p, "w", encoding="utf-8").write(s)
print("figures moved to their first citation; collected block removed")
