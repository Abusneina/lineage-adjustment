"""Step 59: the final wording of the manuscript and the supplement.

Each entry replaces one passage; a passage that is absent stops the build.
"""


def runs_of(doc):
    for p in doc.paragraphs:
        yield from p.runs
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    yield from p.runs


def apply(doc, pairs):
    for old, new in pairs:
        n = 0
        for r in runs_of(doc):
            if old in r.text:
                r.text = r.text.replace(old, new)
                n += 1
        if not n:
            raise SystemExit("passage not found: " + old[:90])


ABSTRACT = (
    "Associations between the expression of a gene and the response to a drug "
    "across cancer cell lines are widely used to infer the role of that gene "
    "in drug action. Tissue lineage influences both expression and response, "
    "so such an association can arise from lineage alone, and no standard "
    "procedure tests whether it persists after adjustment. We tested 482 drug "
    "and target-gene pairs in the Genomics of Drug Sensitivity in Cancer panel "
    "for incremental out-of-fold predictive value beyond a one-hot encoding of "
    "lineage. Of the 157 claims with marginal support, 85 were explained by "
    "lineage, 12 retained predictive value and 60 were inconclusive. BCL2, "
    "ERBB2 and MDM2 expression each predicted response to at least one "
    "inhibitor of their own product under every encoding tested. Published CRISPR knockout screens corroborated 8 of the 14 "
    "surviving pairs that could be tested and none of the four PARP1 claims. "
    "Lineage also concealed associations: ERBB2 expression was associated with "
    "afatinib response within lineages, although the panel-wide correlation "
    "was not significant. In two dependency screens, the same adjustment "
    "removed 75 and 92 percent of associations; effect estimates decreased "
    "while standard errors did not increase, a pattern inconsistent with loss "
    "of power. The number of surviving claims depended on the encoding: 12 as "
    "registered, 5 under a finer grouping by disease and 6 when that grouping "
    "was penalized. A gene-level biomarker claim drawn from a cell line panel "
    "therefore requires a lineage-adjusted estimate before it is taken as "
    "evidence that the gene's product influences drug response.")

MAIN = [
    ("provides the worked example (OSF registration",
     "was used to apply the test (OSF registration"),
    ("The preregistration of the worked example is public",
     "The preregistration of the glutaminase study is public"),
    ("A marginal correlation between a gene's expression and a drug's response "
     "in a cell line panel is not by itself evidence that the gene's product "
     "drives that response. Of the 157 claims examined here, the majority are "
     "explained by the lineage of the lines in which they were measured, a "
     "minority retain predictive value after adjustment, among them BCL2, "
     "ERBB2 and MDM2 against their own inhibitors, and a further group, ERBB2 "
     "claims among them, is concealed by lineage and is detected only once "
     "lineage is adjusted for.",
     "BCL2, ERBB2 and MDM2 expression each predict response to at least one "
     "inhibitor of their own product beyond tissue lineage, under every "
     "lineage encoding tested. Most other claims did not meet this standard: "
     "of 157 with marginal support, 85 are explained by lineage and 60 are "
     "inconclusive under the registered encoding. Lineage also conceals "
     "associations, among them that of ERBB2 expression with afatinib "
     "response. A marginal correlation between a gene's expression and a "
     "drug's response is therefore insufficient evidence that the gene's "
     "product influences that response."),
    ("so whether they hold determines what is attributed to a gene",
     "so the validity of these associations determines which functions are "
     "attributed to a gene"),
    ("as its pharmacogenomic landscape showed directly (Iorio et al., 2016)",
     "as reported in a pharmacogenomic analysis of the panel (Iorio et al., 2016)"),
    ("The correlation and its p value are computed correctly; the inference "
     "about the gene is not thereby supported.",
     "The correlation and its p value can be computed correctly while the "
     "inference about the gene remains unsupported."),
    ("biomarkers found that way were more likely to hold in clinical trials",
     "biomarkers identified in this way were more likely to be effective in "
     "clinical trials"),
    ("What is missing is the inverse operation: a stated procedure that takes "
     "a claim already in the literature and returns a categorical assessment "
     "of whether it persists after adjustment.",
     "We found no published procedure that takes a claim already in the "
     "literature and returns a categorical assessment of whether it persists "
     "after adjustment."),
    ("Its output is a classification rather than a p value, since the quantity "
     "at issue is categorical:",
     "Its output is a classification, since the question is categorical:"),
    ("Writing R2(.) for", "Writing R\u00b2(.) for"),
    ("D = R2(L, x) - R2(L)", "D = R\u00b2(L, x) \u2212 R\u00b2(L)"),
    ("The quantity estimated is the marker's incremental out-of-fold "
     "predictive value over this encoding. The procedure supports no causal or "
     "clinical interpretation of that quantity.",
     "D is therefore the marker's incremental out-of-fold predictive value "
     "over this encoding, and it supports no causal or clinical "
     "interpretation."),
    ("reports the increment in out-of-fold R-squared, with",
     "reports the increment D, with"),
    ("Step 5 reads off the classification.",
     "Step 5 assigns one of the classifications defined in Section 2.3."),
    ("the condition that defines each and the reading it carries",
     "the condition that defines each and its interpretation"),
    ("can both meet the masked condition and carry a lower bound above 0.01",
     "can both meet the masked condition and have a lower bound above 0.01"),
    ("Lineage conceals an association that holds inside lineages",
     "Lineage conceals an association present within lineages"),
    ("in the claimed direction, increment positive, within-lineage",
     "in the claimed direction, lower bound of the increment above zero, "
     "within-lineage"),
    ("The data cannot separate a real increment from none",
     "The data do not resolve whether an increment is present"),
    ("These are reanalyses used to test the adjustment, not new dependency "
     "claims.",
     "These reanalyses evaluate the adjustment and propose no new dependency "
     "claims."),
    ("so a hit can be lost because", "so an association can lose significance because"),
    ("Alongside this we built a null in which",
     "We also constructed a null in which"),
    ("attrition above that level is confounding",
     "attrition above that level is attributed to confounding"),
    ("Fold assignment moves the estimate, and the magnitude of that movement "
     "is quantified here.",
     "The estimate varies with the fold assignment, and this variation was "
     "quantified."),
    ("and every design change entered as a dated amendment entered before any "
     "result was computed",
     "and every design change recorded as a dated amendment before any result "
     "was computed"),
    ("Four further analyses test the procedure itself, not its application, "
     "and all are exploratory.",
     "Four further analyses evaluate the procedure, and all are exploratory."),
    ("which release 8.5 does not carry", "which release 8.5 does not include"),
    ("as annotated in Model.csv, which is receptor status and not a PAM50 call",
     "as annotated in Model.csv, without PAM50 subtyping"),
    # 3.1
    ("also clears a Benjamini-Hochberg", "also meets a Benjamini-Hochberg"),
    ("; the 60 inconclusive claims are unresolved rather than refuted.",
     "; the 60 inconclusive claims are unresolved at these margins."),
    ("are classified as surviving in all, the three outside the 157 having no "
     "marginal support in the claimed direction.",
     "are classified as surviving; the three outside the 157 have no marginal "
     "support in the claimed direction."),
    ("BAY AKT1 against AKT3, runs opposite to the claim and is reported with "
     "the reversed pairs there.",
     "BAY AKT1 against AKT3, is associated in the direction opposite to the "
     "claim and is reported with the reversed pairs in the same section."),
    ("The largest increments belong to",
     "The largest increments among the surviving claims are those of"),
    ("with sapitinib and AZD8931 against ERBB2 and cetuximab against EGFR "
     "between them. The four PARP1 claims and cetuximab do not hold under the "
     "finer encoding of Section 3.3.",
     "with intermediate values for sapitinib and AZD8931 against ERBB2 and "
     "cetuximab against EGFR (0.065 to 0.077). The four PARP1 claims and "
     "cetuximab do not meet the survival condition under the finer encoding of "
     "Section 3.3."),
    ("One claim falls outside the scan, since SLFN11 is not the target of a "
     "topoisomerase I inhibitor, although its expression sensitizes",
     "One further claim was tested outside the scan. SLFN11 is not the target "
     "of a topoisomerase I inhibitor, but its expression sensitizes"),
    ("Tested separately, SLFN11 expression", "SLFN11 expression"),
    ("once lineage is present.", "once lineage is in the model."),
    # 3.2
    ("3.2 The attrition follows the effect estimate and not the standard error",
     "3.2 Attrition in two dependency screens follows the effect estimate"),
    ("The decomposition shows that the loss is in the effect and not in the "
     "standard error (Figure 1B). The median drop in log absolute t is -0.331 "
     "in the paralog screen, of which effect shrinkage contributes -0.361 and "
     "the standard-error term +0.028, and -0.465 in the genotype screen with "
     "the same pattern. In both the standard-error term is inconsistent with a "
     "power explanation: adjusted standard errors are about 3 percent smaller, "
     "because lineage absorbs residual variance.",
     "Effect shrinkage accounts for this loss (Figure 1B). The median change "
     "in log absolute t is -0.331 in the paralog screen, with a median effect "
     "term of -0.361 and a median standard-error term of +0.028, and -0.465 in "
     "the genotype screen, with terms of -0.480 and +0.022. Adjusted standard "
     "errors are 2 to 3 percent smaller at the median, the direction opposite "
     "to that expected from loss of power."),
    ("The permutation calibration gives the same reading, with the two power "
     "curves within 0.04 of each other across the planted effects (Figure 1C). "
     "At a planted effect that is unconfounded by construction, the unadjusted "
     "and adjusted tests have almost identical power at the smallest effect "
     "tested, 0.609 against 0.574 averaged over the six indicators, and the "
     "two agree from a planted effect of 0.10 upward.",
     "In the permutation calibration, the power of the unadjusted and adjusted "
     "tests, averaged over the six indicators, differs by less than 0.04 at "
     "every planted effect (Figure 1C). Power is 0.609 against 0.574 at the "
     "smallest effect tested and differs by less than 0.01 from a planted "
     "effect of 0.10 upward."),
    ("The mean conceals a spread: at the smallest effect the loss runs from "
     "none for the NFE2L2 hotspot indicator to 17.7 percent for the KRAS "
     "hotspot indicator, so a power explanation is excluded on average and not "
     "for every indicator separately.",
     "At the smallest effect the loss ranges from none for the NFE2L2 hotspot "
     "indicator to 17.7 percent for the KRAS hotspot indicator."),
    ("In a minority of the associations eliminated, the estimate was retained "
     "while significance was lost: 329 in the paralog screen and 840 in the "
     "genotype screen retained at least 80 percent of their effect size.",
     "Of the associations that lost significance, 329 of 1,681 in the paralog "
     "screen and 840 of 4,347 in the genotype screen retained at least 80 "
     "percent of their effect size."),
    # 3.3
    ("3.3 Lineage can conceal an association as well as create one",
     "3.3 Associations concealed by lineage"),
    ("Retesting under 60 fold assignments separates them (Table 2). "
     "Dacomitinib carries the release name PF-00299804 in the source tables.",
     "Across 60 fold assignments, the share with a lower bound above zero "
     "ranges from 1.00 for afatinib to 0.15 for AZD3759 (Table 2). Dacomitinib "
     "is listed as PF-00299804 in the source tables."),
    ("A share at or above 0.80 is treated as holding. Two of these pairs also "
     "clear the survival margin",
     "A share at or above 0.80 is treated as stable. Two of these pairs also "
     "exceed the survival margin"),
    ("Three hold at a share of 0.80 or above:",
     "Three pairs reach a share of 0.80 or above:"),
    ("The latter two also carry a lower bound above the survival margin, so "
     "Table 1 classifies them as surviving, but the substance of both is a "
     "masked claim, since neither has marginal support in the claimed "
     "direction and both run in that direction within lineages.",
     "The latter two also have a lower bound above the survival margin and are "
     "classified as surviving under Table 1, although neither has marginal "
     "support in the claimed direction and both are associated in that "
     "direction within lineages."),
    ("reaches 0.72, below the 0.80 threshold; ponatinib against PDGFRA and "
     "AZD3759 against EGFR do not hold.",
     "reaches 0.72, ponatinib against PDGFRA 0.65 and AZD3759 against EGFR "
     "0.15, all below the threshold."),
    ("Crizotinib against ALK is the largest of these estimates. Its marginal "
     "correlation across the panel is absent and the association appears only "
     "once lineage is in the model.",
     "Crizotinib against ALK has the largest of these increments, +0.135. Its "
     "marginal correlation is +0.122, opposite to the claimed direction, and "
     "its within-lineage estimate is -0.160."),
    ("Adding growth rate leaves the increments unchanged, and adding",
     "Adding growth rate changes each increment by 0.0012 or less, and adding"),
    ("the within-lineage correlation runs in the claimed direction in 12 of 16 "
     "for afatinib and in 10 of 17 for CP724714. Breast carries the largest "
     "estimate for both, and liver for CP724714. The lineages running the "
     "other way are small or weak; the largest is kidney, at 0.30 on 20 "
     "models, for CP724714 (Figure 2A, 2B).",
     "the within-lineage correlation is in the claimed direction in 12 of 16 "
     "for afatinib (Figure 2A) and in 10 of 17 for CP724714 (Figure 2B). The "
     "strongest correlation is in breast for afatinib and in liver for "
     "CP724714, with breast second. The largest correlation in the opposite "
     "direction is 0.30, in 20 kidney models, for CP724714."),
    ("those running in the claimed direction are colored",
     "those in the claimed direction are colored"),
    ("within each lineage carrying at least 15 models",
     "within each lineage with at least 15 models"),
    ("Among lineages carrying at least 15 models",
     "Among lineages with at least 15 models"),
    ("carried none of the three checks in the frozen analysis, so we ran them "
     "afterwards; they were added during revision and change none of its "
     "counts; Supplementary Note 1 reports them in full, with the two pairs in "
     "Supplementary Table S1 and the leave-one-lineage-out detail in "
     "Supplementary Table S2. Under both permutation nulls the increment for "
     "crizotinib against ALK exceeded every draw of the stricter null, an "
     "empirical p of 0.0025, and dacomitinib against ERBB2 gave an empirical p "
     "of 0.0025. The jackknife is weaker for crizotinib: only 5 lineages carry "
     "the 15 models it requires, the increment stays positive in all of them "
     "but its lower bound clears zero in 3, and dropping lymphoid lines alone "
     "takes it to 0.0117. Dacomitinib holds across 17 lineages, weakest when "
     "breast lines are dropped (Figure S1).",
     "were outside the frozen covariate, permutation and jackknife checks, "
     "which were run for them during revision without changing the frozen "
     "counts (Supplementary Note 1). For both pairs the increment exceeded all "
     "400 draws of the stricter null, an empirical p of 0.0025 (Supplementary "
     "Table S1). For crizotinib, 5 lineages have the 15 models that the "
     "jackknife requires; the increment is positive in all 5 exclusions, its "
     "lower bound is above zero in 3, and excluding lymphoid lines reduces the "
     "increment to 0.0117. For dacomitinib the increment is positive in all 17 "
     "exclusions and lowest, at 0.0250, without breast lines (Supplementary "
     "Table S2, Figure S1)."),
    ("Two further post hoc checks weaken the surviving set. An interval that "
     "pools 15 fold assignments with 600 bootstrap draws in each, so that it "
     "carries fold assignment as well as resampling, widens",
     "Two further post hoc checks reduce the number of surviving pairs. An "
     "interval that pools 15 fold assignments with 600 bootstrap draws in "
     "each, and so includes variation from both sources, widens"),
    ("rucaparib against PARP1 drop from surviving to inconclusive",
     "rucaparib against PARP1 change from surviving to inconclusive"),
    ("three of them AKT3 or ARAF against kinase inhibitors, where higher "
     "target expression predicts resistance inside lineages. They are a "
     "separate category, not masked claims. One, BAY AKT1 against AKT3, "
     "carries a lower bound",
     "three of them AKT3 or ARAF against kinase inhibitors, where higher "
     "target expression predicts resistance within lineages. They form a "
     "category separate from the masked claims. One, BAY AKT1 against AKT3, "
     "has a lower bound"),
    ("a within-lineage estimate that runs opposite to the claim",
     "a within-lineage estimate opposite to the claim"),
    # 3.4
    ("and they separate on biomarker behavior alone (Figure 2C). The three",
     "and their classifications differ (Figure 2C). The three"),
    ("also hold under the finer encoding. Only venetoclax is BCL2-selective, "
     "so the class the test recovers is defined by high-affinity engagement of "
     "BCL2 rather than by selectivity for it.",
     "also survive under the finer encoding."),
    ("with increments of -0.000 and -0.004", "with increments of -0.0002 and -0.004"),
    (" The test was given no compound annotation.", ""),
    # 3.5, 3.6
    ("Classifications are stable where effects are large and variable where "
     "they are marginal.",
     "Classifications varied least for the pairs with the largest increments."),
    ("Under Holm correction the three primary hypotheses came to 0.43, 0.43 "
     "and 0.36, all inside the registered equivalence margin.",
     "Their Holm-corrected p values were 0.43, 0.43 and 0.36."),
    ("is classified inconclusive and not lineage-explained.",
     "is classified inconclusive."),
    ("One registered secondary result was reported as a positive.",
     "One registered secondary result was reported as positive."),
    ("That study's own prespecified specificity test bears on it: fitted "
     "against 690 compounds of the GDSC panel, the metabolite block clears a "
     "false discovery rate",
     "In that study's prespecified specificity test, fitted against 690 "
     "compounds of the GDSC panel, the metabolite block meets a false "
     "discovery rate"),
    ("falls at the 47th percentile", "ranks at the 47th percentile"),
    ("The specificity test and the positive come from",
     "The specificity test and the positive result come from"),
    ("so the comparison is indicative and not a direct control",
     "so the comparison is indirect"),
    # 3.7
    ("Four analyses test the procedure itself; Supplementary Note 2 reports "
     "them in full. The attrition is not peculiar to target-expression claims: "
     "on 5,000 pairs of five standard cytotoxics with the 1,000 most variable "
     "transcripts it runs at 99.6 percent, the two survivors being",
     "Four analyses evaluate the procedure (Supplementary Note 2). Attrition "
     "also occurs outside target-expression claims: of 485 marginal "
     "associations between five standard cytotoxics and the 1,000 most "
     "variable transcripts, 99.6 percent do not survive, the two survivors "
     "being"),
    ("keep 5 to 10 of the 15 survivors where lineage keeps 13, and recover "
     "only 76 to 84 percent",
     "retain 5 to 10 of the 15 surviving pairs where lineage retains 13, and "
     "recover 76 to 84 percent"),
    ("Dropping one lineage at a time leaves every masked increment positive "
     "across all 83 drops of the five candidates tested (Figure S4), and "
     "splitting breast by receptor status places the ERBB2 correlation in the "
     "HER2-positive group without removing it, though at roughly 45 labelled "
     "models the intervals include zero (Figure S5).",
     "Excluding one lineage at a time leaves the increment positive in all 83 "
     "exclusions across the five candidates tested (Figure S4). Within breast, "
     "the ERBB2 correlation is -0.55 to -0.43 in the HER2-positive group and "
     "-0.30 to +0.05 in the triple-negative group; with roughly 45 labeled "
     "models per compound, every interval for the increment over receptor "
     "status includes zero (Figure S5)."),
    ("moves the surviving count among the 157 claims from 16 to 4",
     "changes the surviving count among the 157 claims from 16 to 4"),
    # 3.8
    ("Three findings bear on the counts above. First, the surviving count "
     "moves with the lineage encoding: 15 of 482 pairs and 12 of the 157 "
     "claims under the registered one-hot encoding, 6 and 5 under a "
     "primary-disease encoding with small groups folded back, and 8 and 6 when "
     "that encoding carries an L2 penalty whose strength is chosen inside each "
     "training fold.",
     "Three results concern the counts above. First, the surviving count "
     "varies with the lineage encoding. Under the registered one-hot encoding, "
     "15 of 482 pairs and 12 of the 157 claims survive. Under a "
     "primary-disease encoding with small groups folded back, 8 of 482 pairs "
     "meet the survival condition, 6 of them among the original 15, and 5 of "
     "the 157 claims survive. Under primary disease with no fold-back and an "
     "L2 penalty whose strength is chosen inside each training fold, 8 of 482 "
     "pairs meet it, 7 of them among the original 15, and 6 of the 157 claims "
     "survive; the additional claim is navitoclax against BCL2."),
    ("so the design did not collapse toward the coarse encoding; the median "
     "interval half width nevertheless rose to 0.0125 against 0.0093 as "
     "registered and 0.0078 unpenalized, so the attrition under a finer "
     "encoding is not a degrees-of-freedom cost.",
     "so the penalized design did not reduce to the coarse encoding. The "
     "median interval half width is 0.0093 as registered, 0.0078 under primary "
     "disease without a penalty and 0.0125 with it, so the lower count under "
     "the unpenalized finer encoding is not accompanied by wider intervals."),
    ("the count meeting the survival condition runs 12, 9, 11, 11, 7 and 7",
     "the number of pairs meeting the survival condition is 12, 9, 11, 11, 7 "
     "and 7"),
    ("Differences of one or two levels therefore sit inside the variation "
     "between fold draws.",
     "Differences of up to three pairs between levels are therefore within the "
     "variation between fold draws."),
    ("while six carry no matched compound", "while six have no matched compound"),
    ("corroborates 8 of the 14 testable surviving pairs while leaving all four "
     "PARP1 claims flat.",
     "corroborates 8 of the 14 testable surviving pairs and none of the four "
     "PARP1 claims."),
    ("(A) Number of pairs classified as surviving at each encoding level, for "
     "all 482 pairs and for the 157-claim family,",
     "(A) Number of pairs meeting the survival condition at each encoding "
     "level, for all 482 pairs and for the 157 claims with marginal support,"),
    ("(B) The pairs that survive the registered scan, shown as surviving "
     "(filled) or not at each level. Levels run from the registered one-hot "
     "lineage encoding to Oncotree primary disease with no fold-back.",
     "(B) The 15 pairs that survive the registered scan and, marked by an "
     "asterisk, two pairs that meet the condition at one or more levels but "
     "are classified as masked in the registered scan; purple cells meet the "
     "condition and gray cells do not. Levels range from the registered "
     "one-hot lineage encoding to Oncotree primary disease; the number after "
     "\"fold\" is the group size below which a disease is folded back into its "
     "lineage."),
    ("which returns 12 surviving pairs at the registered encoding",
     "in which 12 pairs meet the condition at the registered encoding"),
    ("That draw returns 12 surviving pairs at the registered encoding",
     "That draw gives 12 pairs at the registered encoding"),
    ("Five surviving pairs clear the encoding, interval and dependency checks "
     "together:",
     "Five surviving pairs meet the encoding, interval and dependency criteria "
     "together:"),
    ("holds at four of the six encoding levels",
     "meets the survival condition at four of the six encoding levels"),
    ("Four of the five fail no check at all, over three distinct compounds and "
     "three targets.",
     "Four of the five fail none of the checks, over three distinct compounds "
     "and three targets."),
    ("The drop in the test statistic factorizes exactly",
     "The decrease in the test statistic factorizes exactly"),
    ("the masked condition but clear the survival margin",
     "the masked condition but exceed the survival margin"),
    ("repeated dropping one lineage at a time",
     "repeated excluding one lineage at a time"),
    ("Decomposition of the median drop in log absolute t after adjustment, "
     "into effect shrinkage and the change in standard error,",
     "Median change in log absolute t after adjustment, separated into effect "
     "shrinkage and the change in standard error,"),
    ("and moves 5 of them, leaving 10",
     "and changes the classification of 5 of them, leaving 10"),
    ("are classified as surviving in Table 1.",
     "are classified as surviving under Table 1."),
    ("so they are counted here but are not among the 15 surviving pairs of "
     "Table 1.",
     "so they are counted here but are not among the 15 surviving pairs of the "
     "registered scan."),
    ("where the frozen scan of Table 1 gives 15",
     "where the frozen scan gives 15"),
    ("so in that panel lineage accounts for no measurable share",
     "so in PRISM lineage accounts for no measurable share"),
    ("tested in that panel: two replicate", "tested in PRISM: two replicate"),
    ("Section 3.8 reports both of these beside a third encoding and a nested "
     "interval.",
     "Section 3.8 compares this encoding with a third one, and Supplementary "
     "Note 3 reports a nested interval."),
    ("Section 3.8 reports copy number and mutation for the same targets and "
     "Supplementary Note 2",
     "Section 3.8 reports copy number and Supplementary Note 3 mutation for "
     "the same targets, and Supplementary Note 2"),
    ("indicates that the attrition is a property of marker-response claims in "
     "this panel and not of expression markers alone, and the three",
     "indicates that attrition in this panel extends beyond expression "
     "markers, and the three"),
    ("The two margins are conventions, not derived quantities;",
     "The two margins are conventions;"),
    ("The survey of prior work rests on a structured but not systematic search",
     "The survey of prior work used a structured, non-systematic search"),
    # Discussion
    ("should not be extrapolated to other biomarker classes. Two analyses "
     "argue against the alternative explanation, that adjustment reduces "
     "power: standard errors contract under adjustment rather than inflate, "
     "and in a null built to contain no confounding the adjusted test has the "
     "same power as the unadjusted one on average across six indicators, with "
     "a loss of up to 17.7 percent on one of them at the smallest effect.",
     "should not be extrapolated to other biomarker classes. Among the "
     "compounds annotated against BCL2, the surviving claims are those of the "
     "three that bind it with high affinity; only venetoclax is selective for "
     "BCL2, so survival reflects engagement of the target and does not "
     "indicate selectivity. In the two dependency screens, loss of power does "
     "not account for the attrition: standard errors decreased under "
     "adjustment, and in a null without confounding the adjusted test had "
     "nearly the same power as the unadjusted one on average across six "
     "indicators. At the smallest effect the loss reached 17.7 percent for one "
     "indicator, so a contribution from reduced power cannot be excluded for "
     "individual associations with small effects."),
    ("whereas one that also returns associations the marginal analysis rejects "
     "changes the set in both directions",
     "whereas one that also identifies associations absent from the marginal "
     "analysis changes the set in both directions"),
    ("The same mechanism accounts for each inverted pair, meaning a pair whose "
     "within-lineage association runs in the claimed direction while the "
     "panel-wide association does not: the marker is informative inside the "
     "tissue in which the drug's target is operative and uninformative outside "
     "it.",
     "This pattern is expected where a marker is informative in the tissues in "
     "which the drug's target is active and uninformative elsewhere."),
    ("ALK adds a second mechanism, since crizotinib",
     "For ALK, a second mechanism may contribute: crizotinib"),
    ("so expression predicts response only once the variant is held fixed",
     "so the relation between expression and response may depend on the variant"),
    ("A reported marginal correlation should carry the increment over lineage",
     "A reported marginal correlation should be accompanied by the increment "
     "over lineage"),
    ("There the metabolite block that predicted response to a glutaminase "
     "inhibitor cleared the same threshold for 69 of 690 compounds",
     "The metabolite block that predicted response to a glutaminase inhibitor "
     "met the same threshold for 69 of 690 compounds"),
    ("Two cases require the post hoc results that bear on them. Crizotinib "
     "against ALK carries the largest increment in the scan at 0.138 and takes "
     "a different class under each of three encodings:",
     "Two cases should be interpreted together with the post hoc results. "
     "Crizotinib against ALK has the third largest increment in the scan, "
     "0.138, and a different classification under each of three encodings:"),
    ("not retained under the finer encoding, and lineage masked under the "
     "regularized one, where the increment stays at 0.114 but the lower bound "
     "decreases to 0.004.",
     "no association under the finer encoding, and lineage masked under the "
     "regularized one, where the increment is 0.114 with a lower bound of "
     "0.004."),
    ("none is corroborated by the dependency readout and all fall under the "
     "finer encoding. In the second panel they divide, with niraparib and "
     "talazoparib replicating, rucaparib failing and olaparib inconclusive, "
     "and they are the only surviving pairs that replicate there at all.",
     "none is corroborated by the dependency readout and none survives under "
     "the finer encoding. In the second panel, niraparib and talazoparib "
     "replicate, and no other surviving pair does; rucaparib fails and "
     "olaparib is inconclusive."),
    ("These results support the hypothesis, which they do not establish, that "
     "sensitivity to PARP inhibition reflects repair capacity rather than "
     "PARP1 abundance, so that PARP1 expression is a correlate of that "
     "capacity and not the determinant of response.",
     "These results are consistent with, but do not establish, the hypothesis "
     "that sensitivity to PARP inhibition reflects DNA repair capacity, with "
     "PARP1 expression a correlate of that capacity."),
    # Limitations
    ("Section 3.8 reports an interval carrying both.",
     "Supplementary Note 3 reports an interval that includes both."),
    ("The comparison with a second panel cannot adjudicate these claims",
     "The comparison with a second panel can neither confirm nor refute these "
     "claims"),
    ("since it spends degrees of freedom on small groups, and all three are "
     "reported without a choice between them; penalizing the finer encoding "
     "returns none of the claims it removes and leaves intervals wider, so the "
     "attrition under it is not a degrees-of-freedom artifact.",
     "since it uses degrees of freedom on small groups, and all three are "
     "reported without a choice between them; penalizing the finer encoding "
     "restores one of the seven claims that it removes, navitoclax against "
     "BCL2."),
    ("Each marker type carries structure the lineage term does not reach:",
     "Each marker type has structure that the lineage term does not capture:"),
    ("mutation status carries mutational burden and repair status in the same "
     "way", "mutation status likewise reflects mutational burden and repair "
     "status"),
    ("and that is the quantity claimed here.",
     "and that is the quantity reported here."),
    ("The worked example uses DepMap Public", "The analyses use DepMap Public"),
    ("Declaration of generative AI use",
     "Declaration of generative AI and AI-assisted technologies in the "
     "manuscript preparation process"),
]

SUPP = [
    ("in 15 of 16 drops for afatinib", "in 15 of 16 exclusions for afatinib"),
    ("Splitting breast by the receptor-status annotation DepMap carries for "
     "96 models gives the same result. Across the five compounds the "
     "within-breast correlation runs from -0.55 to -0.43 in the HER2-positive "
     "group and is weaker in the triple-negative group, where it runs from "
     "+0.05 to -0.30, and ERBB2 expression still adds",
     "DepMap provides a receptor-status annotation for 96 breast models. "
     "Across the five compounds the correlation ranges from -0.55 to -0.43 in "
     "the HER2-positive group and from -0.30 to +0.05 in the triple-negative "
     "group, and ERBB2 expression adds"),
    ("although with roughly 45 labelled models per panel every one of those "
     "intervals includes zero (Figure S5). The finer split localizes the "
     "signal rather than removing it, and the limit here is the number of "
     "labelled models.",
     "although with roughly 45 labeled models per compound every one of those "
     "intervals includes zero (Figure S5). The number of labeled models limits "
     "this analysis."),
    ("The interval is weaker than the point estimate: its",
     "The interval gives less support than the point estimate: its"),
    ("is outside this set and is weaker: dropping the lymphoid lines takes its",
     "is outside this set: excluding the lymphoid lines reduces its"),
    ("No preregistration covers them, and none of them changes the frozen "
     "scan, whose counts stand as deposited.",
     "They were not preregistered, and none of them changes the counts of the "
     "frozen scan."),
    ("and returns 14 survivors against 15",
     "and gives 14 surviving pairs against 15"),
    ("are among the pairs that move, each of them close to a margin",
     "are among the pairs that change class, each of them close to a margin"),
    ("Each row drops one lineage with at least 15 models and refits. Lineages "
     "below that size are not dropped separately.",
     "Each row excludes one lineage with at least 15 models and refits the "
     "models. Lineages below that size are not excluded separately."),
    ("so its count of drops with a lower bound",
     "so its count of exclusions with a lower bound"),
    ("Lineage dropped", "Lineage excluded"),
    ("On the pairs the scan classified as surviving the increment falls by "
     "about half, median ratio 0.56, and 6 of 15 still survive.",
     "For the 15 pairs the scan classified as surviving, the increment "
     "decreases by a median factor of 0.56, and 6 of the 15 survive. Afatinib "
     "and CP724714 against ERBB2, classified as masked in the scan, also meet "
     "the survival condition under this encoding, which gives 8 of 482 pairs "
     "in all."),
    ("within each lineage carrying at least 15 models",
     "within each lineage with at least 15 models"),
    ("those running in the claimed direction are colored",
     "those in the claimed direction are colored"),
    ("the line runs to the lower bound", "the line extends to the lower bound"),
    ("The attrition is not peculiar to target-expression claims. On 5,000 "
     "pairs pairing five standard cytotoxics with the 1,000 most variable "
     "transcripts, 485 carry a marginal association",
     "Attrition also occurs outside target-expression claims. Of 5,000 pairs "
     "of five standard cytotoxics with the 1,000 most variable transcripts, "
     "485 have a marginal association"),
    ("Principal components of the expression matrix, a natural alternative to "
     "a discrete lineage indicator, absorb the signal as well as the "
     "confounding.",
     "Principal components of the expression matrix, an alternative to a "
     "discrete lineage indicator, remove signal as well as confounding."),
    ("while the leading 5, 10 and 20 components return 10, 5 and 6, and on the "
     "survivors their increment",
     "while the leading 5, 10 and 20 components retain 10, 5 and 6, and for "
     "the surviving pairs their increment"),
    ("lineage adjustment returns 13 of the 15 survivors",
     "lineage adjustment retains 13 of the 15 surviving pairs"),
    ("No masked claim of the frozen set rests on a single tissue. Dropping one "
     "lineage at a time leaves every increment positive, in all 83 drops "
     "across",
     "No masked claim of the frozen set depends on a single tissue for a "
     "positive increment. Excluding one lineage at a time leaves the increment "
     "positive in all 83 exclusions across"),
    ("and removing it takes afatinib's increment from +0.064 to +0.042",
     "and excluding it reduces afatinib's increment from +0.064 to +0.042"),
    ("the filled point marks the lineage whose removal costs the most",
     "the amber point marks the lineage whose exclusion lowers the increment "
     "most"),
    ("and varying them moves counts without reordering the claims",
     "and varying them changes the counts without reordering the claims"),
    ("the surviving count among the 157 claims moves from 16 to 4 and",
     "the surviving count among the 157 claims changes from 16 to 4 and"),
    ("the dashed line is no shrinkage",
     "the dashed line marks a ratio of 1, no shrinkage"),
    ("A finer split inside breast, using the receptor-status annotation DepMap "
     "carries in Model.csv. This is receptor status, not a PAM50 call.",
     "Breast models split by the receptor-status annotation in the DepMap "
     "Model.csv file, without PAM50 subtyping."),
    ("None changes a classification in Table 1.",
     "None changes a classification of the registered scan."),
    ("so the selectivity wording of Section 3.4 holds",
     "in agreement with its description as selective in the Discussion"),
    ("233 carry an InChI key", "233 have an InChI key"),
    ("BAY AKT1 against AKT3 carries neither and is also unmatched in the "
     "second panel, so neither check reaches it",
     "BAY AKT1 has neither and is also unmatched in the second panel, so "
     "neither check could be applied to it"),
    ("so neither is among the 15 surviving pairs of Table 1 and neither is "
     "added to that count anywhere in the paper",
     "so neither is among the 15 surviving pairs of the registered scan"),
    ("so the finer fits are not noisier",
     "so the finer encodings do not give wider intervals"),
    ("so differences of one or two levels sit inside that variation",
     "so differences of up to three pairs are within the variation between "
     "fold draws. The fold-back threshold of this curve is applied to the "
     "model counts of each pair, whereas the encoding of Supplementary Table "
     "S4 applies it once to the panel as a whole, so the same nominal "
     "threshold of 15 models gives a median of 39 groups here and 51 in "
     "Supplementary Table S4"),
    ("43 carry an increment above", "43 have an increment above"),
    ("linsitinib against IGF1R falls. That is the pair the pooled interval of "
     "Table S3 also moves, while the two methods differ on rucaparib against "
     "PARP1, so both intervals are reported",
     "linsitinib against IGF1R does not remain above it. The pooled interval "
     "of Supplementary Table S3 also reclassifies linsitinib, while the two "
     "methods differ on rucaparib against PARP1, so both intervals are "
     "reported"),
    ("matched and cleared a floor of 100 shared models",
     "matched and had at least 100 shared models"),
    ("so in that panel lineage accounts for no measurable share of the "
     "variance in response, and there is correspondingly little for the "
     "adjustment to remove for; the probable reason, that it reports each line "
     "against its own pooled control, is an inference and not a measurement "
     "here.",
     "so in PRISM lineage accounts for no measurable share of the variance in "
     "response. A probable reason is that PRISM reports each line against its "
     "own pooled control; this was not tested."),
    ("falls below the 300-model floor", "has fewer than the required 300 models"),
    ("All four PARP1 claims are flat, and PARP1",
     "None of the four PARP1 claims is corroborated, and PARP1"),
    ("leaves 8 of 482 pairs and 6 of the 157 claims surviving",
     "gives 8 of 482 pairs that meet the survival condition, 7 of them among "
     "the original 15, and 6 of the 157 claims"),
    ("so the design did not collapse toward the coarse encoding",
     "so the penalized design did not reduce to the coarse encoding"),
    ("rose to 0.0125 against 0.0093 as registered and 0.0078 for the "
     "unpenalized finer encoding, while the median increment was unchanged, so "
     "the attrition under a finer encoding is not a degrees-of-freedom cost.",
     "is 0.0125, against 0.0093 as registered and 0.0078 for the unpenalized "
     "finer encoding, so the lower count under the unpenalized finer encoding "
     "is not accompanied by wider intervals."),
    ("in its own family, which is 7.9 percent",
     "in its own claim family, which is 7.9 percent"),
    ("Copy number carries structure the lineage term does not reach",
     "Copy number has structure that the lineage term does not capture"),
    ("22 of 482 pairs clear a floor of 15 mutant and 15 wild-type models and "
     "none falls in the claim family",
     "22 of 482 pairs have at least 15 mutant and 15 wild-type models, and "
     "none is in the claim family"),
    ("so the search establishes that the framing is uncommon rather than "
     "absent",
     "so the search indicates that such reports are uncommon and does not "
     "establish that none exists"),
]

# Literature citations added 26 December 2026; applied after MAIN.
CITE = [
    # Introduction
    ("The large cancer cell line panels are the principal resource in which "
     "molecular biomarkers are evaluated.",
     "Large cancer cell line panels are a principal resource for evaluating "
     "molecular biomarkers of drug response (Garnett et al., 2012; Barretina et "
     "al., 2012; Basu et al., 2013; Seashore-Ludlow et al., 2015; Ghandi et "
     "al., 2019)."),
    ("and the pairing enters the literature as a candidate predictor of "
     "response and, by implication, as evidence that the gene's product "
     "participates in the response.",
     "and the pairing enters the literature as a candidate predictor of "
     "response and, by implication, as evidence that the gene's product "
     "participates in the response. Rees et al. (2016) correlated the "
     "sensitivity patterns of 481 compounds with about 19,000 basal "
     "transcripts across 823 lines to infer mechanisms of action, and in a "
     "large RNA interference dataset the strongest biomarkers were expression "
     "based in 82 percent of predictive dependency models (Tsherniak et al., "
     "2017)."),
    ("Tissue lineage accounts for part of the variation in drug response "
     "across the panel, as reported in a pharmacogenomic analysis of the panel "
     "(Iorio et al., 2016), and it shapes which genes a cell expresses.",
     "Cell-of-origin patterns dominate the molecular classification of human "
     "tumors (Hoadley et al., 2018), and tissue lineage mediates part of the "
     "drug response in the panel examined here (Iorio et al., 2016). In a "
     "meta-analysis of pharmacogenomic datasets, Yao et al. (2018) observed "
     "tissue specificity for 63 percent of the drugs tested."),
    ("Studies that model drug response or gene dependency routinely include "
     "lineage among their covariates, and work on",
     "Studies that model drug response or gene dependency often include "
     "lineage among their covariates, and work on"),
    # Methods
    ("come from DepMap Public 26Q3. Gene effect is the Chronos score, whose",
     "come from DepMap Public 26Q3 (Tsherniak et al., 2017; Ghandi et al., "
     "2019). Gene effect is the Chronos score (Dempster et al., 2021), whose"),
    ("from the Genomics of Drug Sensitivity in Cancer release 8.5 fitted dose "
     "response, with",
     "from the Genomics of Drug Sensitivity in Cancer (Yang et al., 2013) "
     "release 8.5 fitted dose response, with"),
    ("an upper bound below 0.02 counts as equivalence to none.",
     "an upper bound below 0.02 counts as equivalence to none, following the "
     "logic of an equivalence test against a prespecified bound (Lakens, "
     "2017)."),
    ("with Benjamini-Hochberg control at 10 percent within each screen.",
     "with Benjamini-Hochberg control (Benjamini and Hochberg, 1995) at 10 "
     "percent within each screen."),
    ("taken 5, 10 and 20 at a time, on all 482 pairs.",
     "taken 5, 10 and 20 at a time, on all 482 pairs, as a data-driven "
     "alternative in the manner of latent-factor adjustment (Leek and Storey, "
     "2007)."),
    # Results
    ("Replacing the lineage indicator with Oncotree primary disease,",
     "Replacing the lineage indicator with OncoTree primary disease (Kundra et "
     "al., 2021),"),
    ("The three BH3 mimetics that bind BCL2 with high affinity all survive: "
     "ABT-737 at 0.140, navitoclax 0.130 and venetoclax 0.103,",
     "The three BH3 mimetics that bind BCL2 with high affinity all survive: "
     "ABT-737 (Oltersdorf et al., 2005) at 0.140, navitoclax (Tse et al., "
     "2008) at 0.130 and venetoclax (Souers et al., 2013) at 0.103,"),
    ("an L2 penalty whose strength is chosen inside each training fold, 8 of "
     "482 pairs meet it,",
     "an L2 penalty whose strength is chosen inside each training fold, as "
     "unbiased error estimation requires (Varma and Simon, 2006), 8 of 482 "
     "pairs meet it,"),
    ("in the primary PRISM Repurposing screen, so",
     "in the primary PRISM Repurposing screen (Corsello et al., 2020), so"),
    # Discussion
    ("only venetoclax is selective for BCL2, so survival",
     "only venetoclax is selective for BCL2 (Souers et al., 2013), so survival"),
    ("Dacomitinib has been profiled directly, with",
     "In breast cancer lines, response to lapatinib was correlated with ERBB2 "
     "expression (Konecny et al., 2006) and CP-724,714 was selective "
     "for lines driven by ERBB2 (Jani et al., 2007). Dacomitinib has been "
     "profiled "
     "directly, with"),
    ("with PARP1 expression a correlate of that capacity.",
     "with PARP1 expression a correlate of that capacity. Evidence for a direct "
     "role of PARP1 abundance also exists: PARP inhibitors trap the enzyme on "
     "damaged DNA, with a potency that differs among compounds (Murai et al., "
     "2012), and melanoma cells with high PARP1 expression were more sensitive "
     "(Fr\u00f6hlich et al., 2024). An association within one tumor type is "
     "compatible with the absence of a stable increment across the panel."),
    ("Section 3.8 compares this encoding with a third one, and Supplementary "
     "Note 3 reports a nested interval.",
     "Section 3.8 compares this encoding with a third one and reports a nested "
     "interval."),
    ("so where a mechanism is discussed in terms of an activating variant",
     "so where a mechanism involves an activating variant"),
    ("with HER2-amplified breast lines more likely to respond",
     "with ERBB2-amplified breast lines more likely to respond"),
    ("A check against ChEMBL confirmed",
     "A check against ChEMBL (Zdrazil et al., 2024) confirmed"),
    ("reassignment of cell line annotations is itself an active problem "
     "(Mikkonen et al., 2026).",
     "reassignment of cell line annotations is itself an active problem "
     "(Salvadores et al., 2020; Mikkonen et al., 2026)."),
]

# (start of the paragraph to follow, new paragraph)
INSERT = [
    ("These associations are open to confounding by tissue lineage.",
     "Earlier studies have addressed parts of this problem. Cramer et al. "
     "(2020) used nested linear models to ask whether associations between "
     "driver mutations and drug response are modified by other mutations or by "
     "the tissue of origin, and identified tissue-specific associations. Aben "
     "et al. (2016) explained response first with mutation, copy number, "
     "methylation and cancer type and only then with gene expression, which "
     "yields one multivariable model per drug and no assessment of an "
     "individual marker. Studies of cell line identity show that the lineage "
     "label itself can be wrong. Of 614 lines examined, 35 better matched a "
     "tissue or cell type other than the one assigned, and accounting for that "
     "uncertainty can change the interpretation of drug and genetic screens "
     "(Salvadores et al., 2020). Alignment of expression profiles identified "
     "several hundred lines from diverse lineages in an undifferentiated "
     "state, with chemical and genetic dependencies of their own (Warren et "
     "al., 2021)."),
    ("Conditioning a panel on a panel-level variable has a direct precedent",
     "For several targets, expression has been examined as a predictor within "
     "single tumor types. BCL2 expression predicted sensitivity to venetoclax "
     "in chronic myeloid leukemia progenitors (Ko et al., 2014), ERBB2 (HER2) "
     "expression correlated with response to lapatinib in 31 breast cancer "
     "lines (Konecny et al., 2006), and PARP1 expression predicted sensitivity "
     "to PARP inhibitors in melanoma cells (Fr\u00f6hlich et al., 2024). For "
     "MDM2 the evidence conflicts, since MDM2 status did not predict "
     "sensitivity to nutlin-3a in sarcoma tissue (Pishas et al., 2014). These "
     "studies do not establish whether the associations persist across a panel "
     "of many lineages once lineage is accounted for."),
    ("Among drug-target expression claims with marginal statistical support",
     "These results are consistent with earlier reports of tissue specificity "
     "in drug response (Iorio et al., 2016; Yao et al., 2018) and extend them "
     "from the drug to the individual marker claim. Tissue specificity "
     "of a drug establishes that confounding is possible; the increment "
     "measures how much of a given association remains after it is removed. "
     "The concentration of lineage-explained claims among tool compounds is "
     "also compatible with evidence that some compounds act independently of "
     "their annotated targets (Lin et al., 2019). In a separate "
     "comparison of drug response with CRISPR knockout across 484 lines, "
     "sensitivity tended to correlate with loss of the nominal target "
     "(Gon\u00e7alves et al., 2020), the relation used here to corroborate 8 "
     "of the 14 testable surviving pairs."),
    ("This pattern is expected where a marker is informative",
     "The three genes that survive every encoding differ in what is known of "
     "their mechanism. For BCL2, the result agrees with the report in chronic "
     "myeloid leukemia progenitors (Ko et al., 2014), but in multiple myeloma "
     "no single gene consistently separated venetoclax-sensitive from "
     "resistant cells (Gupta et al., 2021), so an average increment over "
     "lineage does not imply that the marker is informative in every tumor "
     "type. For ERBB2, the surviving compound inhibits EGFR, ERBB2 and ERBB3 "
     "with similar potency (Hickinson et al., 2010), and afatinib, whose "
     "association is concealed, inhibits both EGFR and ERBB2 (Li et al., "
     "2008). Dependence on EGFR in lineages with low ERBB2 expression could "
     "therefore contribute to the masking. The present data do not test that "
     "explanation. For MDM2, nutlin-3a acts by releasing p53 from MDM2 (Vassilev et "
     "al., 2004). TP53 mutation predicts resistance to MDM2 inhibition "
     "(Ishizawa et al., 2018; Vuaroqueaux et al., 2021), and MDM2 is itself "
     "induced by wild-type p53 (Barak et al., 1993). MDM2 expression may "
     "therefore act partly as an indicator of intact p53, which would "
     "reconcile the present result with the absence of an association with "
     "MDM2 status in sarcoma (Pishas et al., 2014). The model does not include "
     "TP53 status, so these two explanations are not separated here."),
    ("Two cases should be interpreted together with the post hoc results.",
     "Agreement between the two drug panels was limited. Measured drug "
     "response was highly discordant between two earlier large "
     "pharmacogenomic studies, although their genomic data were well "
     "correlated (Haibe-Kains et al., 2013), so non-replication in PRISM may "
     "reflect differences between assays as well as the absence of an "
     "effect."),
]


def insert_after(doc, starts):
    import copy
    for start, text in starts:
        hit = [p for p in doc.paragraphs if p.text.startswith(start)]
        if len(hit) != 1:
            raise SystemExit(f"{len(hit)} paragraphs start: {start[:70]}")
        el = copy.deepcopy(hit[0]._p)
        hit[0]._p.addnext(el)
        from docx.text.paragraph import Paragraph
        new = Paragraph(el, hit[0]._parent)
        new.runs[0].text = text
        for r in new.runs[1:]:
            r._r.getparent().remove(r._r)
