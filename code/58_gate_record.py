"""Record of the second gate round: every change, and the desk-rejection test."""
import json, os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_LINE_SPACING

STAMP = os.environ["STAMP"]
ROOT = "/mnt/project-files/paperb/build"
LOG = json.load(open(f"{ROOT}/out/gate_round2_log.json"))

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(2.5))
doc.styles["Normal"].font.name = "Times New Roman"
doc.styles["Normal"].font.size = Pt(11)


def P(text, bold=False, size=11, space=6, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    return p


P("Record of the second gate round", bold=True, size=15, space=4)
P(f"Lineage-adjustment manuscript, Gene Reports submission set {STAMP}",
  size=11, space=14)
P("Part 1 lists every change made in this round, with the wording before and "
  "after it and the reason. Part 2 is the desk-rejection test. No result, "
  "count, interval or classification changed; the corrections to the "
  "encoding-curve and power statements bring the text into line with the "
  "result files, which were not recomputed.", space=14)

P("Part 1. Changes in this round", bold=True, size=13, space=8)
for i, row in enumerate(LOG, 1):
    fname, before, after, note = row
    P(f"{i}. {note}  [{fname}]", bold=True, size=10, space=3)
    clean = lambda t: t.replace('P("', "").replace('"', "").replace("  ", " ").strip()
    P("Before: " + clean(before)[:700], size=10, space=2, italic=True)
    P("After: " + clean(after)[:700], size=10, space=10)

doc.add_page_break()
P("Part 2. Desk-rejection test", bold=True, size=13, space=8)

P("The journal's own words", bold=True, size=12, space=6)
P("Gene Reports states that it publishes research advancing the "
  "understanding of genes and gene systems, and lists among its topics "
  "computational and statistical approaches to gene and genome analysis, "
  "including studies using machine learning, provided they are supported by "
  "experimental validation or yield clear biological insight. The listed "
  "article types include methods papers and resource reports. The admitting "
  "clause for this manuscript is the second arm of that condition, clear "
  "biological insight, since the study performs no experiment. Read on the "
  "publisher's page for the journal, ISSN 2452-0144; the copy read on 26 "
  "December 2026 was stored on 22 December 2026, and the same clause was "
  "read directly in the browser on 25 December 2026.", space=10)

P("Papers the journal has published on the nearest topics", bold=True,
  size=12, space=6)
for t in [
    "Fu et al. (2022), Gene Reports 27:101597, transcriptome comparison of "
    "sarcoidosis and COVID-19 with enrichment, protein interaction and "
    "regulatory network analysis. Computational throughout, with no "
    "experiment, ending in named candidate genes.",
    "Molina-Mora (2022), Gene Reports 27:101554, phylogenetic, selection and "
    "docking analysis of one SARS-CoV-2 spike mutation. Computational "
    "throughout, ending in a claim about one variant.",
    "Ghorbani et al. (2022), Gene Reports 26:101537, phylogeny and "
    "single-nucleotide polymorphism analysis of SARS-CoV-2 genomes. "
    "Computational throughout.",
    "Maghembe et al. (2025), Gene Reports 39:102198, whole-genome analysis of "
    "one bacterial isolate, with antibiotic susceptibility testing performed "
    "in the laboratory.",
    "Diven et al. (2025), Gene Reports 41:102332, and Liu and Serra (2025), "
    "Gene Reports 40:102252, single-gene mechanism studies performed at the "
    "bench.",
]:
    P("\u2022 " + t, size=10, space=6)
P("Three of the five computational papers above carry no experiment, so a "
  "paper without one is within what this journal publishes. All five, "
  "however, end in a statement about named genes, and none is a statistical "
  "methods paper. That is where this manuscript differs, and it is the "
  "ground on which an editor would reject it. These are the papers "
  "retrievable in PubMed; the journal is not indexed there in full, so the "
  "sample is partial.", space=12)

P("What this manuscript adds", bold=True, size=12, space=6)
P("None of those papers tests whether the lineage of the cell lines accounts "
  "for the gene-level association it reports. This manuscript supplies that "
  "test, applies it to 482 drug and target-gene pairs, and reports which "
  "gene-expression claims hold once lineage is adjusted for and which do "
  "not, with independent CRISPR screens corroborating 8 of the 14 survivors "
  "they could test. The classified table of all 482 pairs is a reference "
  "resource of the kind the scope names.", space=12)

P("The editor's most likely rejection letter", bold=True, size=12, space=6)
P("Dear Dr Abusneina, thank you for submitting your manuscript to Gene "
  "Reports. After an initial assessment I have decided not to send it for "
  "review, for the following reasons.", size=10, space=8, italic=True)
for n, t in [
    ("One", "The manuscript is a statistical methods paper. Its title and "
            "abstract describe a testing procedure, its classifications and "
            "its out-of-fold statistics. Gene Reports publishes research "
            "advancing the understanding of genes and gene systems, and the "
            "advance here is in the analysis rather than in knowledge of any "
            "gene. A journal of statistical methodology or computational "
            "biology would be the better home."),
    ("Two", "The study performs no experiment. Our scope admits "
            "computational work supported by experimental validation or "
            "yielding clear biological insight, and the principal result "
            "here is that a majority of previously reported associations do "
            "not survive adjustment. A negative reanalysis of public data is "
            "not in itself the biological insight the scope requires."),
    ("Three", "The data are entirely public and previously published, and "
              "the manuscript reports no new measurement. Reanalyses of "
              "existing panels are common, and it is not clear from the "
              "abstract what a reader of this journal would learn about any "
              "gene that is not already known."),
]:
    P(f"Reason {n}. {t}", size=10, space=8, italic=True)

P("What the manuscript does about each", bold=True, size=12, space=6)
for t in [
    "Reason one. The abstract opens on genes and drug response rather than "
    "on the procedure, the Conclusions open on what a marginal correlation "
    "between a gene's expression and a drug's response does and does not "
    "show, and the cover letter states in the scope's own terms that the "
    "work yields biological insight about genes as well as a procedure. The "
    "title, however, still leads with the method and names no gene. It is "
    "the first thing an editor reads, and it is the single largest remaining "
    "risk. A title naming the gene-level outcome would answer this reason; "
    "the present title stands as the author chose it.",
    "Reason two. The surviving claims are named in the abstract, the "
    "Conclusions, the highlights and the letter: BCL2, ERBB2 and MDM2 "
    "against their own inhibitors, with 8 of 14 corroborated by published "
    "CRISPR knockout screens. The masked class is the positive result that "
    "answers the charge of a merely negative paper, since adjustment returns "
    "ERBB2 associations that the marginal test rejects. The letter states "
    "that the CRISPR screens are used for corroboration and not as "
    "validation performed here, so the distinction is not left to the "
    "editor.",
    "Reason three. The contribution is a procedure, a preregistration, a "
    "deposited implementation and a classified table of all 482 pairs with "
    "their intervals and q values. The scope names resource-generating "
    "studies and methods papers among the article types it accepts, and the "
    "letter points to the archived release and the preregistration.",
]:
    P("\u2022 " + t, size=10, space=6)

P("Remaining risk", bold=True, size=12, space=6)
P("Moderate. The admitting clause is read as written and three of the "
  "journal's own computational papers carry no experiment, so the absence of "
  "an experiment is not by itself disqualifying. The risk is that an editor "
  "reading the title alone places the paper as methodology and declines it "
  "without reaching the gene-level findings. Acceptance cannot be promised. "
  "If the paper is returned without review, Computational Biology and "
  "Chemistry (Elsevier) takes method papers on the subscription route with "
  "no author fee, and Cancer Genetics is a second such option.", space=10)

P("What was not checked", bold=True, size=12, space=6)
for t in [
    "The journal's author guide on its own submission site was not opened "
    "today; the article types and the scope clause come from the publisher's "
    "journal page. Word and figure limits should be confirmed in the "
    "submission system before upload.",
    "The comparison above rests on the Gene Reports papers retrievable in "
    "PubMed, which does not index the journal in full. A search of the "
    "journal's own archive would give a fuller picture.",
]:
    P("\u2022 " + t, size=10, space=6)

path = f"{ROOT}/{STAMP}_Record_of_the_gate_round.docx"
doc.save(path)
print(f"wrote {path} with {len(LOG)} changes")
