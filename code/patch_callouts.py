"""Call-outs: every figure and table cited in the sentence that states what
it shows, with its main value (Adam, 26 Dec)."""
import json
LOG = []
p = "code/13_manuscript.py"
s = open(p, encoding="utf-8").read()

def rep(old, new, note):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:70]
    s = s.replace(old, new, 1)
    LOG.append((" ".join(old.split()), " ".join(new.split()), note))

# Table 1 sits in 2.3 and was first cited in 3.1
rep('''  "surviving; Section 3.3 reports those pairs as masked in substance.")''',
    '''  "surviving; Section 3.3 reports those pairs as masked in substance. "
  "Table 1 gives the five classifications with the condition that defines "
  "each and the reading it carries.")''',
    "2.3: Table 1 is cited in the sentence that says what it holds, before "
    "the table itself")

# Supplementary Note 1 and Tables S1 to S4 belong with the results they carry
rep('''  "during revision and change none of its counts. Under both permutation "''',
    '''  "during revision and change none of its counts; Supplementary Note 1 "
  "reports them in full, with the two pairs in Supplementary Table S1 and "
  "the leave-one-lineage-out detail in Supplementary Table S2. Under both "
  "permutation "''',
    "3.3: cites Supplementary Note 1 and Tables S1 and S2, which carry the "
    "post hoc results reported in this paragraph")

rep('''  "IGF1R and rucaparib against PARP1 drop from surviving to inconclusive. "''',
    '''  "IGF1R and rucaparib against PARP1 drop from surviving to inconclusive "
  "(Supplementary Table S3). "''',
    "3.3: the pooled interval is Supplementary Table S3, cited where its "
    "numbers are given")

rep('''  "{cz_f:.4f} with a lower bound of {cz_fl:.4f} on {cz_n} models over {cz_g} "
  "disease groups.''',
    '''  "{cz_f:.4f} with a lower bound of {cz_fl:.4f} on {cz_n} models over {cz_g} "
  "disease groups (Supplementary Table S4).''',
    "3.3: the finer encoding is Supplementary Table S4, cited at its own "
    "numbers")

open(p, "w", encoding="utf-8").write(s)
json.dump(LOG, open("/tmp/callout_log.json", "w"), indent=1)
print(f"{len(LOG)} call-outs added")
