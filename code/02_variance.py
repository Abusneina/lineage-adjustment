#!/usr/bin/env python3
"""
Paper B redesign pilot, step 2: variance decomposition of gene dependency.

Exploratory. Nothing here is preregistered.

Question: how much of the variance in CRISPR gene effect is attributable to
lineage, to growth rate, to driver genotype, to the gene's own expression and
to the gene's own copy number. Run panel-wide and reported for GLS by name.

Method. Out-of-fold (5-fold) ordinary least squares, R-squared computed from
pooled out-of-fold predictions, so a block that adds nothing scores at or below
zero. Shared blocks (lineage one-hot, growth rate, driver genotype) have the
same design matrix for every gene, so their coefficients are solved once per
fold for all genes at once. The two gene-specific blocks are single columns and
are added by the Frisch-Waugh route, which gives exactly the least-squares fit
of the augmented design and vectorizes across genes.

Reported per gene:
  r2_lineage, r2_growth, r2_genotype, r2_selfexpr, r2_selfcn   each block alone
  inc_* over the lineage+growth baseline
  r2_full                                                       all blocks
"""
import json
import os
import numpy as np
import pandas as pd

WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
SEED = 20261223
FOLDS = 5
RIDGE = 1e-6

# Adam's convention, settled 22 Dec 2026: hotspot calls for oncogenes, damaging
# calls for tumor suppressors.
ONCOGENES = ["KRAS", "NRAS", "HRAS", "BRAF", "PIK3CA", "EGFR", "ERBB2", "MYC",
             "CTNNB1", "NFE2L2", "IDH1", "FGFR3", "MET", "KIT"]
SUPPRESSORS = ["TP53", "PTEN", "RB1", "CDKN2A", "APC", "SMAD4", "STK11",
               "KEAP1", "NF1", "ARID1A", "VHL", "BRCA1", "BRCA2", "SMARCA4",
               "FBXW7", "NOTCH1"]


def log(m):
    print(m, flush=True)


def load(name):
    v = np.load(f"{WORK}/{name}.npy")
    with open(f"{WORK}/{name}_models.json") as fh:
        models = json.load(fh)
    with open(f"{WORK}/{name}_genes.json") as fh:
        genes = json.load(fh)
    return v, models, genes


def col_index(genes):
    """First occurrence of each symbol."""
    out = {}
    for i, g in enumerate(genes):
        out.setdefault(g, i)
    return out


def ofold_r2(Y, P, mask):
    """Pooled out-of-fold R-squared, per column. mask marks usable rows."""
    Yc = np.where(mask, Y, np.nan)
    mu = np.nanmean(Yc, axis=0)
    ss_tot = np.nansum((Yc - mu) ** 2, axis=0)
    ss_res = np.nansum(np.where(mask, (Y - P) ** 2, np.nan), axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return 1.0 - ss_res / ss_tot


def fit_shared(X, Y, folds):
    """Out-of-fold predictions of Y from shared design X. Returns (n x G)."""
    P = np.zeros_like(Y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        B = np.linalg.solve(A, Xt.T @ Y[tr])
        P[te] = X[te] @ B
    return P


def fit_shared_plus_col(X, Y, Z, folds):
    """Out-of-fold predictions from [X, z_g], one z per column of Y.

    Frisch-Waugh: residualize both Y and Z on X using the training rows, then
    the single extra coefficient per gene is a ratio of two column dot products.
    """
    P = np.zeros_like(Y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        By = np.linalg.solve(A, Xt.T @ Y[tr])
        Bz = np.linalg.solve(A, Xt.T @ Z[tr])
        Ry = Y - X @ By
        Rz = Z - X @ Bz
        num = np.einsum("ij,ij->j", Rz[tr], Ry[tr])
        den = np.einsum("ij,ij->j", Rz[tr], Rz[tr])
        gamma = np.divide(num, den, out=np.zeros_like(num),
                          where=den > 1e-10)
        P[te] = X[te] @ By + gamma * Rz[te]
    return P


def main():
    rng = np.random.default_rng(SEED)
    log("loading matrices")
    dep, dep_m, dep_g = load("dep")
    expr, expr_m, expr_g = load("expr")
    cn, cn_m, cn_g = load("cn")
    hot, hot_m, hot_g = load("mut_hot")
    dam, dam_m, dam_g = load("mut_dam")
    models = pd.read_parquet(f"{WORK}/models.parquet")

    # analysis set: every model with all five data types, excluding fibroblast
    # and engineered lines, as the registered population rule does
    sets = [set(dep_m), set(expr_m), set(cn_m), set(hot_m)]
    keep = set.intersection(*sets)
    meta = models.loc[sorted(keep)]
    meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]]
    meta = meta[meta["growth_rate"].notna() & meta["OncotreeLineage"].notna()]
    ids = meta.index.tolist()
    log(f"analysis set: {len(ids)} models")

    def rows(mlist):
        pos = {m: i for i, m in enumerate(mlist)}
        return np.array([pos[m] for m in ids])

    Y = dep[rows(dep_m)][:, :]
    E = expr[rows(expr_m)][:, :]
    C = cn[rows(cn_m)][:, :]
    H = hot[rows(hot_m)][:, :]
    D = dam[rows(dam_m)][:, :]

    ei, ci = col_index(expr_g), col_index(cn_g)
    hi, di = col_index(hot_g), col_index(dam_g)

    # ---- shared blocks ----
    lin = pd.get_dummies(meta["OncotreeLineage"], drop_first=True).to_numpy(dtype=np.float64)
    gro = meta[["growth_rate"]].to_numpy(dtype=np.float64)
    gro = (gro - gro.mean()) / gro.std()

    gcols, gnames = [], []
    for g in ONCOGENES:
        if g in hi:
            v = H[:, hi[g]]
            if v.sum() >= 15:
                gcols.append(v)
                gnames.append(f"{g}_hotspot")
    for g in SUPPRESSORS:
        if g in di:
            v = D[:, di[g]]
            if v.sum() >= 15:
                gcols.append(v)
                gnames.append(f"{g}_damaging")
    GEN = np.column_stack(gcols).astype(np.float64)
    log(f"genotype block: {GEN.shape[1]} drivers ({', '.join(gnames)})")

    one = np.ones((len(ids), 1))
    folds = rng.permutation(np.arange(len(ids)) % FOLDS)

    # ---- outcome matrix, panel-wide ----
    ok = np.isfinite(Y)
    n_ok = ok.sum(axis=0)
    sd = np.nanstd(np.where(ok, Y, np.nan), axis=0)
    usable = (n_ok == len(ids))
    log(f"genes with a complete dependency column: {usable.sum()} of {Y.shape[1]}")
    gi = np.where(usable)[0]
    Yg = Y[:, gi].astype(np.float64)
    gene_names = [dep_g[i] for i in gi]
    mask = np.ones_like(Yg, dtype=bool)

    # gene-specific single columns, aligned to the dependency genes
    def align(M, idx, names):
        Z = np.full((len(ids), len(names)), np.nan, dtype=np.float64)
        have = np.zeros(len(names), dtype=bool)
        for j, g in enumerate(names):
            if g in idx:
                Z[:, j] = M[:, idx[g]]
                have[j] = True
        # mean-impute the few missing cells so the fit is defined everywhere
        cm = np.nanmean(Z, axis=0)
        bad = ~np.isfinite(cm)
        cm[bad] = 0.0
        Z = np.where(np.isfinite(Z), Z, cm)
        return Z, have

    ZE, haveE = align(E, ei, gene_names)
    ZC, haveC = align(C, ci, gene_names)
    log(f"self expression available for {haveE.sum()} genes, "
        f"self copy number for {haveC.sum()} genes")

    results = {}
    blocks = {
        "lineage": np.hstack([one, lin]),
        "growth": np.hstack([one, gro]),
        "genotype": np.hstack([one, GEN]),
    }
    for name, X in blocks.items():
        log(f"fitting block alone: {name} ({X.shape[1]} columns)")
        results[f"r2_{name}"] = ofold_r2(Yg, fit_shared(X, Yg, folds), mask)

    log("fitting block alone: selfexpr")
    results["r2_selfexpr"] = ofold_r2(Yg, fit_shared_plus_col(one, Yg, ZE, folds), mask)
    log("fitting block alone: selfcn")
    results["r2_selfcn"] = ofold_r2(Yg, fit_shared_plus_col(one, Yg, ZC, folds), mask)

    base = np.hstack([one, lin, gro])
    log("fitting baseline: lineage + growth")
    Pbase = fit_shared(base, Yg, folds)
    results["r2_base"] = ofold_r2(Yg, Pbase, mask)

    log("increment over baseline: genotype")
    bg = np.hstack([base, GEN])
    results["r2_base_genotype"] = ofold_r2(Yg, fit_shared(bg, Yg, folds), mask)
    log("increment over baseline: selfexpr")
    results["r2_base_selfexpr"] = ofold_r2(Yg, fit_shared_plus_col(base, Yg, ZE, folds), mask)
    log("increment over baseline: selfcn")
    results["r2_base_selfcn"] = ofold_r2(Yg, fit_shared_plus_col(base, Yg, ZC, folds), mask)

    log("full model: lineage + growth + genotype + self expression")
    results["r2_full_expr"] = ofold_r2(Yg, fit_shared_plus_col(bg, Yg, ZE, folds), mask)

    df = pd.DataFrame(results, index=gene_names)
    df.insert(0, "sd_dependency", sd[gi])
    df.insert(1, "mean_dependency", np.nanmean(Yg, axis=0))
    df["inc_genotype"] = df["r2_base_genotype"] - df["r2_base"]
    df["inc_selfexpr"] = df["r2_base_selfexpr"] - df["r2_base"]
    df["inc_selfcn"] = df["r2_base_selfcn"] - df["r2_base"]
    df["has_selfexpr"] = haveE
    df["has_selfcn"] = haveC
    df.index.name = "gene"
    df.to_parquet(f"{OUT}/variance_decomposition_per_gene.parquet")

    # ---- summary ----
    sel = df[df["sd_dependency"] >= 0.20]
    def describe(frame, label):
        cols = ["r2_lineage", "r2_growth", "r2_genotype", "r2_selfexpr",
                "r2_selfcn", "r2_base", "r2_full_expr",
                "inc_genotype", "inc_selfexpr", "inc_selfcn"]
        return {label: {c: {"median": float(frame[c].median()),
                            "mean": float(frame[c].mean()),
                            "q90": float(frame[c].quantile(0.90))}
                        for c in cols}}

    summary = {"n_models": len(ids), "n_genes": int(len(gene_names)),
               "n_selective_genes": int(sel.shape[0]),
               "folds": FOLDS, "seed": SEED,
               "genotype_drivers": gnames,
               "lineage_levels": int(lin.shape[1] + 1)}
    summary.update(describe(df, "all_genes"))
    summary.update(describe(sel, "selective_genes_sd_ge_0.20"))
    if "GLS" in df.index:
        summary["GLS"] = {k: (float(v) if isinstance(v, (int, float, np.floating))
                              else bool(v))
                          for k, v in df.loc["GLS"].items()}
    for key, col in [("top_lineage", "r2_lineage"), ("top_genotype", "inc_genotype"),
                     ("top_selfexpr", "inc_selfexpr"), ("top_selfcn", "inc_selfcn")]:
        summary[key] = sel.sort_values(col, ascending=False).head(25)[col].round(4).to_dict()

    with open(f"{OUT}/variance_decomposition_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2)
    log(json.dumps({k: summary[k] for k in
                    ["n_models", "n_genes", "n_selective_genes"]}, indent=2))
    log("done")


if __name__ == "__main__":
    main()
