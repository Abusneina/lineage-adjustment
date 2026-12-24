#!/usr/bin/env python3
"""
Paper B redesign pilot, step 5: confirmation pass on the shortlisted candidates.

Exploratory. Nothing here is preregistered.

A hit in screen A or screen C can have a duller explanation than the one
claimed. The two that matter:

  for a paralog pair, the cells where the partner is low may simply be cells
  that do not express the family at all, so the target's own expression is
  added as a covariate;
  for a genotype contrast, the altered models may differ in growth rate.

So each shortlisted candidate is refitted with lineage, growth rate and the
target gene's own expression as covariates, and the group difference is taken
from that fit, with a percentile bootstrap interval over the analysis set.
Cohen's d is reported on the adjusted residuals, so the effect size is
comparable across candidates.
"""
import json
import numpy as np
import pandas as pd

WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
SEED = 20261223
BOOT = 2000
TOP = 30
LOW_EXPR_Q = 1 / 3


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
    out = {}
    for i, g in enumerate(genes):
        out.setdefault(g, i)
    return out


def adjusted_difference(y, grp, X, rng):
    """Coefficient on grp in a least-squares fit of y on [X, grp], with a
    percentile bootstrap interval and Cohen's d on the adjusted residuals."""
    D = np.hstack([X, grp.reshape(-1, 1).astype(float)])
    beta = np.linalg.lstsq(D, y, rcond=None)[0]
    est = float(beta[-1])
    resid = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    a, b = resid[grp], resid[~grp]
    sp = np.sqrt(((a.size - 1) * a.var(ddof=1) + (b.size - 1) * b.var(ddof=1))
                 / max(a.size + b.size - 2, 1))
    d = float((a.mean() - b.mean()) / sp) if sp > 0 else float("nan")
    n = len(y)
    boots = np.empty(BOOT)
    for i in range(BOOT):
        s = rng.integers(0, n, n)
        try:
            boots[i] = np.linalg.lstsq(D[s], y[s], rcond=None)[0][-1]
        except np.linalg.LinAlgError:
            boots[i] = np.nan
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return est, float(lo), float(hi), d


def main():
    rng = np.random.default_rng(SEED)
    dep, dep_m, dep_g = load("dep")
    expr, expr_m, expr_g = load("expr")
    cn, cn_m, cn_g = load("cn")
    hot, hot_m, hot_g = load("mut_hot")
    dam, dam_m, dam_g = load("mut_dam")
    models = pd.read_parquet(f"{WORK}/models.parquet")

    keep = set(dep_m) & set(expr_m) & set(cn_m) & set(hot_m)
    meta = models.loc[sorted(keep)]
    meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]
                & meta["OncotreeLineage"].notna() & meta["growth_rate"].notna()]
    ids = meta.index.tolist()
    log(f"analysis set: {len(ids)} models")

    def rows(ml):
        pos = {m: i for i, m in enumerate(ml)}
        return np.array([pos[m] for m in ids])

    Y = dep[rows(dep_m)].astype(np.float64)
    E = expr[rows(expr_m)].astype(np.float64)
    H = hot[rows(hot_m)].astype(np.float64)
    D = dam[rows(dam_m)].astype(np.float64)
    Y = np.where(np.isfinite(Y), Y, np.nan)

    di = col_index(dep_g)
    ei, hi, dmi = col_index(expr_g), col_index(hot_g), col_index(dam_g)

    lin = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
    gro = meta[["growth_rate"]].to_numpy(dtype=np.float64)
    gro = (gro - gro.mean()) / gro.std()

    A = pd.read_parquet(f"{OUT}/screen_A_paralog.parquet")
    a = A[A["bh_reject_adj"] & (A["diff_lineage_adj"] < 0)].sort_values(
        "diff_lineage_adj").head(TOP)
    C = pd.read_parquet(f"{OUT}/screen_C_genotype.parquet")
    C = C.assign(driver_gene=C["driver"].str.split("_").str[0])
    c = C[C["bh_reject_adj"] & (C["diff_lineage_adj"] < 0)
          & (C["target"] != C["driver_gene"])].sort_values(
        "diff_lineage_adj").head(TOP)

    out = []
    for _, r in a.iterrows():
        tgt, prt = r["target"], r["partner"]
        if tgt not in di or prt not in ei or tgt not in ei:
            continue
        y = Y[:, di[tgt]]
        ok = np.isfinite(y)
        x = E[:, ei[prt]]
        grp = x <= np.quantile(x[ok], LOW_EXPR_Q)
        X = np.hstack([np.ones((ok.sum(), 1)), lin[ok], gro[ok],
                       E[ok][:, [ei[tgt]]]])
        est, lo, hi_, d = adjusted_difference(y[ok], grp[ok], X, rng)
        out.append({"screen": "A_paralog", "candidate": f"{tgt} given low {prt}",
                    "target": tgt, "predictor": f"{prt} low expression",
                    "n_group": int(grp[ok].sum()), "n_total": int(ok.sum()),
                    "raw_diff": float(r["diff"]),
                    "lineage_adj_diff": float(r["diff_lineage_adj"]),
                    "fully_adjusted_diff": est,
                    "ci95": [lo, hi_], "cohens_d": d,
                    "q_lineage_adj": float(r["q_lineage_adj"])})
        log(f"  A {tgt}/{prt}: adjusted {est:+.3f} [{lo:+.3f}, {hi_:+.3f}] d={d:+.2f}")

    for _, r in c.iterrows():
        tgt, drv, kind = r["target"], r["driver_gene"], r["driver"].split("_")[1]
        src, idx = (H, hi) if kind == "hotspot" else (D, dmi)
        if tgt not in di or drv not in idx or tgt not in ei:
            continue
        y = Y[:, di[tgt]]
        ok = np.isfinite(y)
        grp = src[:, idx[drv]] > 0
        X = np.hstack([np.ones((ok.sum(), 1)), lin[ok], gro[ok],
                       E[ok][:, [ei[tgt]]]])
        est, lo, hi_, d = adjusted_difference(y[ok], grp[ok], X, rng)
        out.append({"screen": "C_genotype",
                    "candidate": f"{tgt} given {drv} {kind}",
                    "target": tgt, "predictor": f"{drv} {kind} mutation",
                    "n_group": int(grp[ok].sum()), "n_total": int(ok.sum()),
                    "raw_diff": float(r["diff"]),
                    "lineage_adj_diff": float(r["diff_lineage_adj"]),
                    "fully_adjusted_diff": est,
                    "ci95": [lo, hi_], "cohens_d": d,
                    "q_lineage_adj": float(r["q_lineage_adj"])})
        log(f"  C {tgt}/{drv}: adjusted {est:+.3f} [{lo:+.3f}, {hi_:+.3f}] d={d:+.2f}")

    df = pd.DataFrame(out)
    df["survives_full_adjustment"] = df["ci95"].apply(lambda v: v[1] < 0)
    df = df.sort_values("fully_adjusted_diff")
    df.to_parquet(f"{OUT}/shortlist_confirmation.parquet")
    with open(f"{OUT}/shortlist_confirmation.json", "w") as fh:
        json.dump({"n_models": len(ids), "bootstrap": BOOT, "seed": SEED,
                   "covariates": "lineage one-hot, growth rate, "
                                 "target gene's own expression",
                   "candidates": df.round(4).to_dict(orient="records")},
                  fh, indent=2)
    log(f"{int(df['survives_full_adjustment'].sum())} of {len(df)} candidates "
        f"keep a negative interval after full adjustment")
    log("done")


if __name__ == "__main__":
    main()
