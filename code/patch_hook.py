"""The gene-level hook, and the dependency data named as public experimental
data used for corroboration."""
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
 # abstract: the corroboration is published experimental data, not work done here
 ('''  "surviving as registered, an independent CRISPR dependency readout "
  "corroborates 8 of the 14 that could be tested, among them BCL2, ERBB2 and "''',
  '''  "surviving as registered, published CRISPR knockout screens "
  "corroborate 8 of the 14 that could be tested, among them BCL2, ERBB2 and "''',
  "Abstract: names the corroborating data as published CRISPR screens, so "
  "it cannot be read as validation performed here"),

 # the last introduction paragraph closes on what the reader gets
 ('''  "classification rather than a p value, since the quantity at issue is "
  "categorical: whether the marker's expression retains predictive value for "
  "the response beyond the lineage of the lines, whether lineage accounts "
  "for the association, or whether lineage conceals one.")''',
  '''  "classification rather than a p value, since the quantity at issue is "
  "categorical: whether the marker's expression retains predictive value for "
  "the response beyond the lineage of the lines, whether lineage accounts "
  "for the association, or whether lineage conceals one. Applied to 482 "
  "pairs, it separates the gene-level claims that retain predictive value, "
  "among them BCL2, ERBB2 and MDM2 against their own inhibitors, from the "
  "majority that lineage accounts for, and it identifies a class of ERBB2 "
  "claims that lineage conceals from marginal analysis.")''',
  "Introduction: closes on the gene-level outcome, which is what the "
  "journal's readers take from the paper"),

 # conclusions carry the same finding
 ('''  "measured, a minority retain predictive value after adjustment, and a "
  "further group is concealed by lineage and is detected only once lineage "
  "is adjusted for.''',
  '''  "measured, a minority retain predictive value after adjustment, among "
  "them BCL2, ERBB2 and MDM2 against their own inhibitors, and a further "
  "group, ERBB2 claims among them, is concealed by lineage and is detected "
  "only once lineage is adjusted for. Published CRISPR knockout screens "
  "corroborate 8 of the 14 surviving pairs they could test.''',
  "Conclusions: the same gene-level finding as the title, abstract, "
  "highlights and letter"),
])

edit("code/14_cover_letter.py", [
 ('''  "among them BCL2, ERBB2 and MDM2 against their own inhibitors, from those "
  "that do not, and a CRISPR dependency readout corroborates 8 of the 14 "
  "surviving pairs it could test.''',
  '''  "among them BCL2, ERBB2 and MDM2 against their own inhibitors, from those "
  "that do not. Published CRISPR knockout screens, used here for "
  "corroboration and not as validation performed in this study, support 8 of "
  "the 14 surviving pairs they could test.''',
  "Cover letter: states that the corroborating experimental data are "
  "published, since the paper reports no new experiments"),
])

edit("code/55_highlights.py", [
 ('''    "Dependency data corroborate 8 of the 14 survivors that could be tested",''',
  '''    "BCL2, ERBB2 and MDM2 claims hold; CRISPR screens back 8 of 14 tested",''',
  "Highlight 4: leads with the genes, and names the corroborating data"),
])

json.dump(LOG, open("/tmp/hook_log.json", "w"), indent=1)
print(f"{len(LOG)} hook edits applied")
