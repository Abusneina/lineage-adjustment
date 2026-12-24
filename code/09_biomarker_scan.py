#!/usr/bin/env python3
"""
Paper B method paper, step 9: the lineage-adjustment test run across every
drug-target expression biomarker in GDSC.

The pilot found one masked case, ERBB2 and lapatinib, where lineage hides a
true association rather than manufacturing a false one. One case is an anecdote.
This runs the same five-step test over every compound in GDSC release 8.5 that
has a named protein target, taking the target gene's own expression as the
claimed biomarker, which is the commonest form a biomarker claim takes.

It gives the four verdicts a denominator, and it is the paper's main table.

The claim tested for each pair is the standard one: that higher expression of a
drug's own target predicts sensitivity to it. The observed sign is recorded
either way, so a pair that runs the other way is visible rather than hidden.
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
MIN_MODELS = 150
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

    comp = pd.read_csv(f"{DATA}/screened_compounds_rel_8.5_inchi.csv")
    mod = pd.read_csv(f"{DATA}/Model.csv", low_memory=False)
    s2d = mod.dropna(subset=["SangerModelID"]).set_index(
        "SangerModelID")["ModelID"].to_dict()

    log("reading GDSC fitted dose response")
    frames = {}
    for fname, label in [("GDSC2_fitted_dose_response_27Oct23.xlsx", "GDSC2"),
                         ("GDSC1_fitted_dose_response_27Oct23.xlsx", "GDSC1")]:
        df = pd.read_excel(f"{DATA}/{fname}", sheet_name=0)
        df = df.assign(ModelID=df["SANGER_MODEL_ID"].map(s2d))
        frames[label] = df.dropna(subset=["ModelID"])
        log(f"  {label}: {len(frames[label])} rows")

    # one row per drug and named target gene
    pairs = []
    for _, r in comp.iterrows():
        tgt = str(r.get("TARGET", ""))
        if not tgt or tgt.lower() == "nan":
            continue
        for g in [t.strip() for t in tgt.replace(";", ",").split(",")]:
            g = g.strip()
            if g in eidx:
                pairs.append((int(r["DRUG_ID"]), str(r["DRUG_NAME"]), g,
                              str(r.get("TARGET_PATHWAY", ""))))
    seen, uniq = set(), []
    for p in pairs:
        k = (p[1].lower(), p[2])
        if k not in seen:
            seen.add(k)
            uniq.append(p)
    log(f"{len(uniq)} drug and target-gene pairs with a target in the "
        f"expression matrix")

    results = []
    for n, (did, dname, gene, pathway) in enumerate(uniq, 1):
        best = None
        for label in ("GDSC2", "GDSC1"):
            sub = frames[label]
            sub = sub[sub["DRUG_ID"] == did]
            if len(sub) == 0:
                continue
            ser = sub.groupby("ModelID")["LN_IC50"].mean()
            if best is None or len(ser) > len(best[0]):
                best = (ser, label)
            if len(ser) >= MIN_MODELS:
                break
        if best is None:
            continue
        resp, platform = best
        ids = [m for m in resp.index if m in expr_pos and m in models.index]
        meta = models.loc[ids]
        meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]
                    & meta["OncotreeLineage"].notna()]
        ids = meta.index.tolist()
        if len(ids) < MIN_MODELS:
            continue

        y = np.array([float(resp[m]) for m in ids])
        y = (y - y.mean()) / y.std()
        x = np.array([float(expr[expr_pos[m], eidx[gene]]) for m in ids])
        if x.std() <= 1e-9:
            continue
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        one = np.ones((len(ids), 1))
        folds = rng.permutation(np.arange(len(ids)) % FOLDS)
        xz = ((x - x.mean()) / x.std()).reshape(-1, 1)

        rho, prho = stats.spearmanr(x, y)
        p_l = ofold_pred(np.hstack([one, L]), y, folds)
        p_lm = ofold_pred(np.hstack([one, L, xz]), y, folds)
        p_m = ofold_pred(np.hstack([one, xz]), y, folds)
        r2_l, r2_lm, r2_m = r2(y, p_l), r2(y, p_lm), r2(y, p_m)
        inc = r2_lm - r2_l

        nn = len(ids)
        boots = np.empty(BOOT)
        for b in range(BOOT):
            s = rng.integers(0, nn, nn)
            ys = y[s]
            tot = np.sum((ys - ys.mean()) ** 2)
            boots[b] = (np.nan if tot <= 0 else
                        (np.sum((ys - p_l[s]) ** 2)
                         - np.sum((ys - p_lm[s]) ** 2)) / tot)
        lo, hi = np.nanpercentile(boots, [2.5, 97.5])

        strata = {}
        pos = {m: i for i, m in enumerate(ids)}
        for lin, grp in meta.groupby("OncotreeLineage", observed=True):
            sel = np.array([pos[m] for m in grp.index])
            if sel.size >= MIN_STRATUM and x[sel].std() > 1e-9:
                rr, pp = stats.spearmanr(x[sel], y[sel])
                strata[str(lin)] = (int(sel.size), float(rr), float(pp))
        if strata:
            w = sum(v[0] for v in strata.values())
            pooled = sum(v[0] * v[1] for v in strata.values()) / w
            n_sig_within = sum(1 for v in strata.values()
                               if v[2] < 0.05 and v[1] < 0)
        else:
            pooled, n_sig_within = float("nan"), 0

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

        results.append({
            "drug_id": did, "drug": dname, "target_gene": gene,
            "pathway": pathway, "platform": platform, "n_models": nn,
            "spearman_raw": float(rho), "p_raw": float(prho),
            "r2_marker_only": float(r2_m), "r2_lineage": float(r2_l),
            "r2_lineage_plus_marker": float(r2_lm),
            "increment": float(inc), "ci_lo": float(lo), "ci_hi": float(hi),
            "within_lineage_spearman": float(pooled),
            "n_lineages_tested": len(strata),
            "n_lineages_significant_sensitive": n_sig_within,
            "verdict": verdict})
        if n % 25 == 0:
            log(f"  {n}/{len(uniq)} pairs, {len(results)} usable")

    df = pd.DataFrame(results)
    df.to_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
    counts = df["verdict"].value_counts().to_dict()
    masked = df[df["verdict"] == "lineage_masked"].sort_values("increment",
                                                              ascending=False)
    survives = df[df["verdict"] == "survives"].sort_values("increment",
                                                           ascending=False)
    explained = df[df["verdict"] == "lineage_explained"].sort_values(
        "spearman_raw")
    summary = {
        "pairs_tested": int(len(df)),
        "min_models": MIN_MODELS, "folds": FOLDS, "bootstrap": BOOT,
        "seed": SEED, "zero_margin": ZERO_MARGIN,
        "equivalence_margin": EQUIV_MARGIN,
        "verdicts": counts,
        "masked": masked.head(25).round(4).to_dict(orient="records"),
        "survives": survives.head(25).round(4).to_dict(orient="records"),
        "lineage_explained": explained.head(25).round(4).to_dict(
            orient="records"),
        "note": "Exploratory. The claim tested is that higher expression of a "
                "drug's own target predicts sensitivity to it."}
    with open(f"{OUT}/biomarker_scan_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2)
    log(f"verdicts: {counts}")
    log("done")


if __name__ == "__main__":
    main()
