#!/usr/bin/env python3
"""
Paper B redesign pilot, step 4: the lineage-adjustment test, applied.

Exploratory. Nothing here is preregistered.

The test asks one question of a published transcript-level biomarker claim:
once lineage is in the model, does the marker still add anything. It runs in
five steps and ends in one of four verdicts.

  Step 1  Raw association. Spearman correlation of the marker with the response,
          and the out-of-fold R-squared of a marker-only model. This is the
          quantity the original claim rests on.
  Step 2  Lineage alone. Out-of-fold R-squared of a lineage one-hot model on the
          same models and the same folds.
  Step 3  Increment. Out-of-fold R-squared of lineage plus marker, minus step 2,
          with a paired bootstrap interval over the analysis set.
  Step 4  Within-lineage estimate. Spearman of marker against response inside
          each lineage with at least MIN_STRATUM models, and the sample-size
          weighted mean of those correlations.
  Step 5  Verdict against a stated margin.

  Verdicts
    survives            the lower bound of the increment interval exceeds ZERO_MARGIN
    lineage_masked      step 1 shows no association in the claimed direction, yet
                        the increment is positive and the within-lineage estimate
                        runs in the claimed direction. The marker works inside
                        lineages and is cancelled across them, which is the
                        mirror image of a lineage-explained claim
    lineage_explained   step 1 is significant at 0.01 in the claimed direction and
                        the upper bound of the increment interval is below
                        EQUIV_MARGIN
    no_association      step 1 shows nothing in the claimed direction and the
                        increment interval does not exclude zero
    inconclusive        the interval spans the margin, so the data cannot separate
                        a real increment from none

Claims tested here. Three come from the published literature and one is this
project's own registered question, carried as the worked example.
  SLFN11 / topotecan     Zoppoli 2012 PNAS; Barretina 2012 Nature. Expected to
                         survive, and so serves as the positive control.
  ERBB2 / lapatinib      the drug's own target; expected to survive.
  MGMT / temozolomide    Hegi 2005 NEJM in patients, widely extended to lines.
  GLS:GLUL / CB-839      Park 2022 Mol Metab; Tambay 2025 IJMS, both single-line.
"""
import json
import os
import numpy as np
import pandas as pd
from scipy import stats

DATA = "/mnt/project-files/protocol_b/data_26Q3"
WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
SEED = 20261223
FOLDS = 5
BOOT = 10000
MIN_STRATUM = 15
ZERO_MARGIN = 0.01
EQUIV_MARGIN = 0.02
RIDGE = 1e-6

CLAIMS = [
    {"name": "SLFN11_topotecan", "marker": "SLFN11", "kind": "expression",
     "drug": "Topotecan", "source": "gdsc",
     "claim": "high SLFN11 expression predicts sensitivity to topoisomerase I "
              "inhibition (Zoppoli 2012 PNAS; Barretina 2012 Nature)",
     "expected_sign": -1},
    {"name": "SLFN11_SN38", "marker": "SLFN11", "kind": "expression",
     "drug": "SN-38", "source": "gdsc",
     "claim": "same claim, second topoisomerase I inhibitor, as replication",
     "expected_sign": -1},
    {"name": "ERBB2_lapatinib", "marker": "ERBB2", "kind": "expression",
     "drug": "Lapatinib", "source": "gdsc",
     "claim": "high ERBB2 expression predicts lapatinib sensitivity (the drug's "
              "own target)",
     "expected_sign": -1},
    {"name": "MGMT_temozolomide", "marker": "MGMT", "kind": "expression",
     "drug": "Temozolomide", "source": "gdsc",
     "claim": "low MGMT predicts temozolomide sensitivity (Hegi 2005 NEJM, in "
              "patients, extended to cell lines)",
     "expected_sign": +1},
    {"name": "GLSGLUL_CB839", "marker": "GLS:GLUL", "kind": "ratio",
     "drug": "CB-839", "source": "prism",
     "claim": "a high GLS to GLUL balance predicts glutaminase-inhibitor "
              "sensitivity (Park 2022 Mol Metab; Tambay 2025 IJMS)",
     "expected_sign": -1},
]


def log(m):
    print(m, flush=True)


def load(name):
    v = np.load(f"{WORK}/{name}.npy")
    with open(f"{WORK}/{name}_models.json") as fh:
        models = json.load(fh)
    with open(f"{WORK}/{name}_genes.json") as fh:
        genes = json.load(fh)
    return v, models, genes


def ofold_pred(X, y, folds):
    p = np.zeros_like(y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        b = np.linalg.solve(A, Xt.T @ y[tr])
        p[te] = X[te] @ b
    return p


def r2(y, p):
    return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


_GDSC_CACHE = {}


def gdsc_response(drug):
    """LN_IC50 per DepMap ModelID for one drug, GDSC2 first then GDSC1."""
    mod = pd.read_csv(f"{DATA}/Model.csv", low_memory=False)
    s2d = mod.dropna(subset=["SangerModelID"]).set_index("SangerModelID")["ModelID"].to_dict()
    for fname, label in [("GDSC2_fitted_dose_response_27Oct23.xlsx", "GDSC2"),
                         ("GDSC1_fitted_dose_response_27Oct23.xlsx", "GDSC1")]:
        if fname not in _GDSC_CACHE:
            log(f"  reading {label}")
            _GDSC_CACHE[fname] = pd.read_excel(f"{DATA}/{fname}", sheet_name=0)
        df = _GDSC_CACHE[fname]
        sub = df[df["DRUG_NAME"].astype(str).str.lower() == drug.lower()]
        if sub.empty:
            continue
        sub = sub.copy()
        sub["ModelID"] = sub["SANGER_MODEL_ID"].map(s2d)
        sub = sub.dropna(subset=["ModelID"])
        ser = sub.groupby("ModelID")["LN_IC50"].mean()
        if len(ser) >= 50:
            log(f"  {drug}: {len(ser)} models from {label}")
            return ser, label
    return None, None


def prism_cb839():
    """PRISM Repurposing log fold change for CB-839, per DepMap ModelID."""
    comp = pd.read_csv(f"{DATA}/Repurposing_Public_24Q2_Extended_Primary_Compound_List.csv",
                       low_memory=False)
    rows = comp[comp["Drug.Name"].astype(str).str.contains("CB-839|telaglenastat",
                                                           case=False, regex=True)]
    if rows.empty:
        return None, None
    # the matrix is indexed by the compound list's BRD id
    mat = pd.read_csv(f"{DATA}/Repurposing_Public_24Q2_Extended_Primary_Data_Matrix.csv",
                      index_col=0, low_memory=False)
    keys = [k for k in rows["IDs"].astype(str) if k in mat.index]
    if not keys:
        return None, None
    ser = mat.loc[keys].mean(axis=0).dropna()
    ser.index.name = "ModelID"
    log(f"  CB-839: {len(ser)} models from PRISM Repurposing 24Q2")
    return ser, "PRISM_24Q2"


def main():
    rng = np.random.default_rng(SEED)
    expr, expr_m, expr_g = load("expr")
    models = pd.read_parquet(f"{WORK}/models.parquet")
    eidx = {}
    for i, g in enumerate(expr_g):
        eidx.setdefault(g, i)

    expr_pos = {m: i for i, m in enumerate(expr_m)}
    out = {}

    for claim in CLAIMS:
        name = claim["name"]
        log(f"[{name}]")
        if claim["source"] == "gdsc":
            resp, platform = gdsc_response(claim["drug"])
        else:
            resp, platform = prism_cb839()
        if resp is None:
            out[name] = {"status": "response data not available", **claim}
            log("  response not available")
            continue

        if claim["kind"] == "ratio":
            a, b = claim["marker"].split(":")
            if a not in eidx or b not in eidx:
                out[name] = {"status": f"marker {claim['marker']} absent", **claim}
                continue
            mvals = {m: float(expr[expr_pos[m], eidx[a]] - expr[expr_pos[m], eidx[b]])
                     for m in expr_m}
            marker_note = ("difference of log2(TPM+1) values, which is the log of "
                           "the GLS to GLUL ratio")
        else:
            g = claim["marker"]
            if g not in eidx:
                out[name] = {"status": f"marker {g} absent", **claim}
                continue
            mvals = {m: float(expr[expr_pos[m], eidx[g]]) for m in expr_m}
            marker_note = "log2(TPM+1)"

        ids = [m for m in resp.index if m in mvals and m in models.index]
        meta = models.loc[ids]
        meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]
                    & meta["OncotreeLineage"].notna()]
        ids = meta.index.tolist()
        if len(ids) < 60:
            out[name] = {"status": f"only {len(ids)} models", **claim}
            log(f"  only {len(ids)} models")
            continue

        y = np.array([float(resp[m]) for m in ids])
        y = (y - y.mean()) / y.std()
        x = np.array([mvals[m] for m in ids])
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        one = np.ones((len(ids), 1))
        folds = rng.permutation(np.arange(len(ids)) % FOLDS)

        rho, prho = stats.spearmanr(x, y)
        xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
        p_m = ofold_pred(np.hstack([one, xz]), y, folds)
        p_l = ofold_pred(np.hstack([one, L]), y, folds)
        p_lm = ofold_pred(np.hstack([one, L, xz]), y, folds)
        r2_m, r2_l, r2_lm = r2(y, p_m), r2(y, p_l), r2(y, p_lm)
        inc = r2_lm - r2_l

        # paired bootstrap of the increment over the analysis set
        n = len(ids)
        boots = np.empty(BOOT)
        ss_tot_full = np.sum((y - y.mean()) ** 2)
        for b in range(BOOT):
            s = rng.integers(0, n, n)
            ys = y[s]
            mu = ys.mean()
            tot = np.sum((ys - mu) ** 2)
            if tot <= 0:
                boots[b] = np.nan
                continue
            boots[b] = ((np.sum((ys - p_l[s]) ** 2) - np.sum((ys - p_lm[s]) ** 2)) / tot)
        lo, hi = np.nanpercentile(boots, [2.5, 97.5])

        # within-lineage estimate
        strata = {}
        for lin, grp in meta.groupby("OncotreeLineage", observed=True):
            sel = np.array([ids.index(m) for m in grp.index])
            if sel.size >= MIN_STRATUM:
                r, p = stats.spearmanr(x[sel], y[sel])
                strata[str(lin)] = {"n": int(sel.size), "spearman": float(r),
                                    "p": float(p)}
        if strata:
            wsum = sum(v["n"] for v in strata.values())
            pooled = sum(v["n"] * v["spearman"] for v in strata.values()) / wsum
        else:
            pooled = float("nan")

        raw_as_claimed = (prho < 0.01) and (np.sign(rho) == claim["expected_sign"])
        within_as_claimed = (np.sign(pooled) == claim["expected_sign"]
                             if np.isfinite(pooled) else False)
        if lo > ZERO_MARGIN:
            verdict = "survives"
        elif lo > 0 and not raw_as_claimed and within_as_claimed:
            # the marker works inside lineages but is cancelled across them
            verdict = "lineage_masked"
        elif raw_as_claimed and hi < EQUIV_MARGIN:
            verdict = "lineage_explained"
        elif not raw_as_claimed and lo <= 0:
            verdict = "no_association"
        else:
            verdict = "inconclusive"

        out[name] = {
            "claim": claim["claim"], "marker": claim["marker"],
            "marker_units": marker_note, "drug": claim["drug"],
            "platform": platform, "n_models": n,
            "step1_spearman": float(rho), "step1_p": float(prho),
            "step1_r2_marker_only": float(r2_m),
            "step2_r2_lineage_only": float(r2_l),
            "step3_r2_lineage_plus_marker": float(r2_lm),
            "step3_increment": float(inc),
            "step3_increment_ci95": [float(lo), float(hi)],
            "step4_within_lineage_spearman": float(pooled),
            "step4_strata": strata,
            "step5_verdict": verdict,
            "expected_sign": claim["expected_sign"],
            "sign_as_claimed": bool(np.sign(rho) == claim["expected_sign"]),
        }
        log(f"  rho {rho:+.3f} (p {prho:.2e}); marker-only R2 {r2_m:+.3f}; "
            f"lineage {r2_l:+.3f}; +marker {r2_lm:+.3f}; "
            f"increment {inc:+.4f} [{lo:+.4f}, {hi:+.4f}] -> {verdict}")

    meta_out = {
        "procedure": "five-step lineage-adjustment test, exploratory pilot",
        "folds": FOLDS, "bootstrap_resamples": BOOT, "seed": SEED,
        "zero_margin": ZERO_MARGIN, "equivalence_margin": EQUIV_MARGIN,
        "min_stratum": MIN_STRATUM,
        "response_scaling": "LN_IC50 or PRISM log fold change, z-scored within drug",
        "note": "No preregistration covers these analyses. The GLS:GLUL result "
                "here is a pilot re-expression of the registered question and "
                "is not the registered result.",
        "claims": out}
    with open(f"{OUT}/lineage_adjustment_test.json", "w") as fh:
        json.dump(meta_out, fh, indent=2)
    log("done")


if __name__ == "__main__":
    main()
