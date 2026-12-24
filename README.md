# Lineage adjustment for transcript-level biomarker claims

A five-step test that asks whether a claim of the form "expression of gene G
predicts response to drug D" survives adjustment for tissue lineage, and
returns one of five classifications: survives, lineage-explained,
lineage-masked, no association, or inconclusive.

This repository holds the implementation, the full result tables for the 482
drug and target-gene pairs reported in the manuscript, and the scripts that
reproduce every figure.

## Requirements

Python 3.11 or later with numpy, pandas, scipy, scikit-learn, pyarrow and
matplotlib. Versions used for the published run: numpy 2.5.3, pandas 3.0.5,
scipy 1.18.1, scikit-learn 1.10.0, pyarrow 27.0.0, matplotlib 3.11.2.

    python3 -m pip install numpy pandas scipy scikit-learn pyarrow matplotlib

## Input data

All primary data are public and are not redistributed here.

| Source | Release | Files |
| --- | --- | --- |
| DepMap | Public 26Q3 | `CRISPRGeneEffect.csv`, `OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv`, `OmicsCNGeneWGS.csv`, `OmicsSomaticMutationsMatrixDamaging.csv`, `OmicsSomaticMutationsMatrixHotspot.csv`, `Model.csv`, `CRISPRInferredSequenceGrowthRate.csv`, `ScreenSequenceMap.csv` |
| Sanger Cell Model Passports | GDSC release 8.5 | `GDSC1_fitted_dose_response_27Oct23.xlsx`, `GDSC2_fitted_dose_response_27Oct23.xlsx`, `screened_compounds_rel_8.5_inchi.csv` |
| HGNC | Current | `hgnc_complete_set.txt` |

DepMap and Sanger both require the user to accept the terms of use on their
own download pages. Place the files in one directory and set `DATA_DIR` at the
top of `code/01_assemble.py`.

## Running the analysis

The scripts run in order. Each writes to `results/` and prints progress as it
goes.

| Script | What it does |
| --- | --- |
| `01_assemble.py` | Builds the aligned matrices and the model table |
| `02_variance.py` | Out-of-fold variance decomposition across 17,083 genes |
| `03_screens.py` | Paralog, collateral-deletion and genotype screens |
| `03b_collateral.py` | Collateral screen rerun with sex chromosomes excluded |
| `04_lineage_test.py` | The five-step test applied to named claims |
| `05_shortlist.py` | Full-adjustment confirmation of the shortlist |
| `08_attrition.py` | Attrition decomposition and power calibration |
| `09_biomarker_scan.py` | The 482-pair drug and target-gene scan |
| `10_masked_hardening.py` | Permutation nulls for the lineage-masked class |
| `11_seed_stability.py` | Classification stability across 60 fold assignments |
| `12_paper_figures.py` | Manuscript Figures 1 and 2 |
| `16_hardening.py` | Cytotoxic benchmark, principal-component comparison, planted-signal null, jackknife, receptor-status split |
| `17_add_vinorelbine.py` | Adds vinorelbine to the cytotoxic benchmark, since release 8.5 has no vincristine |
| `18_supp_figures.py` | Supplementary Figures S1 to S4 |
| `26_strategy.py` to `54_regularized_report.py` | The post hoc checks of Section 3.8 and Supplementary Note 3: target annotation audit, encoding curve and Figure S6, power of the inconclusive class, nested interval, PRISM replication with its controls, dependency check, convergence table, copy number and mutation claim shapes, and the regularized lineage analysis |
| `52_verify_folds.py` | Reconstructs and verifies the registered scan's frozen fold assignment |
| `20_review_audit.py` | Multiple-testing, marginal-threshold and margin sensitivity, and two-sided equivalence audit |

`20_review_audit.py` reads only the frozen result tables and refits nothing. It
reapplies the classification rule at each threshold and margin rather than
recounting labels assigned at the primary threshold.

## Post hoc analyses

The four scripts below were added during revision, after the main scan was
frozen and before submission. They are post hoc: no preregistration covers
them, and none of them changes the frozen scan, whose counts stand as
deposited. They use the
same folds, ridge term, margins and bootstrap as the primary analysis, under
seed 20261224, and they read the release files rather than the frozen tables.
Supplementary Note 2 of the paper reports them.

| Script | What it does |
| --- | --- |
| `21_posthoc.py` | Reproduction check across all 482 pairs; both permutation nulls, covariate checks, leave-one-lineage-out jackknife and a combined fold and sampling interval for crizotinib against ALK and dacomitinib against ERBB2; a finer lineage encoding applied to every pair |
| `22_family_interval.py` | An interval pooling 15 fold assignments with 600 bootstrap draws in each, across the 157 claims with marginal support |
| `23_review_record.py` | Builds the point-by-point record of the review |
| `24_posthoc_figure.py` | Supplementary Figure S5 |

`21_posthoc.py` and `24_posthoc_figure.py` read a cut of the expression matrix
holding the target genes only, built from
`OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv`.

## Results

`results/` holds the tables behind every number in the manuscript.

| File | Contents |
| --- | --- |
| `biomarker_scan_drug_target.parquet` | One row per drug and target-gene pair, with the raw and adjusted estimates, the bootstrap interval and the classification |
| `biomarker_scan_summary.json` | Classification counts and the parameters of the scan |
| `attrition_decomposition.json` | The split of the change in the test statistic into effect shrinkage and standard-error terms |
| `attrition_power_calibration.parquet` | Power of the raw and adjusted tests under a within-lineage permutation null |
| `masked_class_hardening.json` | Permutation nulls and robustness checks for the lineage-masked cases |
| `verdict_seed_stability.parquet` | Classification share across 60 fold assignments |
| `variance_decomposition_per_gene.parquet` | Out-of-fold R squared per gene for each predictor block |
| `screen_A_paralog.parquet`, `screen_B2_collateral_autosomal.parquet`, `screen_C_genotype.parquet` | The three screens, raw and lineage-adjusted |
| `shortlist_confirmation.json` | Full-adjustment confirmation of the 60 candidates |
| `hardening_results.json` | All four robustness analyses in one file |
| `hardening_A_cytotoxic_benchmark.parquet` | 5,000 transcript and cytotoxic pairs with their classifications |
| `hardening_B_pc_comparison.parquet` | The 482 pairs under lineage and under 5, 10 and 20 principal components |
| `hardening_B2_planted_signal.parquet` | Increment recovered from a signal planted orthogonal to lineage |
| `review_audit.json` | Survivor accounting, Benjamini-Hochberg q values, marginal-threshold and margin sensitivity, two-sided equivalence |
| `review_audit_scan_with_q.parquet` | The 482 pairs with their q values and claim-family flag |
| `posthoc_results.json` | Reproduction check, both nulls, covariate checks, jackknife, combined interval and the finer-encoding summary |
| `posthoc_reproduction.parquet` | Deposited against rebuilt estimates for all 482 pairs |
| `posthoc_finer_encoding.parquet` | Every pair under the lineage encoding and under Oncotree primary disease |
| `posthoc_per_lineage.parquet` | Within-lineage correlations for the two pairs reported as masked in substance |
| `family_interval.json`, `family_interval.parquet` | The pooled fold and sampling interval across the claim family |

## Preregistration

The worked example is preregistered at <https://osf.io/yqv85>
(DOI 10.17605/OSF.IO/YQV85), with its dated amendment record and its
declaration of prior exposure.

## License

MIT. See `LICENSE`.
