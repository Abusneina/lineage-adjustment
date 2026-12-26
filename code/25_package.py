#!/usr/bin/env python3
"""Step 25: assemble the submission package.

Copies the built documents, the figures and the code and result release into
/mnt/project-files/paperb/out/pkg, rewrites the release README, and zips the
whole thing under a Tripoli date-time stamp.
"""
import os
import re
import shutil
import subprocess

ROOT = "/mnt/project-files/paperb/build"
OUT = f"{ROOT}/out"
DEST = "/mnt/project-files/paperb/out"
PKG = f"{DEST}/pkg"
STAMP = os.environ["STAMP"]
SUPP = os.environ.get("FIGSTAMP", STAMP)
FIG = os.environ.get("FIGSTAMP", STAMP)

# The record of review points is internal and is delivered outside the zip.
DOCS = ["Lineage_adjustment_manuscript", "Supplementary_data",
        "Gene_Reports_highlights",
        "Cover_letter_Gene_Reports", "Submission_checklist"]

# 14_cover_letter.py is never packaged: it carries the author's telephone
# number and reads the signature image, and it is excluded from the public
# deposit for the same reason. Do not remove this exclusion.
EXCLUDE_FROM_RELEASE = {"14_cover_letter.py"}

CODE = sorted(f for f in os.listdir(f"{ROOT}/code")
              if re.match(r"^\d\d[a-z]?_.*\.py$", f)
              and f not in EXCLUDE_FROM_RELEASE)

README = """# Lineage adjustment for transcript-level biomarker claims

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
| `18_supp_figures.py` | Supplementary Figures S2 to S5 |
| `26_strategy.py` to `56_figure3.py` | The post hoc checks of Section 3.8 and Supplementary Note 3: target annotation audit, encoding curve and Figure 3, power of the inconclusive class, nested interval, PRISM replication with its controls, dependency check, convergence table, copy number and mutation claim shapes, and the regularized lineage analysis |
| `59_final_text.py` | Final wording of the manuscript and supplement, read by `13_manuscript.py` and `19_supplementary.py` |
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
Supplementary Note 1 of the paper reports them.

| Script | What it does |
| --- | --- |
| `21_posthoc.py` | Reproduction check across all 482 pairs; both permutation nulls, covariate checks, leave-one-lineage-out jackknife and a combined fold and sampling interval for crizotinib against ALK and dacomitinib against ERBB2; a finer lineage encoding applied to every pair |
| `22_family_interval.py` | An interval pooling 15 fold assignments with 600 bootstrap draws in each, across the 157 claims with marginal support |
| `23_review_record.py` | Builds the point-by-point record of the review |
| `24_posthoc_figure.py` | Supplementary Figure S1 |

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
| `posthoc_per_lineage.parquet` | Within-lineage correlations for the two pairs meeting both the surviving and the masked condition |
| `family_interval.json`, `family_interval.parquet` | The pooled fold and sampling interval across the claim family |

## Preregistration

The glutaminase study is preregistered at <https://osf.io/yqv85>
(DOI 10.17605/OSF.IO/YQV85), with its dated amendment record and its
declaration of prior exposure.

## License

MIT. See `LICENSE`.
"""


def main():
    license_text = LICENSE_TEXT
    old_license = f"{PKG}/release/LICENSE"
    if os.path.exists(old_license):
        license_text = open(old_license).read()
    if os.path.exists(PKG):
        shutil.rmtree(PKG)
    os.makedirs(f"{PKG}/figures")
    os.makedirs(f"{PKG}/release/code")
    os.makedirs(f"{PKG}/release/results")
    os.makedirs(f"{PKG}/release/figures")

    for d in DOCS:
        src = f"{ROOT}/{STAMP}_{d}.docx"
        if not os.path.exists(src):
            raise SystemExit("missing document: " + src)
        shutil.copy2(src, f"{PKG}/{STAMP}_{d}.docx")
        print("doc  ", d)

    figs = [(f"{OUT}/{FIG}_figure1.png", "figure1.png"),
            (f"{OUT}/{FIG}_figure2.png", "figure2.png"),
            (f"{OUT}/{SUPP}_figureS1.png", "figureS1.png"),
            (f"{OUT}/{SUPP}_figureS2.png", "figureS2.png"),
            (f"{OUT}/{SUPP}_figureS3.png", "figureS3.png"),
            (f"{OUT}/{SUPP}_figureS4.png", "figureS4.png"),
            (f"{OUT}/{SUPP}_figureS5.png", "figureS5.png"),
            (f"{OUT}/{STAMP}_figure3.png", "figure3.png")]
    for src, name in figs:
        shutil.copy2(src, f"{PKG}/figures/{name}")
        shutil.copy2(src, f"{PKG}/release/figures/{os.path.basename(src)}")
    print("figures", len(figs))

    for f in CODE:
        shutil.copy2(f"{ROOT}/code/{f}", f"{PKG}/release/code/{f}")
    print("code  ", len(CODE))

    n = 0
    for f in sorted(os.listdir(OUT)):
        if f.endswith((".parquet", ".json")):
            shutil.copy2(f"{OUT}/{f}", f"{PKG}/release/results/{f}")
            n += 1
    print("results", n)

    open(f"{PKG}/release/README.md", "w").write(README)
    open(f"{PKG}/release/LICENSE", "w").write(license_text)

    zip_path = f"{DEST}/{STAMP}_Gene_Reports_submission_package.zip"
    if os.path.exists(zip_path):
        os.remove(zip_path)
    subprocess.run(["zip", "-q", "-r", zip_path, "pkg"], cwd=DEST, check=True)
    size = os.path.getsize(zip_path)
    files = sum(len(fs) for _, _, fs in os.walk(PKG))
    print(f"wrote {zip_path} ({files} files, {size/1e6:.1f} MB)")


LICENSE_TEXT = """MIT License

Copyright (c) 2026 Abdelmuhsen M. Abusneina

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


if __name__ == "__main__":
    main()
