#!/usr/bin/env python3
"""Second round of corrections.

1  Provenance: nothing has been submitted and the critiques are not a journal
   review, so the documents say the analyses were added during revision, after
   the main scan was frozen.
2  Section 3.3: under the finer encoding the increments shrink; the intervals
   do not widen. Checked against posthoc_finer_encoding.parquet.
3  Section 3.3: name which claims hold and which fall.
4  Abstract and cover letter carry the finer-encoding count.
5  Crizotinib against ALK presented as an association that depends on disease
   structure within the lymphoid lines; the ERBB2 cases lead.
6  The two jackknife figures for dacomitinib reconciled.
7  Section 3.7 and Supplementary Note 1 qualified to the frozen five.
"""
import io
import textwrap

M = "/mnt/project-files/paperb/build/code/13_manuscript.py"
lines = io.open(M, encoding="utf-8").read().split("\n")


def bounds(anchor):
    hit = [i for i, l in enumerate(lines) if anchor in l]
    if len(hit) != 1:
        raise SystemExit(f"anchor not unique ({len(hit)}): {anchor[:60]}")
    i = hit[0]
    while not lines[i].lstrip().startswith("P("):
        i -= 1
    depth, j = 0, i
    while True:
        depth += lines[j].count("(") - lines[j].count(")")
        if depth <= 0 and j >= i:
            break
        j += 1
    return i, j


def rewrite(anchor, text, tail=""):
    i, j = bounds(anchor)
    w = textwrap.wrap(" ".join(text.split()), 70, break_on_hyphens=False)
    out = ['P("' + w[0] + ' "'] + ['  "' + x + ' "' for x in w[1:-1]]
    out.append('  "' + w[-1] + '"' + tail + ")")
    lines[i:j + 1] = out


# ------------------------------------------------------------ 1  provenance
rewrite("The second is the stricter test",
        "Fold assignment moves the estimate, and a method paper has to say by "
        "how much. Each reported pair was retested under 60 independent fold "
        "assignments, and we report the share of runs giving each "
        "classification. For the masked cases we added two further nulls "
        "built on the real marker and response vectors: the marker permuted "
        "freely, and the marker permuted within lineage, which keeps its "
        "between-lineage structure exactly and removes any within-lineage "
        "association. The second is the stricter test, because it asks "
        "whether lineage structure alone can fake the classification. Each "
        "ran 400 times per case, on the four pairs the scan classified as "
        "masked. The two pairs that meet the masked condition but clear the "
        "survival margin were outside that frozen set; Section 3.3 reports "
        "the same two nulls for them, run after the scan was frozen.")

# ------------------------------------------------- 3.1  the PARP claims
rewrite("The claims that survive correspond to established pharmacology",
        "The claims that survive correspond to established pharmacology. The "
        "largest increments belong to nutlin-3a against MDM2 expression "
        "(0.144), the BH3 mimetics against BCL2 (0.103 to 0.140), and the "
        "poly(ADP-ribose) polymerase inhibitors against PARP1 (0.045 to "
        "0.055), with sapitinib and AZD8931 against ERBB2 and cetuximab "
        "against EGFR between them. The four PARP1 claims and cetuximab do "
        "not hold under the finer encoding of Section 3.3.")

# --------------------------------------------- 3.3  crizotinib, reworked
rewrite("Crizotinib and ALK is the clearest case in substance",
        "Crizotinib and ALK is the largest of these estimates. ALK "
        "expression and rearrangement are established biomarkers of "
        "crizotinib response, yet across the panel the marginal correlation "
        "with the logarithm of the half-maximal inhibitory concentration is "
        "+0.122 at p of 0.047, opposite to the claim. Within lineages the "
        "correlation is -0.160, and adding ALK expression to lineage raises "
        "out-of-fold R-squared by 0.135. A marginal analysis would have "
        "rejected the claim, but the estimate does not survive a finer "
        "grouping, and the two ERBB2 cases are the steadier examples.")

# ------------------------------- 3.3  the post hoc paragraph, two jackknives
rewrite("jackknife is weaker for crizotinib",
        "The two pairs reported as masked in substance carried none of the "
        "three checks in the frozen analysis, so we ran them afterwards. "
        "This paragraph and the next are post hoc: they were added during "
        "revision, after the scan was frozen, and they change none of its "
        "counts. For crizotinib against ALK the masked classification arose "
        "in {cz_free} of {nd} draws under free permutation of the marker and "
        "{cz_win} of {nd} within lineage, with the increment above every "
        "draw of the stricter null, an empirical p of {cz_p:.4f}. Adding "
        "growth rate moves the increment from {cz_inc:.4f} to {cz_gr:.4f}, "
        "and adding MET and ROS1 expression raises it to {cz_tg:.4f}. "
        "Dacomitinib against ERBB2 behaves the same way, {dc_free} and "
        "{dc_win} of {nd} draws and an empirical p of {dc_p:.4f}, with the "
        "increment moving from {dc_inc:.4f} to {dc_gr:.4f} and then "
        "{dc_tg:.4f}. The jackknife is weaker for crizotinib. Only "
        "{cz_nlin} lineages carry the 15 models it requires; the increment "
        "stays positive in all {cz_nlin} drops, between {cz_lo:.4f} and "
        "{cz_hi:.4f}, but its lower bound clears zero in only {cz_ok}, and "
        "dropping lymphoid lines alone takes it to {cz_min:.4f}. "
        "Dacomitinib holds more widely: {dc_nlin} lineages, the increment "
        "between {dc_lo:.4f} and {dc_hi:.4f} and the lower bound above zero "
        "in {dc_ok} of them on these fold draws and 11 of {dc_nlin} on those "
        "of Supplementary Note 1, weakest when breast lines are dropped "
        "(Figure S5).",
        tail=""".format(
      nd=pos["null_draws"],
      cz_free=cz["null_free_permutation"]["masked_classifications"],
      cz_win=cz["null_within_lineage_permutation"]["masked_classifications"],
      cz_p=cz["null_within_lineage_permutation"]["empirical_p"],
      cz_inc=cz["increment"],
      cz_gr=cz["covariate_checks"]["plus_growth_rate"],
      cz_tg=cz["covariate_checks"]["plus_growth_and_other_targets"],
      dc_free=dc["null_free_permutation"]["masked_classifications"],
      dc_win=dc["null_within_lineage_permutation"]["masked_classifications"],
      dc_p=dc["null_within_lineage_permutation"]["empirical_p"],
      dc_inc=dc["increment"],
      dc_gr=dc["covariate_checks"]["plus_growth_rate"],
      dc_tg=dc["covariate_checks"]["plus_growth_and_other_targets"],
      cz_nlin=cz["jackknife"]["lineages_dropped"],
      cz_lo=cz["jackknife"]["increment_min"],
      cz_hi=cz["jackknife"]["increment_max"],
      cz_ok=cz["jackknife"]["n_ci_lo_positive"],
      cz_min=cz["jackknife"]["increment_min"],
      dc_nlin=dc["jackknife"]["lineages_dropped"],
      dc_lo=dc["jackknife"]["increment_min"],
      dc_hi=dc["jackknife"]["increment_max"],
      dc_ok=dc["jackknife"]["n_ci_lo_positive"])""")

# --------------------------- 3.3  what the finer encoding does, and to whom
rewrite("Two further post hoc checks weaken the surviving set",
        "Two further post hoc checks weaken the surviving set. An interval "
        "that pools {fa} fold assignments with {bpa} bootstrap draws in "
        "each, so that it carries fold assignment as well as resampling, "
        "widens the median half width of the {fn} claims from {hw0:.4f} to "
        "{hw1:.4f} and moves {fmv} of them: {f_se} drop from surviving to "
        "inconclusive, linsitinib against IGF1R and rucaparib against PARP1, "
        "and {f_le} from lineage explained to inconclusive, leaving {f_s} "
        "surviving, {f_e} explained and {f_i} inconclusive within the claim "
        "family. Replacing the lineage indicator with Oncotree primary "
        "disease, with any group below 15 models folded back into its "
        "lineage, raises the median number of groups from {g0} to {g1} and "
        "leaves {still} of the {tot} surviving pairs still surviving: "
        "nutlin-3a against MDM2, sapitinib and AZD8931 against ERBB2, "
        "venetoclax and ABT-737 against BCL2, and dacomitinib against ERBB2. "
        "The four PARP1 claims, navitoclax against BCL2, cetuximab against "
        "EGFR, BAY AKT1 against AKT3 and crizotinib against ALK do not. "
        "Their intervals do not widen; the increments themselves fall, by a "
        "median factor of {ratio:.2f} on the surviving pairs, which is what "
        "confounding by disease inside a lineage looks like. Crizotinib "
        "against ALK falls furthest, from {cz_c:.4f} to {cz_f:.4f} with a "
        "lower bound of {cz_fl:.4f} on {cz_n} models over {cz_g} disease "
        "groups, and no disease group inside the lymphoid lines carries the "
        "association on its own. The surviving count should be read as "
        "specific to the encoding named in the method.",
        tail=""".format(
      fa=fam["fold_assignments"], bpa=fam["bootstrap_per_assignment"],
      fn=fam["pairs_rebuilt"], hw0=fam["median_half_width_frozen"],
      hw1=fam["median_half_width_pooled"],
      fmv=fam["pairs_that_change_class"],
      f_se=[c["n"] for c in fam["changes"]
            if c["verdict_frozen"] == "survives"][0],
      f_le=[c["n"] for c in fam["changes"]
            if c["verdict_frozen"] == "lineage_explained"][0],
      f_s=fam["classification_pooled"].get("survives", 0),
      f_e=fam["classification_pooled"].get("lineage_explained", 0),
      f_i=fam["classification_pooled"].get("inconclusive", 0),
      g0=fe["median_groups_lineage"], g1=fe["median_groups_fine"],
      ratio=fe["median_increment_ratio_on_frozen_survivors"],
      still=fe["frozen_survivors_still_surviving_fine"],
      tot=fe["frozen_survivors_rebuilt"],
      cz_n=CZ_FINE["n_models"], cz_g=CZ_FINE["groups_fine"],
      cz_c=CZ_FINE["increment_lineage"], cz_f=CZ_FINE["increment_fine"],
      cz_fl=CZ_FINE["ci_lo_fine"])""")

# ------------------------------------------------------------- 3.4  BH3
rewrite("Six compounds in the panel are annotated against BCL2",
        "Six compounds in the panel are annotated against BCL2, and they "
        "separate on biomarker behavior alone (Figure 2C). The three BH3 "
        "mimetics that bind BCL2 with high affinity all survive: ABT-737 "
        "with an increment of 0.140, navitoclax 0.130, and venetoclax 0.103; "
        "under the finer encoding of Section 3.3 ABT-737 and venetoclax "
        "hold and navitoclax does not. Of these, only venetoclax is "
        "BCL2-selective; ABT-737 and navitoclax also inhibit BCL-XL and "
        "BCL-W, so the class the test recovers is defined by engagement of "
        "BCL2 at high affinity rather than by selectivity for it. "
        "Sabutoclax and TW-37, both characterized as promiscuous BCL-2 "
        "family binders, are classified lineage explained, with increments "
        "of -0.000 and -0.004 despite marginal correlations of -0.30 and "
        "-0.27 at p below 1e-15, and obatoclax shows no association. The "
        "test was given no compound annotation and separated the two groups "
        "from the response data alone, the strongest single piece of "
        "evidence here that its output corresponds to pharmacological "
        "structure rather than to artifacts of the fitting procedure.")

# ------------------------------------------------- 3.7  the frozen five
rewrite("one lineage at a time leaves every masked increment positive across",
        "Four analyses test the procedure rather than apply it; "
        "Supplementary Note 1 reports them in full. The attrition is not "
        "peculiar to target-expression claims: on 5,000 pairs of five "
        "standard cytotoxics with the 1,000 most variable transcripts it "
        "runs at 99.6 percent (Figure S1). Principal components of the "
        "expression matrix, in place of the lineage indicator, keep 5 to 10 "
        "of the 15 survivors where lineage keeps 13, and recover only 76 to "
        "84 percent of a signal planted orthogonal to lineage that no "
        "correct adjustment should shrink (Figure S2). Dropping one lineage "
        "at a time leaves every masked increment positive across all 83 "
        "drops of the five candidates the scan classified as masked (Figure "
        "S3), crizotinib against ALK being outside that set and weaker, and "
        "splitting breast by receptor status places the ERBB2 correlation in "
        "the HER2-positive group without dissolving it, though at roughly 45 "
        "labelled models the intervals include zero (Figure S4). Varying the "
        "marginal threshold over a fifty-fold range leaves the surviving set "
        "unchanged, and varying the two margins over a five-fold range moves "
        "the surviving count among the 157 claims from 16 to 4, the "
        "inconclusive class absorbing the difference (Supplementary Table "
        "S1).")

src = "\n".join(lines)

# --------------------------------------------------------------- abstract
old_ab = ('"12 retain predictive value beyond it, and 60 are inconclusive. Effect "\n'
          '     "shrinkage, not lost power, accounts for that attrition: the adjusted "\n'
          '     "test loses at most 5 percent of power against a lineage-preserving "\n'
          '     "null. The test also recovers claims that lineage conceals."')
new_ab = ('"12 retain predictive value beyond it, and 60 are inconclusive. Effect "\n'
          '     "shrinkage, not lost power, accounts for that attrition. Under a finer "\n'
          '     "grouping by disease, 5 of the 12 hold. The test also recovers claims "\n'
          '     "that lineage conceals."')
if old_ab not in src:
    raise SystemExit("abstract anchor not found")
src = src.replace(old_ab, new_ab, 1)


# --------------------------- Supplementary Note 1: name the frozen five
old_n1 = '"No masked claim rests on a single tissue. Dropping one lineage at a time "'
new_n1 = '"No masked claim of the frozen set rests on a single tissue. Dropping one lineage at a time "'
if old_n1 not in src:
    raise SystemExit("note 1 anchor not found")
src = src.replace(old_n1, new_n1, 1)
old_n1b = '"others. Splitting breast by the "'
new_n1b = ('"others. Crizotinib against ALK is outside this set and is weaker: "\n'
           '  "dropping the lymphoid lines takes its increment from +0.141 to +0.012, "\n'
           '  "and Supplementary Note 2 reports it. Splitting breast by the "')
if old_n1b not in src:
    raise SystemExit("note 1 second anchor not found")
src = src.replace(old_n1b, new_n1b, 1)

io.open(M, "w", encoding="utf-8").write(src)
print("manuscript patched")
