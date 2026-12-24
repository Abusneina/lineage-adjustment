# Strategy document for the Section 4.1 limitations plus a desk-rejection audit.
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

OUT = "/mnt/project-files/paperb/out"
STAMP = os.environ["STAMP"]
PATH = f"{OUT}/{STAMP}_Strategies_for_Section_4_1_limitations.docx"

doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Cm(21.0), Cm(29.7)
for m in ("left_margin", "right_margin"):
    setattr(s, m, Cm(2.5))
for m in ("top_margin", "bottom_margin"):
    setattr(s, m, Cm(2.5))
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(8)
st.paragraph_format.line_spacing = 1.15

ACCENT = RGBColor(0x6B, 0x21, 0x6B)   # plum, not blue/brown/green

def H(text, size=14, space_before=14):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(size)
    r.font.color.rgb = ACCENT
    return p

def P(text, bold_lead=None, indent=0):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Cm(indent)
    if bold_lead:
        p.add_run(bold_lead).bold = True
    p.add_run(text)
    return p

def B(text):
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    return p

def FIELD(label, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(label + " ")
    r.bold = True
    p.add_run(text)
    return p

# ---------------------------------------------------------------- title
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Strategies for the Section 4.1 limitations")
r.bold = True
r.font.size = Pt(16)
r.font.color.rgb = ACCENT
t2 = doc.add_paragraph()
t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t2.add_run("with a desk-rejection audit of the manuscript of 24 December 2026, 15:14")
r.font.size = Pt(12)
t3 = doc.add_paragraph()
t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t3.add_run("Abdelmuhsen M. Abusneina, PhD  |  prepared 24 December 2026, Benghazi")
r.font.size = Pt(10)
r.italic = True

H("How to read this", 13, 16)
P("Section 4.1 of the current manuscript states ten limitations. This document takes each one in turn and says "
  "whether it can be addressed now, partly, or not at all, what the work would involve, how long it would take, "
  "whether it could overturn a reported result or only change how firmly that result is held, and whether it belongs "
  "in this paper or a later one. External replication comes first, because it is the only item that separates "
  "discovery from validation.")
P("The plans you pasted are folded into the same sections rather than answered separately. Ten of their "
  "recommendations are already in the 15:14 text and are listed below so that nobody repeats them. Three of their "
  "statements are wrong on fact for this setup, and those are corrected before the strategies, because two of them "
  "would lead to a promise in a cover letter that cannot be kept.")
P("Nothing in the manuscript was changed today. The 15:14 package stands as it is.")

# ---------------------------------------------------------------- part 1
H("1. Already in the 15:14 manuscript", 14)
P("One line each. These need no further work.")
items = [
 ("Survivor accounting.", "Section 3.1 and Table 1 state 15 surviving pairs out of 482, of which 12 fall inside the "
  "157-claim family, and the abstract carries both figures."),
 ("Crizotinib against ALK.", "One classification only. It is reported as surviving in the scan and as absorbed by the "
  "finer encoding, in the same paragraph, with both increments."),
 ("SLFN11.", "Moved out of the drug-against-own-target set and into Supplementary Note 1, where the second claim shape sits."),
 ("Table 2.", "The blank row is gone and the compound is named dacomitinib throughout, with PF-00299804 given once at "
  "first mention."),
 ("BCL2 selectivity.", "Venetoclax is described as BCL2-selective and navitoclax as binding BCL2, BCL-XL and BCL-W, "
  "which is what the release annotation supports."),
 ("Equivalence testing.", "The equivalence margin is applied two-sided, and Section 2.5 states the order in which the "
  "five classifications are evaluated."),
 ("Multiplicity.", "Benjamini-Hochberg is applied across all 482 pairs, not within the surviving set, and the q values "
  "are in the deposited table."),
 ("Margin sensitivity.", "Supplementary Table S1 reports the counts across a five-fold range of both margins, and the "
  "ordering by increment does not depend on them."),
 ("Fold variability.", "Section 3.5 reports the share of pairs whose classification is stable across 15 fold "
  "assignments, separately from the sampling interval."),
 ("Finer encoding.", "Section 3.3 reports the Oncotree primary-disease encoding in the text: 6 of the 15 surviving "
  "pairs hold, which is 5 of the 12 inside the claim family, and the increments shrink while the intervals narrow."),
]
for lead, body in items:
    B("")
    doc.paragraphs[-1].runs
    p = doc.paragraphs[-1]
    p.add_run(lead + " ").bold = True
    p.add_run(body)

# ---------------------------------------------------------------- part 2
H("2. Three statements in the pasted plans that do not hold here", 14)

P("", bold_lead="PRISM is not a few hours of compute. ")
doc.paragraphs[-1].add_run(
  "One plan calls external replication in PRISM computationally trivial. The compute is indeed small. Getting the data "
  "to the machine that runs the analysis is the obstacle. The two response files are 150,056,831 bytes "
  "(Repurposing_Public_24Q2_LFC_COLLAPSED.csv) and 72,456,953 bytes "
  "(Repurposing_Public_24Q2_Extended_Primary_Data_Matrix.csv). The reader that moves text between my working folder "
  "and the folder where those files sit delivers 32,768 bytes at a time, so they would take roughly 4,580 and 2,212 "
  "reads. The Google Drive connector refuses files above 10 MB. So the replication is a day of work once a reduced "
  "file exists, and it cannot start until one does. Section 3 below says exactly which file to ask for.")

P("", bold_lead="We have receptor status, not PAM50. ")
doc.paragraphs[-1].add_run(
  "One plan proposes PAM50 subtype as a finer lineage term for the breast lines. The annotation in hand for those "
  "lines is receptor status, which is not PAM50 and does not reconstruct it. A finer breast stratum can be built from "
  "receptor status, and that is worth doing, but it should be called receptor status in the text. Calling it PAM50 "
  "would be a claim about a classifier that was never run.")

P("", bold_lead="The crizotinib reclassification is already done in substance. ")
doc.paragraphs[-1].add_run(
  "One plan asks that crizotinib against ALK be reclassified as encoding-dependent. The 15:14 text reports the pair as "
  "surviving in the frozen scan at an increment of 0.1409 and as falling to 0.0099 with a lower bound of -0.0283 under "
  "the finer encoding, in the same paragraph. A reader learns that the claim depends on the encoding. Adding a formal "
  "label would be a change of presentation, and Section 3 below says what would have to accompany it.")

# ---------------------------------------------------------------- part 3
H("3. The limitations, one at a time", 14)

H("3.1 No independent replication in a second panel", 12, 12)
P("This is the limitation that decides how the paper is read. Every other item changes how firmly a result is held. "
  "This one decides whether the paper reports a discovery that was tested or a discovery that was not.")
FIELD("What is reachable.", "The PRISM Repurposing 24Q2 metadata can be read from here. "
  "Repurposing_Public_24Q2_Cell_Line_Meta_Data.csv is 157,294 bytes, which is five reads, and I opened its first "
  "page: the columns are ccle_name, row_id, pool_id, culture, depmap_id and screen. Its depmap_id column holds DepMap "
  "model identifiers of the ACH form, which is the same key as the 975 models in our GDSC panel, so the cell line "
  "join needs no name matching. The compound list "
  "(Repurposing_Public_24Q2_Extended_Primary_Compound_List.csv, 719,567 bytes, about 22 reads) and the treatment "
  "metadata (1,510,417 bytes, about 47 reads) are reachable at some cost. The two response matrices are not, for the "
  "reason given in Section 2.")
FIELD("What I have not computed.", "How many of the 975 panel models appear in PRISM, and how many of the 15 surviving "
  "compounds PRISM covers. Both numbers are obtainable but neither is in hand, and neither is stated anywhere in this "
  "document or in the manuscript. The 15:14 text says the screen covers many of these compounds and that the shared "
  "cell lines were not checked, which is what can be supported today.")
FIELD("How the compounds would join.", "PRISM identifies compounds by Broad identifiers of the form "
  "BRD-K58070273-001-03-3, which do not match GDSC compound names. The join should go through chemical structure, not "
  "names. The GDSC release file screened_compounds_rel_8.5_inchi.csv (60,969 bytes, two reads) carries DRUG_ID, "
  "DRUG_NAME, SYNONYMS, TARGET, TARGET_PATHWAY, CHEMBL_ID and INCHI_KEY, and the PRISM compound list carries "
  "structures for its own compounds. Matching on InChI key is exact where both sides have one.")
FIELD("What to ask for.", "One reduced file from the protocol channel, made the same way the expression subset was "
  "made: the collapsed log fold change values for the PRISM rows whose compounds match our 286 compounds by InChI "
  "key, restricted to the models shared with the GDSC panel, written as a parquet file of models by compounds. That "
  "file will be a few megabytes, and it travels. Ask in the same request for the two counts above, since the channel "
  "can compute them while it is in the data.")
FIELD("Cost.", "One day of my work once the file arrives. The analysis is the same procedure on a second response "
  "matrix.")
FIELD("Could it overturn a result.", "Yes. A surviving pair whose lineage-adjusted increment does not hold in PRISM "
  "becomes a panel-specific result, and the count in the abstract changes. This is the only strategy in this document "
  "that can remove a claim the paper currently makes.")
FIELD("Set the rule first.", "PRISM measures pooled viability as a log fold change over about five days; GDSC measures "
  "a fitted dose response. The two do not agree numerically even for real associations, so matching increments is the "
  "wrong test. State in advance that replication means the lineage-adjusted increment stays above the zero margin in "
  "the second panel, and report the increment pair without calling disagreement a failure of the marker when the "
  "assays differ.")
FIELD("This paper or later.", "This paper if the reduced file arrives in the next few days. If it does not, say in "
  "the cover letter that replication is the subject of a companion analysis, and do not name PRISM as done.")

H("3.2 Cell lines, not patients", 12, 12)
P("This cannot be addressed. You work computationally and the claim concerns response in people. Public tumor "
  "collections carry expression and outcome but not drug response of this kind, so no public resource closes the gap.")
FIELD("What closes it in the text.", "One sentence naming what would be needed: a treated cohort with pretreatment "
  "expression of the target and recorded response, analyzed with the same lineage adjustment. Naming the design shows "
  "the limitation is understood rather than conceded.")
FIELD("Cost, overturn, where.", "Ten minutes. No result changes. This paper, as wording.")

H("3.3 The estimand is predictive increment, not causal or clinical validity", 12, 12)
P("Section 4.1 and Section 2.2 already say this, and the classification names are defined in those terms. The one gap "
  "is that a reader who reads only the abstract does not meet the estimand. Adding six words to the Results sentence "
  "of the abstract would close it.")
FIELD("Cost, overturn, where.", "Ten minutes. No result changes. This paper.")

H("3.4 The inconclusive class", 12, 12)
P("Sixty claims sit in a class that means unresolved rather than refuted, and a reviewer will ask what would resolve "
  "them. The answer is in the data already here.")
FIELD("What to run.", "For each inconclusive pair, use the bootstrap spread to compute the number of models at which "
  "the interval would exclude the zero margin if the increment stayed where it is. That converts the class from a "
  "label into a statement about how much more data each claim needs.")
FIELD("Cost.", "A few hours on files in hand.")
FIELD("Could it overturn a result.", "No. It reclassifies nothing. It tells a reader which claims are underpowered "
  "and which are genuinely flat.")
FIELD("This paper or later.", "This paper. It is cheap and it answers the obvious question about the largest class in "
  "Table 1.")

H("3.5 The intervals hold the fold split fixed", 12, 12)
P("The post hoc pooled interval already carries both sources for the 157-claim family, where the median half width "
  "moves from 0.0129 to 0.0139 and five pairs change class. The gap is that it was not run over all 482 pairs.")
FIELD("Cost.", "Fifteen fold assignments by six hundred bootstrap draws over 482 pairs. The 157-claim version already "
  "took a long run on this machine, so the full version is one of the two most expensive items here.")
FIELD("Could it overturn a result.", "It would change the family-level counts, which are already reported with the "
  "pooled interval for the family. It would not change the scan's classifications, which are defined on the frozen "
  "fold assignment by design.")
FIELD("This paper or later.", "Later, or a supplementary table if a reviewer asks. The family result already carries "
  "the point.")

H("3.6 Lineage is a coarse one-hot encoding", 12, 12)
P("This is the strongest methodological objection to the paper, and the plans you pasted are right to put it high. "
  "They are wrong about the remedy. Choosing an encoding is the thing the paper cannot justify, so the answer is to "
  "report the whole curve rather than to choose a point on it.")
FIELD("What to run.", "Survivors, median increment and median half width at four levels of granularity: Oncotree "
  "lineage as published; Oncotree primary disease with groups below 15 models folded back, which is the post hoc "
  "analysis already run; primary disease with no fold-back; and one subtype level where annotation supports it, which "
  "for the breast lines means receptor status. One supplementary figure, one supplementary table.")
FIELD("Cost.", "Half a day on files in hand. Two of the four levels are already computed.")
FIELD("Could it overturn a result.", "No new overturn. It generalizes what Section 3.3 reports for one finer "
  "encoding, and it makes the dependence a measured quantity rather than a caveat.")
FIELD("This paper or later.", "This paper. After PRISM it is the single most valuable addition, and unlike PRISM it "
  "needs no new data.")
FIELD("On a formal encoding-dependent class in Table 1.", "Add it only together with that curve. A sixth class with "
  "nothing behind it raises the question of where its boundary sits, which is the question the curve answers. With the "
  "curve in the supplement, the class becomes a summary of a reported result.")

H("3.7 Hierarchical or regularized lineage terms", 12, 12)
P("This item is not in Section 4.1 but belongs with 3.6, and it is the one proposal in the pasted plans that could "
  "move a reported number in the paper's favor.")
FIELD("What it does.", "Under the finer encoding, each small group spends a degree of freedom on as few as 15 models, "
  "which is why increments shrink. Partial pooling, or a ridge penalty on the lineage terms with the penalty chosen "
  "out of fold, lets small groups borrow strength and separates the loss of granularity from the loss of precision.")
FIELD("Cost.", "A day to implement and check, on files in hand.")
FIELD("Could it overturn a result.", "Yes, and in the direction that favors the paper. It could restore some of the "
  "nine claims that fall under the finer encoding, which would change Section 3.3 and the figure of 5 of 12 that the "
  "abstract now carries.")
FIELD("How to keep it honest.", "Write the analysis down before running it, as an amendment to the preregistration, "
  "and report the outcome whichever way it falls. An analysis that was run first and described second will read as "
  "fishing, and the paper's case rests on its discipline about exactly this.")
FIELD("This paper or later.", "This paper only if it is preregistered and reported in full, including the result that "
  "the restored claims remain encoding-dependent if that is what happens. Otherwise later.")

H("3.8 Compound target annotation is not curated independently", 12, 12)
P("This is the limitation a reviewer can test in one search, so it should not be left open.")
FIELD("What is reachable.", "The ChEMBL connector works from here. It resolves named drugs: PF-00299804 returns "
  "dacomitinib, CHEMBL2110732. It does not resolve the internal compound labels that GDSC uses for tool compounds: "
  "EphB4_9721 and 965-D2 both return nothing. The scan covers 286 distinct compounds, so a name-based audit would "
  "leave a visible share unchecked. The release file named in Section 3.1 carries CHEMBL_ID and INCHI_KEY for many "
  "compounds, with gaps marked none, several, or left empty, so the audit should go by identifier and structure and "
  "report the residue.")
FIELD("One error found already.", "In that release file, AST-1306 and AS605240 both carry CHEMBL568150. They are "
  "different compounds with different annotated targets, so at least one of those identifiers is wrong in the release. "
  "That took ten minutes to find, which is the argument for running the audit rather than describing it.")
FIELD("What to run.", "Join each of the 482 pairs' compounds to ChEMBL by CHEMBL_ID where the release gives one and by "
  "InChI key otherwise, pull the annotated mechanism-of-action target, and report three counts: pairs where the "
  "release target agrees with ChEMBL, pairs where it disagrees, and pairs where no structure or identifier resolves.")
FIELD("Cost.", "Half a day with the connector.")
FIELD("Could it overturn a result.", "Yes. A disagreement removes a pair from the analysis set, so the counts in "
  "Table 1 can move, including the survivor count.")
FIELD("How to keep the frozen tables valid.", "Do not re-annotate the pairs by hand and rerun the scan. Keep the "
  "release annotation as the analysis set, report the agreement rate as a quality statement, and flag the "
  "disagreements in the deposited table. That answers the reviewer without invalidating the frozen results.")
FIELD("This paper or later.", "This paper.")

H("3.9 The two margins are conventions", 12, 12)
P("Section 4.1 is honest that 0.01 and 0.02 are chosen, and Supplementary Table S1 shows the counts are not fragile "
  "across a five-fold range. A principled margin would be better than a defended convention.")
FIELD("What to run.", "Calibrate the zero margin against the within-lineage permutation null: set it at the 95th "
  "percentile of the increments obtained when expression is permuted within lineage. That makes the margin the level "
  "of increment that lineage structure alone produces in these data, which is exactly what the margin is for. The "
  "null machinery is already written and has been run for two cases at 400 draws each.")
FIELD("Cost.", "The full permutation over 482 pairs is the most expensive run proposed in this document. A stratified "
  "sample of about 50 pairs spanning the increment range is half a day and supports the same statement.")
FIELD("Could it overturn a result.", "Yes, in principle, since the counts are defined against the margin. The "
  "direction is unknown until it is run.")
FIELD("This paper or later.", "Run the sampled version and report the calibrated margin beside the convention. The "
  "full calibration belongs in a later paper, where it can be the point rather than a check.")

H("3.10 One claim shape only", 12, 12)
P("Supplementary Note 1 already extends the test to variable transcripts against cytotoxics. Two further shapes are "
  "within reach of the data on the protocol channel's disk: copy number against response, and hotspot mutation against "
  "response. The copy number subsets there are 856,637 and 613,661 bytes and would travel; the damaging-mutation "
  "matrix is 300,957,482 bytes and would not; the hotspot matrix is 2,701,956 bytes, which is about 83 reads.")
FIELD("Cost.", "Two days, plus a reduced file for anything beyond the two small subsets.")
FIELD("Could it overturn a result.", "No. It adds a third shape; it does not touch the first two.")
FIELD("This paper or later.", "Later. Two shapes in one paper is enough, and a mutation matrix is binary, which "
  "changes the estimand and needs its own description.")

H("3.11 Dependency triangulation", 12, 12)
P("Not a Section 4.1 item, but it is in both pasted plans. For a surviving pair, ask whether the models' dependency on "
  "the target gene tracks their drug response. Agreement is evidence that the association is pharmacological rather "
  "than a feature of the expression matrix.")
FIELD("What is reachable.", "CRISPRGeneEffect.csv is 497,139,964 bytes on the protocol channel's disk and is not here. "
  "It needs the same treatment as the expression file: a reduced parquet of the 172 target genes against the shared "
  "models.")
FIELD("Cost, overturn, where.", "A day once the reduced file arrives. No reported number changes; it strengthens or "
  "weakens the reading of Section 3.7. Optional in this paper, after PRISM. Later is acceptable.")

H("3.12 Nested bootstrap", 12, 12)
P("Both plans propose resampling cell lines and refitting the fold assignment inside each draw.")
FIELD("Should it replace the primary interval.", "No. Keep the frozen paired bootstrap as primary, because it is what "
  "was preregistered and because the classifications are defined on it. Report a nested interval as a sensitivity "
  "analysis if at all. The pooled interval of Section 3.3 already carries both sources at a fraction of the cost and "
  "has already moved five pairs.")
FIELD("Cost, overturn, where.", "It multiplies the existing bootstrap by a fold refit, so for 482 pairs it is "
  "comparable to Section 3.5's full version. It would move a similar number of pairs to the pooled interval. Later.")

H("3.13 Specification curve", 12, 12)
P("A curve over encoding, margins, fold repeats and covariates subsumes 3.6 and part of 3.9, and it reports the share "
  "of specifications in which each claim holds. That is a more defensible shape of claim than a single classification, "
  "and it is the version of this work that a methods reviewer will like best.")
FIELD("Cost.", "A week over all 482 pairs. A day over the 15 survivors plus a stratified sample.")
FIELD("Could it overturn a result.", "It would change how the results are stated rather than what they are. A claim "
  "holding in 70 percent of specifications is the same evidence described more fully.")
FIELD("This paper or later.", "The restricted version as one supplementary figure, if time allows after 3.6 and 3.8. "
  "The full curve is the natural second paper, and it is a better second paper than another panel.")

H("3.14 The survey of prior work", 12, 12)
P("Section 4.1 already states that the survey rests on targeted searches and claims no exhaustive priority. A "
  "structured scoping search, with the strategy and the counts recorded, would let the Introduction keep its framing "
  "without that concession.")
FIELD("Cost, overturn, where.", "A day with the literature connectors, which are reachable. No result changes. "
  "Optional in this paper. If a reviewer presses, soften the priority sentence rather than add the review.")

H("3.15 A second panel other than PRISM", 12, 12)
P("I checked. The CTD2 host that serves CTRPv2 and the National Cancer Institute host that serves CellMiner are both "
  "refused by this session's network, and the DepMap download interface answers with a browser verification page "
  "rather than a file list. Any second panel would have to arrive the way the expression file did, through your own "
  "browser or from the protocol channel's disk. Do not name CTRPv2 or the NCI-60 panel in a cover letter as work in "
  "progress.")

# ---------------------------------------------------------------- part 4
H("4. Desk-rejection audit of the 15:14 manuscript", 14)
P("Four phases, against Bioinformatics. Only what is in the file is reported, with the line quoted. Where a no-fee "
  "journal would change the finding, that is said.")

H("4.1 Would an editor reject this in the first minute", 12, 12)
B("Scope. The paper is a procedure applied at panel scale with code and result tables deposited, which fits an "
  "Original Paper in the Gene expression section. The fit is defensible.")
B("Length and format. The body is 4,990 words against a limit of about 5,000, the abstract is 143 words against 150, "
  "the abstract is structured, and the cover letter is one page.")
B("Two defects an editor sees without reading. Data availability carries \"DOI [to be inserted on deposit]\", and the "
  "repository address https://github.com/Abusneina/lineage-adjustment does not yet resolve. Both are fixed by making "
  "the deposit, and both are blocking.")
B("Framing of the weak result. The abstract carries the 5 of 12 figure rather than hiding it, which removes the "
  "reviewer's best objection by stating it first.")
B("The real desk risk is novelty. The paper says of its own test that \"It is deliberately simple, because a "
  "procedure meant to be reused has to be auditable\". An editor may read that as standard covariate adjustment "
  "applied to a panel. The answer is in the paper, in the classification scheme and the counts, but it is not in the "
  "first two sentences of the abstract. Sharpening the Motivation sentence is the cheapest change with the largest "
  "effect on whether the paper reaches reviewers.")

H("4.2 Triage", 12, 12)
P("Before submission: the Zenodo deposit and the repository; the target annotation audit of 3.8; the encoding curve "
  "of 3.6. If the reduced PRISM file arrives in time, that too. If a reviewer asks: the inconclusive-class power "
  "statement of 3.4, the calibrated margin of 3.9, and the nested interval of 3.12. Leave the rest to later papers.")

H("4.3 Section by section", 12, 12)
P("Six wording items, each quoted from the file. None is a defect of substance.")
B("Introduction, opening sentence: \"The large cancer cell line panels have become the default proving ground for "
  "molecular biomarkers.\" Figurative. A plain replacement reads better and costs nothing.")
B("Introduction: \"the claim built on them may still be empty.\" Figurative.")
B("Methods 2.6: \"because it asks whether lineage structure alone can fake the classification.\" Colloquial for a "
  "methods section. Say reproduce.")
B("Results 3.4: \"The checks hold where they were run.\" This reads as a hedge with no content. The checks and their "
  "scope are in the next two sentences, so either name them here or delete the line.")
B("Discussion: \"Lineage does not only manufacture associations.\" Figurative, and the sentence after it does the "
  "work.")
B("Discussion: \"the strongest single piece of evidence here that its output corresponds to pharmacological "
  "structure.\" This is the strongest claim in the paper. It is defensible as written, because of the word here, and "
  "a reviewer will still test it. \"The clearest internal evidence\" would hold the same ground with less exposure.")
P("Two statements that are fine in register but state a comparison with the number in the neighboring sentence rather "
  "than beside it: \"Dacomitinib holds more widely\" and \"The jackknife is weaker for crizotinib\". Style only.")
P("Checked and correct in this version: Section 3.7, Supplementary Note 1 and the Figure S3 caption all read \"the "
  "five candidates tested\", which matches the scan, where four were classified as masked and dacomitinib as "
  "surviving. The class-agreement figure of 467 of 482 and the two jackknife counts for dacomitinib, 13 of 17 on the "
  "post hoc folds against 11 of 17 in the frozen run, are stated rather than reconciled away. I found no numerical "
  "contradiction in the 15:14 text.")

H("4.4 The cover letter", 12, 12)
P("One page, signed, names the Gene expression section, states the scope hook and states the limitation. It names no "
  "editor by name and suggests no reviewers. Bioinformatics does not require suggested reviewers, so neither is a "
  "defect there. For a no-fee journal the section name and any fee sentence would change, and some such journals do "
  "require suggested reviewers, which would mean three or four names with addresses and no co-authorship within five "
  "years.")

# ---------------------------------------------------------------- part 5
H("5. The journal decision", 14)
P("One thing to check before deciding, which I could not verify in this session: whether Bioinformatics now charges "
  "an article processing fee for every accepted paper or only for open access chosen by the author. That matters more "
  "than anything else in this document, because the fee is decisive for you. Check it on the journal's own charges "
  "page, and check whether Libya appears on the Research4Life country list that Oxford University Press uses for fee "
  "waivers, since that would settle it either way. I have not read either page today and I am not going to assert a "
  "figure I have not read.")
P("The submission itself is ready apart from the deposit. The decision between Bioinformatics and a journal with no "
  "author fee is yours, and the manuscript as written suits either, since the only journal-specific parts are the "
  "cover letter, the section name and the reference style.")

# ---------------------------------------------------------------- part 6
H("6. What to do, in order", 14)
P("Blocking first, then the two cheap analyses that can change a count, then the one that separates discovery from "
  "validation.")
rows = [
 ("Zenodo deposit and public repository", "No", "Yes, blocking", "Hours"),
 ("Target annotation audit against ChEMBL", "Yes, counts can move", "Yes", "Half a day"),
 ("Encoding curve, four levels of granularity", "No", "Yes", "Half a day"),
 ("PRISM replication, if the reduced file arrives", "Yes, a claim can fall", "Yes if possible", "A day"),
 ("Inconclusive-class power statement", "No", "If time allows", "Hours"),
 ("Calibrated margin on a sampled null", "Yes, in principle", "If time allows", "Half a day"),
 ("Regularized lineage terms, preregistered", "Yes, in the paper's favor", "Only if preregistered", "A day"),
 ("Dependency triangulation with Chronos", "No", "No", "A day"),
 ("Nested bootstrap over all 482 pairs", "Family counts only", "No", "Long run"),
 ("Specification curve, restricted", "Restates rather than changes", "No", "A day"),
 ("Third claim shape, copy number or mutation", "No", "No", "Two days"),
 ("Structured scoping search of prior work", "No", "No", "A day"),
]
tbl = doc.add_table(rows=1, cols=4)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tbl.rows[0].cells
for c, txt in zip(hdr, ("Item", "Can it change a conclusion", "Before submission", "Effort")):
    c.paragraphs[0].clear() if hasattr(c.paragraphs[0], "clear") else None
    r = c.paragraphs[0].add_run(txt)
    r.bold = True
    r.font.size = Pt(10)
for a, b, c, d in rows:
    cells = tbl.add_row().cells
    for cell, txt in zip(cells, (a, b, c, d)):
        run = cell.paragraphs[0].add_run(txt)
        run.font.size = Pt(10)
for row in tbl.rows:
    for cell in row.cells:
        cell.paragraphs[0].paragraph_format.space_after = Pt(2)

P("")
P("Everything in the right-hand column is work on data already in hand or already reachable, apart from PRISM and "
  "Chronos, which both wait on one reduced file from the protocol channel. That request is the single action that "
  "unblocks the most of this list.", bold_lead="One request unblocks two items. ")

doc.save(PATH)
print(PATH)
import subprocess
print(subprocess.run(["python3","-c",
 "import docx,sys;d=docx.Document(sys.argv[1]);print('paragraphs',len(d.paragraphs));"
 "t=' '.join(p.text for p in d.paragraphs);print('words',len(t.split()));"
 "print('em-dash',t.count(chr(8212)));"
 "print('banned',[w for w in ['verdict','novel','comprehensive','crucial','rules out','proves','paramount','groundbreaking','delve','testament'] if w in t.lower()])",
 PATH],capture_output=True,text=True).stdout)
