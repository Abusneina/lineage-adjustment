#!/usr/bin/env python3
"""
Paper B method paper, step 11: how stable is a verdict across fold assignments.

The hardening run reproduced the masked verdict for two of the four cases and
left the other two with an interval that touches zero. That is not a
contradiction, it is the cross-validation fold split and the bootstrap draw
moving the estimate, and a method paper has to report how much they move it.
Each pair is retested under SEEDS independent fold assignments, and the share
of runs giving each verdict is reported.

A verdict that holds in most runs is reportable. One that does not is reported
as unstable, which is itself a finding about the method's resolution at that
effect size.
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

DATA = "/mnt/project-files/protocol_b/data_26Q3"
WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
SEEDS = 60
FOLDS = 5
BOOT = 1000
MIN_STRATUM = 15
ZERO_MARGIN = 0.01
EQUIV_MARGIN = 0.02
RIDGE = 1e-6

EXTRA = [("Nutlin-3a (-)", "MDM2"), ("Venetoclax", "BCL2"),
         ("Sabutoclax", "BCL2"), ("Sapitinib", "ERBB2"),
         ("Cetuximab", "EGFR"), ("Olaparib", "PARP1")]


def log(m):
    print(m, flush=True)


def ofold_pred(X, y, folds):
    p = np.zeros_like(y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        p[te] = X[te] @ np.linalg.solve(A, Xt.T @ y[tr])
    return p


def r2(y, p):
    return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def one_run(y, x, L, lineage, rng):
    n = len(y)
    folds = rng.permutation(np.arange(n) % FOLDS)
    one = np.ones((n, 1))
    xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
    rho, prho = stats.spearmanr(x, y)
    p_l = ofold_pred(np.hstack([one, L]), y, folds)
    p_lm = ofold_pred(np.hstack([one, L, xz]), y, folds)
    inc = r2(y, p_lm) - r2(y, p_l)
    boots = np.empty(BOOT)
    for b in range(BOOT):
        s = rng.integers(0, n, n)
        ys = y[s]
        tot = np.sum((ys - ys.mean()) ** 2)
        boots[b] = (np.nan if tot <= 0 else
                    (np.sum((ys - p_l[s]) ** 2)
                     - np.sum((ys - p_lm[s]) ** 2)) / tot)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    pooled, w = 0.0, 0
    for lin in np.unique(lineage):
        sel = np.where(lineage == lin)[0]
        if sel.size >= MIN_STRATUM and x[sel].std() > 1e-9:
            rr, _ = stats.spearmanr(x[sel], y[sel])
            pooled += sel.size * rr
            w += sel.size
    pooled = pooled / w if w else float("nan")
    raw_as_claimed = (prho < 0.01) and (rho < 0)
    if lo > ZERO_MARGIN:
        v = "survives"
    elif lo > 0 and not raw_as_claimed and pooled < 0:
        v = "lineage_masked"
    elif raw_as_claimed and hi < EQUIV_MARGIN:
        v = "lineage_explained"
    elif not raw_as_claimed and lo <= 0:
        v = "no_association"
    else:
        v = "inconclusive"
    return v, inc, lo, hi


def main():
    rng = np.random.default_rng(20261223)
    expr = np.load(f"{WORK}/expr.npy")
    with open(f"{WORK}/expr_models.json") as fh:
        expr_m = json.load(fh)
    with open(f"{WORK}/expr_genes.json") as fh:
        expr_g = json.load(fh)
    models = pd.read_parquet(f"{WORK}/models.parquet")
    eidx = {}
    for i, g in enumerate(expr_g):
        eidx.setdefault(g, i)
    expr_pos = {m: i for i, m in enumerate(expr_m)}

    scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
    # substantive masking: no raw support in the claimed direction, yet the
    # increment's lower bound is above zero. This catches cases the single-run
    # verdict label files as "survives" because the margin, not the phenomenon,
    # decides the label.
    raw_as_claimed = (scan["p_raw"] < 0.01) & (scan["spearman_raw"] < 0)
    want = scan[(~raw_as_claimed) & (scan["ci_lo"] > 0)].copy()
    for d, g in EXTRA:
        want = pd.concat([want, scan[(scan["drug"] == d)
                                     & (scan["target_gene"] == g)]])
    want = want.drop_duplicates(subset=["drug", "target_gene"])
    log(f"{len(want)} pairs, {SEEDS} fold assignments each")

    mod = pd.read_csv(f"{DATA}/Model.csv", low_memory=False)
    s2d = mod.dropna(subset=["SangerModelID"]).set_index(
        "SangerModelID")["ModelID"].to_dict()
    frames = {}
    for fname, label in [("GDSC2_fitted_dose_response_27Oct23.xlsx", "GDSC2"),
                         ("GDSC1_fitted_dose_response_27Oct23.xlsx", "GDSC1")]:
        df = pd.read_excel(f"{DATA}/{fname}", sheet_name=0)
        frames[label] = df.assign(
            ModelID=df["SANGER_MODEL_ID"].map(s2d)).dropna(subset=["ModelID"])

    out = []
    for _, row in want.iterrows():
        sub = frames[row["platform"]]
        sub = sub[sub["DRUG_ID"] == int(row["drug_id"])]
        resp = sub.groupby("ModelID")["LN_IC50"].mean()
        ids = [m for m in resp.index if m in expr_pos and m in models.index]
        meta = models.loc[ids]
        meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]
                    & meta["OncotreeLineage"].notna()]
        ids = meta.index.tolist()
        y = np.array([float(resp[m]) for m in ids])
        y = (y - y.mean()) / y.std()
        x = np.array([float(expr[expr_pos[m], eidx[row["target_gene"]]])
                      for m in ids])
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        lineage = meta["OncotreeLineage"].to_numpy()
        verdicts, incs, los = [], [], []
        for _ in range(SEEDS):
            v, inc, lo, hi = one_run(y, x, L, lineage, rng)
            verdicts.append(v)
            incs.append(inc)
            los.append(lo)
        vc = pd.Series(verdicts).value_counts(normalize=True).round(3).to_dict()
        rec = {"drug": row["drug"], "target_gene": row["target_gene"],
               "platform": row["platform"], "n_models": len(ids),
               "scan_verdict": row["verdict"],
               "modal_verdict": max(vc, key=vc.get),
               "verdict_shares": vc,
               "increment_median": round(float(np.median(incs)), 4),
               "increment_iqr": [round(float(np.percentile(incs, 25)), 4),
                                 round(float(np.percentile(incs, 75)), 4)],
               "ci_lo_median": round(float(np.median(los)), 4),
               "runs_with_ci_lo_above_zero": round(
                   float(np.mean(np.array(los) > 0)), 3),
               "within_lineage_spearman": round(
                   float(row["within_lineage_spearman"]), 3),
               "raw_spearman": round(float(row["spearman_raw"]), 3),
               "raw_p": float(f"{row['p_raw']:.3g}"),
               "direction": ("as claimed" if row["within_lineage_spearman"] < 0
                             else "reversed within lineage")}
        out.append(rec)
        log(f"  {row['drug']:16s} {row['target_gene']:7s} "
            f"modal {rec['modal_verdict']:17s} {vc} "
            f"inc {rec['increment_median']:+.4f} "
            f"lo>0 in {rec['runs_with_ci_lo_above_zero']:.2f}")

    df = pd.DataFrame(out)
    df.to_parquet(f"{OUT}/verdict_seed_stability.parquet")
    with open(f"{OUT}/verdict_seed_stability.json", "w") as fh:
        json.dump({"seeds": SEEDS, "folds": FOLDS, "bootstrap": BOOT,
                   "cases": out,
                   "note": "Each pair retested under independent fold "
                           "assignments. A verdict holding in most runs is "
                           "reportable; one that does not is reported as "
                           "unstable at that effect size."}, fh, indent=2)
    log("done")


if __name__ == "__main__":
    main()
