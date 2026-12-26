#!/usr/bin/env python3
"""Fold the post hoc results of steps 21 and 22 into the manuscript builder."""
import io

P = "/mnt/project-files/paperb/build/code/13_manuscript.py"
src = io.open(P, encoding="utf-8").read()
lines = src.split("\n")


def line_of(prefix, start=0):
    for i in range(start, len(lines)):
        if lines[i].startswith(prefix):
            return i
    raise SystemExit("not found: " + prefix[:60])


# ---------------------------------------------------------------- A: loads
i = line_of("hd = json.load(")
lines.insert(i + 1, 'pos = json.load(open(f"{OUT}/posthoc_results.json"))\n'
                    'fam = json.load(open(f"{OUT}/family_interval.json"))')

# ------------------------------------------------- B: replace the paragraph
a = line_of('P("Crizotinib and ALK is the clearest case')
b = line_of('P("Four further pairs met the widened', a)
new = '''cz = [f for f in pos["focus_pairs"] if f["drug"] == "Crizotinib"][0]
dc = [f for f in pos["focus_pairs"] if f["drug"] == "PF-00299804"][0]
fe = pos["finer_encoding"]
_fe = pd.read_parquet(f"{OUT}/posthoc_finer_encoding.parquet")
CZ_FINE = _fe[(_fe["drug"] == "Crizotinib") & (_fe["target_gene"] == "ALK")].iloc[0]
P("Crizotinib and ALK is the clearest case in substance. ALK expression and "
  "rearrangement are established biomarkers of crizotinib response, yet "
  "across the panel the marginal correlation with the logarithm of the "
  "half-maximal inhibitory concentration is +0.122 at p of 0.047, opposite "
  "to the claim. Within lineages the correlation is -0.160, and adding ALK "
  "expression to lineage raises out-of-fold R-squared by 0.135, the third "
  "largest increment among all 482 pairs. A marginal analysis would have "
  "rejected the claim.")
P("The checks hold where they were run. Adding growth rate leaves the "
  "increments unchanged, and adding the expression of the compound's other "
  "named targets changes afatinib's from 0.056 to 0.052. The two permutation "
  "nulls were run on the four pairs the scan classified as masked: afatinib "
  "and CP724714 against ERBB2, ponatinib against PDGFRA and AZD3759 against "
  "EGFR. For each of those, the masked classification arose in 0 of 400 draws "
  "under free permutation of the marker and 0 of 400 under permutation within "
  "lineage, and the observed increment exceeded all 400 draws of the stricter "
  "null, giving an empirical p of 0.0025. The per-lineage detail follows the "
  "pharmacology: the ERBB2 cases are carried by breast and, for CP724714, by "
  "liver and esophagogastric lines (Figure 2A, 2B).")
P("The two pairs reported as masked in substance were left without the three "
  "checks in the frozen analysis, and we ran them afterwards. Everything in "
  "this paragraph and the next is post hoc: no preregistration covers it, the "
  "frozen scan is unchanged, and the counts reported above stand as "
  "deposited. For crizotinib against ALK the masked classification arose in "
  "{cz_free} of {nd} draws under free permutation of the marker and {cz_win} "
  "of {nd} under permutation within lineage, and the observed increment "
  "exceeded every draw of the stricter null, giving an empirical p of "
  "{cz_p:.4f}. Adding growth rate moves the increment from {cz_inc:.4f} to "
  "{cz_gr:.4f}, and adding MET and ROS1 expression raises it to {cz_tg:.4f}. "
  "Dacomitinib against ERBB2 behaves the same way, {dc_free} and {dc_win} of "
  "{nd} draws and an empirical p of {dc_p:.4f}, with the increment moving "
  "from {dc_inc:.4f} to {dc_gr:.4f} and then {dc_tg:.4f}. The "
  "leave-one-lineage-out jackknife is less reassuring for crizotinib. Only "
  "{cz_nlin} lineages carry the 15 models the jackknife requires; the "
  "increment stays positive in all {cz_nlin} drops, between {cz_lo:.4f} and "
  "{cz_hi:.4f}, but the lower bound stays above zero in only {cz_ok} of them, "
  "and dropping lymphoid lines alone takes the increment to {cz_min:.4f}. "
  "Dacomitinib is steadier: {dc_nlin} lineages, the increment between "
  "{dc_lo:.4f} and {dc_hi:.4f} and the lower bound above zero in {dc_ok} of "
  "them, weakest when breast lines are dropped.".format(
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
      dc_ok=dc["jackknife"]["n_ci_lo_positive"]))
P("Two further post hoc checks weaken the surviving set. An interval that "
  "pools {fa} fold assignments with {bpa} bootstrap draws in each, so that it "
  "carries fold assignment as well as resampling, widens the median half "
  "width of the {fn} claims from {hw0:.4f} to {hw1:.4f} and moves {fmv} of "
  "them: {f_se} drop from surviving to inconclusive, linsitinib against IGF1R "
  "and rucaparib against PARP1, and {f_le} from lineage explained to "
  "inconclusive, leaving {f_s} surviving, {f_e} explained and {f_i} "
  "inconclusive within the claim family. A finer encoding costs more. "
  "Replacing the lineage indicator with Oncotree primary disease, with any "
  "group below 15 models folded back into its lineage, raises the median "
  "number of groups from {g0} to {g1}, halves the increment on the surviving "
  "pairs, median ratio {ratio:.2f}, and leaves {still} of the {tot} of them "
  "still surviving; most of the rest become inconclusive as the intervals "
  "widen. Crizotinib against ALK does not hold there at all: on {cz_n} models "
  "spread over {cz_g} disease groups its increment falls from {cz_c:.4f} to "
  "{cz_f:.4f} with a lower bound of {cz_fl:.4f}, so the finer encoding "
  "absorbs it. The claim it recovers is real at the lineage encoding and "
  "fragile below it, and the surviving count should be read as specific to "
  "the encoding named in the method.".format(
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
      cz_fl=CZ_FINE["ci_lo_fine"]))'''
lines[a:b] = new.split("\n")

# ------------------------------------------------------- D: the limitations
src = "\n".join(lines)
old = ('"fold-assignment share of Section 3.5. A nested scheme combining the two "\n'
       '  "was not run. The two permutation nulls of Section 2.6 cover the four pairs "\n'
       '  "the scan classified as masked, not the two reported as masked in "\n'
       '  "substance, and no independent pharmacogenomic panel was used to replicate "\n'
       '  "the surviving claims, so discovery and validation are not separated here. "\n'
       '  "Lineage is modeled as a one-hot encoding of the Oncotree "\n'
       '  "lineage, which is coarse. Supplementary Note 1 tests that in the one "\n'
       '  "place where a finer public annotation exists, and the ERBB2 signal "\n'
       '  "survives the finer split, but 45 labelled breast models cannot settle "\n'
       '  "the question and no comparable annotation is available for the other "\n'
       '  "lineages. ')
new = ('"fold-assignment share of Section 3.5, and the post hoc interval of "\n'
       '  "Section 3.3 pools the two. Independent replication in a second "\n'
       '  "pharmacogenomic panel was not performed in this study, so discovery and "\n'
       '  "validation are not separated here; ten of the surviving compounds appear "\n'
       '  "in the primary PRISM Repurposing screen, and the cell lines shared with "\n'
       '  "that screen were not checked, which makes it the natural next test rather "\n'
       '  "than a result we report. Lineage is modeled as a one-hot encoding of the "\n'
       '  "Oncotree lineage, which is coarse, and the surviving count depends on "\n'
       '  "that choice: the post hoc finer encoding of Section 3.3 keeps six of the "\n'
       '  "fifteen surviving pairs and absorbs crizotinib against ALK altogether. "\n'
       '  "A finer encoding is also a harder test, since it spends degrees of "\n'
       '  "freedom on groups of 15 models, and we report both rather than choose "\n'
       '  "between them. ')
if old not in src:
    raise SystemExit("limitation text not found")
src = src.replace(old, new, 1)

io.open(P, "w", encoding="utf-8").write(src)
print("patched")
