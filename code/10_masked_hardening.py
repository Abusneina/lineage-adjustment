#!/usr/bin/env python3
"""
Paper B method paper, step 10: hardening the masked class.

The masked verdict is the paper's novel claim, so it carries the heaviest
burden of proof. Four checks.

  1. FALSE-POSITIVE RATE OF THE VERDICT, under two nulls built on the real
     marker and response vectors.
       null A, marker permuted freely: the marker has no association with
         response at all. A masked verdict here is a pure false positive.
       null B, marker permuted within lineage: the marker keeps its
         between-lineage structure exactly and loses any within-lineage
         association. This is the stricter null, because it asks whether
         lineage structure alone can fake a masked verdict.
  2. COVARIATE ROBUSTNESS. Does the increment survive adding growth rate and
     the expression of the drug's other named targets?
  3. INTERNAL REPLICATION. Do other compounds against the same target behave
     the same way?
  4. PER-LINEAGE DETAIL for each masked case, so a reader can see which
     lineages carry the association.

Also tabulates the BCL2 family split that the scan turned up, because it is the
clearest internal control in the data: the selective BH3 mimetics survive and
the promiscuous ones do not.
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

DATA = "/mnt/project-files/protocol_b/data_26Q3"
WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
SEED = 20261223
FOLDS = 5
BOOT = 2000
N_NULL = 400
MIN_STRATUM = 15
ZERO_MARGIN = 0.01
EQUIV_MARGIN = 0.02
RIDGE = 1e-6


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


def run_test(y, x, L, lineage, folds, rng, boot=BOOT):
    """The five-step test. Returns the verdict and its parts."""
    one = np.ones((len(y), 1))
    xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
    rho, prho = stats.spearmanr(x, y)
    p_l = ofold_pred(np.hstack([one, L]), y, folds)
    p_lm = ofold_pred(np.hstack([one, L, xz]), y, folds)
    inc = r2(y, p_lm) - r2(y, p_l)
    n = len(y)
    boots = np.empty(boot)
    for b in range(boot):
        s = rng.integers(0, n, n)
        ys = y[s]
        tot = np.sum((ys - ys.mean()) ** 2)
        boots[b] = (np.nan if tot <= 0 else
                    (np.sum((ys - p_l[s]) ** 2)
                     - np.sum((ys - p_lm[s]) ** 2)) / tot)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    strata = {}
    for lin in np.unique(lineage):
        sel = np.where(lineage == lin)[0]
        if sel.size >= MIN_STRATUM and x[sel].std() > 1e-9:
            rr, pp = stats.spearmanr(x[sel], y[sel])
            strata[str(lin)] = (int(sel.size), float(rr), float(pp))
    if strata:
        w = sum(v[0] for v in strata.values())
        pooled = sum(v[0] * v[1] for v in strata.values()) / w
    else:
        pooled = float("nan")
    raw_as_claimed = (prho < 0.01) and (rho < 0)
    within_as_claimed = pooled < 0 if np.isfinite(pooled) else False
    if lo > ZERO_MARGIN:
        verdict = "survives"
    elif lo > 0 and not raw_as_claimed and within_as_claimed:
        verdict = "lineage_masked"
    elif raw_as_claimed and hi < EQUIV_MARGIN:
        verdict = "lineage_explained"
    elif not raw_as_claimed and lo <= 0:
        verdict = "no_association"
    else:
        verdict = "inconclusive"
    return {"verdict": verdict, "rho": float(rho), "p_raw": float(prho),
            "increment": float(inc), "ci": [float(lo), float(hi)],
            "within_pooled": float(pooled), "strata": strata}


def main():
    rng = np.random.default_rng(SEED)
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
    masked = scan[scan["verdict"] == "lineage_masked"]
    log(f"{len(masked)} masked cases to harden")

    mod = pd.read_csv(f"{DATA}/Model.csv", low_memory=False)
    s2d = mod.dropna(subset=["SangerModelID"]).set_index(
        "SangerModelID")["ModelID"].to_dict()
    comp = pd.read_csv(f"{DATA}/screened_compounds_rel_8.5_inchi.csv")
    frames = {}
    for fname, label in [("GDSC2_fitted_dose_response_27Oct23.xlsx", "GDSC2"),
                         ("GDSC1_fitted_dose_response_27Oct23.xlsx", "GDSC1")]:
        df = pd.read_excel(f"{DATA}/{fname}", sheet_name=0)
        frames[label] = df.assign(
            ModelID=df["SANGER_MODEL_ID"].map(s2d)).dropna(subset=["ModelID"])
    log("GDSC loaded")

    def build(drug_id, platform, gene):
        sub = frames[platform]
        sub = sub[sub["DRUG_ID"] == drug_id]
        resp = sub.groupby("ModelID")["LN_IC50"].mean()
        ids = [m for m in resp.index if m in expr_pos and m in models.index]
        meta = models.loc[ids]
        meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]
                    & meta["OncotreeLineage"].notna()]
        ids = meta.index.tolist()
        y = np.array([float(resp[m]) for m in ids])
        y = (y - y.mean()) / y.std()
        x = np.array([float(expr[expr_pos[m], eidx[gene]]) for m in ids])
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        lineage = meta["OncotreeLineage"].to_numpy()
        gr = meta["growth_rate"].to_numpy(dtype=float)
        gr = np.where(np.isfinite(gr), gr, np.nanmean(gr))
        gr = (gr - gr.mean()) / (gr.std() if gr.std() > 0 else 1.0)
        return ids, meta, y, x, L, lineage, gr

    report = {"masked_cases": [], "null_calibration": {}, "bcl2_control": None}

    for _, row in masked.iterrows():
        drug, gene = row["drug"], row["target_gene"]
        log(f"[{drug} / {gene}]")
        ids, meta, y, x, L, lineage, gr = build(int(row["drug_id"]),
                                                row["platform"], gene)
        folds = rng.permutation(np.arange(len(ids)) % FOLDS)
        base = run_test(y, x, L, lineage, folds, rng)

        # covariate robustness: growth rate, then the drug's other targets
        one = np.ones((len(ids), 1))
        xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
        others = []
        tgt = comp[comp["DRUG_ID"] == int(row["drug_id"])]["TARGET"]
        if len(tgt):
            for g in str(tgt.iloc[0]).replace(";", ",").split(","):
                g = g.strip()
                if g and g != gene and g in eidx:
                    v = np.array([float(expr[expr_pos[m], eidx[g]]) for m in ids])
                    if v.std() > 1e-9:
                        others.append(((v - v.mean()) / v.std()).reshape(-1, 1))
        extras = {"plus_growth_rate": [gr.reshape(-1, 1)]}
        if others:
            extras["plus_growth_and_other_targets"] = [gr.reshape(-1, 1)] + others
        robust = {}
        for label, cols in extras.items():
            Xb = np.hstack([one, L] + cols)
            Xf = np.hstack([Xb, xz])
            inc2 = r2(y, ofold_pred(Xf, y, folds)) - r2(y, ofold_pred(Xb, y, folds))
            robust[label] = round(float(inc2), 4)

        # null calibration on this exact pair
        n_masked_A = n_masked_B = 0
        inc_null_A, inc_null_B = [], []
        strata_idx = [np.where(lineage == l)[0] for l in np.unique(lineage)]
        for j in range(N_NULL):
            xa = rng.permutation(x)
            ra = run_test(y, xa, L, lineage, folds, rng, boot=400)
            n_masked_A += int(ra["verdict"] == "lineage_masked")
            inc_null_A.append(ra["increment"])
            xb = x.copy()
            for s in strata_idx:
                xb[s] = rng.permutation(xb[s])
            rb = run_test(y, xb, L, lineage, folds, rng, boot=400)
            n_masked_B += int(rb["verdict"] == "lineage_masked")
            inc_null_B.append(rb["increment"])
            if (j + 1) % 100 == 0:
                log(f"  null {j + 1}/{N_NULL}")
        p_emp_B = (1 + sum(1 for v in inc_null_B
                           if v >= base["increment"])) / (N_NULL + 1)

        report["masked_cases"].append({
            "drug": drug, "target_gene": gene, "platform": row["platform"],
            "n_models": len(ids), **{k: base[k] for k in
                                     ("rho", "p_raw", "increment", "ci",
                                      "within_pooled")},
            "robustness": robust,
            "null_A_masked_rate": round(n_masked_A / N_NULL, 4),
            "null_B_masked_rate": round(n_masked_B / N_NULL, 4),
            "null_B_mean_increment": round(float(np.mean(inc_null_B)), 5),
            "empirical_p_vs_null_B": round(p_emp_B, 4),
            "strata": {k: {"n": v[0], "spearman": round(v[1], 3),
                           "p": float(f"{v[2]:.3g}")}
                       for k, v in sorted(base["strata"].items(),
                                          key=lambda t: t[1][1])}})
        log(f"  increment {base['increment']:+.4f} {base['ci']}, "
            f"robust {robust}, null B masked rate "
            f"{n_masked_B / N_NULL:.3f}, empirical p {p_emp_B:.4f}")

    # ---- the BCL2 internal control ----
    b = scan[scan["target_gene"] == "BCL2"][
        ["drug", "n_models", "spearman_raw", "r2_lineage", "increment",
         "ci_lo", "ci_hi", "verdict"]].sort_values("increment", ascending=False)
    report["bcl2_control"] = b.round(4).to_dict(orient="records")
    log("BCL2 control:\n" + b.round(3).to_string(index=False))

    # ---- replication across compounds on the same target ----
    rep = {}
    for g in sorted(set(masked["target_gene"])):
        sub = scan[scan["target_gene"] == g][
            ["drug", "n_models", "spearman_raw", "p_raw", "increment",
             "ci_lo", "verdict"]].sort_values("increment", ascending=False)
        rep[g] = sub.round(4).to_dict(orient="records")
    report["same_target_replication"] = rep

    with open(f"{OUT}/masked_class_hardening.json", "w") as fh:
        json.dump(report, fh, indent=2)
    log("done")


if __name__ == "__main__":
    main()
