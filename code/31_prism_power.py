#!/usr/bin/env python3
"""
Step 31: positive controls for the PRISM test, run before any of the
replication result is written into the manuscript.

Three questions:
  A  Does lineage alone explain PRISM response, as it does GDSC response?
     If the lineage design is empty in PRISM, nothing downstream can work.
  B  Scanned fresh inside PRISM, over every compound and every gene in the
     expression subset, does any expression term clear the zero margin?
     This asks whether the procedure can detect anything at all in PRISM,
     without borrowing a hypothesis from GDSC.
  C  What is the smallest increment the PRISM test could have called,
     pair by pair, so the limitation can state the floor.
"""
import json
import numpy as np
import pandas as pd

ROOT = "/mnt/project-files/paperb/build"
DATA, OUT = f"{ROOT}/data", f"{ROOT}/out"
SEED, FOLDS, BOOT = 20261224, 5, 2000
MIN_MODELS, ZERO_MARGIN, RIDGE = 100, 0.01, 1e-6


def log(m): print(m, flush=True)


def ofold_pred(X, y, folds):
    p = np.zeros_like(y)
    for f in range(FOLDS):
        tr, te = folds != f, folds == f
        Xt = X[tr]
        A = Xt.T @ Xt + RIDGE * np.eye(X.shape[1])
        p[te] = X[te] @ np.linalg.solve(A, Xt.T @ y[tr])
    return p


def r2(y, p): return 1.0 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def boot_lo_hi(y, p_b, p_f, rng, boot=BOOT):
    n = len(y); S = rng.integers(0, n, (boot, n)); ys = y[S]
    tot = ((ys - ys.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    num = (((ys - p_b[S]) ** 2).sum(axis=1) - ((ys - p_f[S]) ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(tot > 0, num / tot, np.nan)
    return np.nanpercentile(b, [2.5, 97.5])


rng = np.random.default_rng(SEED)
expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
if "ModelID" in expr.columns: expr = expr.set_index("ModelID")
expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
meta = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease"]].copy()
meta["bad"] = meta["OncotreeLineage"].eq("Fibroblast") | meta["OncotreePrimaryDisease"]\
    .fillna("").str.contains("Engineered|Non-Cancerous", case=False, regex=True)
meta = meta[~meta["bad"] & meta["OncotreeLineage"].notna()]

pr = pd.read_parquet(f"{DATA}/prism_primary_shared_subset.parquet")
pr["b"] = pr["broad_id"].str.replace("^BRD:", "", regex=True)
pr = pr.drop(columns=["broad_id", "broad_id_base"]).set_index("b").astype(float)
genes = [g for g in expr.columns if expr[g].notna().any()]
log(f"{pr.shape[0]} compounds, {len(genes)} genes, {pr.shape[1]} model columns")

# ---- A: lineage-only fit, PRISM and GDSC ------------------------------------
resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
lin_prism, lin_gdsc = [], []
for brd, row in pr.iterrows():
    ser = row.dropna()
    ids = [m for m in ser.index if m in meta.index]
    if len(ids) < MIN_MODELS: continue
    y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
    L = pd.get_dummies(meta.loc[ids, "OncotreeLineage"]).to_numpy(float)
    X = np.hstack([np.ones((len(ids), 1)), L])
    folds = rng.permutation(len(ids)) % FOLDS
    lin_prism.append(r2(y, ofold_pred(X, y, folds)))
log(f"A: lineage-only out-of-fold R2 in PRISM over {len(lin_prism)} compounds: "
    f"median {np.median(lin_prism):.4f}, q90 {np.quantile(lin_prism,0.9):.4f}, "
    f"max {max(lin_prism):.4f}, share above 0.05: {np.mean(np.array(lin_prism)>0.05):.3f}")

for (did, ds), sub in resp.groupby(["DRUG_ID", "dataset"]):
    ser = sub.groupby("ModelID")["LN_IC50"].mean()
    ids = [m for m in ser.index if m in meta.index]
    if len(ids) < 150: continue
    y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
    L = pd.get_dummies(meta.loc[ids, "OncotreeLineage"]).to_numpy(float)
    X = np.hstack([np.ones((len(ids), 1)), L])
    folds = rng.permutation(len(ids)) % FOLDS
    lin_gdsc.append(r2(y, ofold_pred(X, y, folds)))
log(f"A: lineage-only out-of-fold R2 in GDSC over {len(lin_gdsc)} drug-platform sets: "
    f"median {np.median(lin_gdsc):.4f}, q90 {np.quantile(lin_gdsc,0.9):.4f}, "
    f"max {max(lin_gdsc):.4f}, share above 0.05: {np.mean(np.array(lin_gdsc)>0.05):.3f}")

# ---- B: fresh scan inside PRISM --------------------------------------------
rows = []
for i, (brd, row) in enumerate(pr.iterrows(), 1):
    if i % 40 == 0: log(f"  B: {i}/{len(pr)} compounds scanned, {len(rows)} fits")
    ser = row.dropna()
    ids = [m for m in ser.index if m in meta.index and m in expr.index]
    if len(ids) < MIN_MODELS: continue
    y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
    L = pd.get_dummies(meta.loc[ids, "OncotreeLineage"]).to_numpy(float)
    base = np.hstack([np.ones((len(ids), 1)), L])
    folds = rng.permutation(len(ids)) % FOLDS
    p_b = ofold_pred(base, y, folds); r2b = r2(y, p_b)
    E = expr.loc[ids, genes].to_numpy(float)
    for j, g in enumerate(genes):
        x = E[:, j]
        if not np.isfinite(x).all() or x.std() < 1e-9: continue
        full = np.hstack([base, ((x - x.mean()) / x.std()).reshape(-1, 1)])
        rows.append((brd, g, len(ids), r2(y, ofold_pred(full, y, folds)) - r2b))
sc = pd.DataFrame(rows, columns=["broad_id_base", "gene", "n", "increment"])
sc.to_parquet(f"{OUT}/prism_internal_scan.parquet", index=False)
log(f"B: {len(sc):,} compound-gene fits inside PRISM; "
    f"max {sc.increment.max():.4f}, "
    f"above 0.02: {(sc.increment>0.02).sum()}, above 0.05: {(sc.increment>0.05).sum()}, "
    f"above 0.10: {(sc.increment>0.10).sum()}")

top = sc.nlargest(25, "increment").copy()
los, his = [], []
for _, t in top.iterrows():
    ser = pr.loc[t.broad_id_base].dropna()
    ids = [m for m in ser.index if m in meta.index and m in expr.index]
    y = ser[ids].to_numpy(float); y = (y - y.mean()) / y.std()
    L = pd.get_dummies(meta.loc[ids, "OncotreeLineage"]).to_numpy(float)
    base = np.hstack([np.ones((len(ids), 1)), L])
    x = expr.loc[ids, t.gene].to_numpy(float)
    full = np.hstack([base, ((x - x.mean()) / x.std()).reshape(-1, 1)])
    folds = rng.permutation(len(ids)) % FOLDS
    p_b, p_f = ofold_pred(base, y, folds), ofold_pred(full, y, folds)
    lo, hi = boot_lo_hi(y, p_b, p_f, rng)
    los.append(lo); his.append(hi)
top["ci_lo"], top["ci_hi"] = los, his
top["clears_margin"] = top.ci_lo > ZERO_MARGIN
top.to_parquet(f"{OUT}/prism_internal_top.parquet", index=False)
log(f"B: of the 25 strongest, {int(top.clears_margin.sum())} clear the zero margin")
log(top[["broad_id_base", "gene", "n", "increment", "ci_lo", "clears_margin"]]
    .head(12).to_string(index=False))

# ---- C: detection floor -----------------------------------------------------
rep = pd.read_parquet(f"{OUT}/prism_replication.parquet")
te = rep[rep.prism_outcome != "not_tested"].copy()
te["half_width"] = (te.prism_ci_hi - te.prism_ci_lo) / 2
te["detectable_from"] = ZERO_MARGIN + te.half_width
surv = te[te.scan_verdict == "survives"]
log(f"C: PRISM half width median {te.half_width.median():.4f}; an increment must reach "
    f"about {te.detectable_from.median():.4f} to be called. For the surviving pairs the "
    f"floor runs {surv.detectable_from.min():.4f} to {surv.detectable_from.max():.4f}, "
    f"against GDSC increments of {surv.scan_increment.min():.4f} to {surv.scan_increment.max():.4f}; "
    f"{int((surv.scan_increment > surv.detectable_from).sum())} of {len(surv)} GDSC increments "
    f"sit above their own PRISM floor")

json.dump({
    "lineage_only_prism": {"n": len(lin_prism), "median": float(np.median(lin_prism)),
                           "q90": float(np.quantile(lin_prism, 0.9)), "max": float(max(lin_prism)),
                           "share_above_0.05": float(np.mean(np.array(lin_prism) > 0.05))},
    "lineage_only_gdsc": {"n": len(lin_gdsc), "median": float(np.median(lin_gdsc)),
                          "q90": float(np.quantile(lin_gdsc, 0.9)), "max": float(max(lin_gdsc)),
                          "share_above_0.05": float(np.mean(np.array(lin_gdsc) > 0.05))},
    "internal_scan": {"fits": int(len(sc)), "max_increment": float(sc.increment.max()),
                      "above_0.02": int((sc.increment > 0.02).sum()),
                      "above_0.05": int((sc.increment > 0.05).sum()),
                      "above_0.10": int((sc.increment > 0.10).sum()),
                      "top25_clearing_margin": int(top.clears_margin.sum())},
    "floor": {"median_half_width": float(te.half_width.median()),
              "median_detectable_from": float(te.detectable_from.median()),
              "survivors_above_floor": int((surv.scan_increment > surv.detectable_from).sum()),
              "survivors_tested": int(len(surv))},
}, open(f"{OUT}/prism_power.json", "w"), indent=1)
