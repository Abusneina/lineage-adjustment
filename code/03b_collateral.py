#!/usr/bin/env python3
"""
Paper B redesign pilot, step 3b: collateral deletion, rerun properly.

Exploratory. Nothing here is preregistered.

The first pass of screen B was dominated by an artifact and was too narrow. Two
corrections:

  1. Sex chromosomes are excluded. In the first pass the largest "deletion"
     groups were ZFY, UTY and KDM5D, deeply deleted in 847 to 872 of 1,206
     models, which is loss of the Y chromosome in female-derived lines and not
     somatic collateral deletion at all. Their paralog partners ZFX, KMT2C and
     KDM5C duly came out as the strongest hits. Any gene whose HGNC cytoband
     starts with X or Y is dropped.
  2. A second, looser deletion threshold is run alongside the deep one, because
     only 131 autosomal-and-sex genes reached ten models at relative copy
     number below 0.25.

The claim being tested stays the same: where a passenger gene is deleted
alongside a tumor suppressor, the cell should become dependent on that
passenger's functional partner. The output therefore also records whether the
deleted gene shares a cytoband with a tumor suppressor, which is what makes a
deletion collateral rather than incidental.
"""
import json
import numpy as np
import pandas as pd

WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
MIN_GROUP = 10
MAX_FAMILY = 8
THRESHOLDS = [0.25, 0.40]

TUMOR_SUPPRESSORS = [
    "TP53", "RB1", "CDKN2A", "CDKN2B", "PTEN", "APC", "SMAD4", "STK11", "NF1",
    "NF2", "VHL", "BRCA1", "BRCA2", "ARID1A", "SMARCA4", "FBXW7", "ATM", "WT1",
    "MEN1", "MSH2", "MLH1", "PALB2", "BAP1", "KEAP1", "TSC1", "TSC2", "CREBBP",
    "KMT2D", "SETD2", "PBRM1", "CDH1", "NOTCH1", "TET2", "ASXL1", "DNMT3A",
    "EP300", "RUNX1", "CBFB", "GATA3", "MAP3K1", "RNF43", "AXIN1", "ZFHX3",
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


def col_index(genes):
    out = {}
    for i, g in enumerate(genes):
        out.setdefault(g, i)
    return out


def bh(p, q=0.10):
    p = np.asarray(p, dtype=float)
    ok = np.isfinite(p)
    rej = np.zeros(p.shape, dtype=bool)
    qv_out = np.full(p.shape, np.nan)
    idx = np.where(ok)[0]
    if idx.size == 0:
        return rej, qv_out
    order = idx[np.argsort(p[idx])]
    m = order.size
    qv = p[order] * m / np.arange(1, m + 1)
    qv = np.minimum.accumulate(qv[::-1])[::-1]
    qv_out[order] = np.clip(qv, 0, 1)
    rej[order] = qv_out[order] <= q
    return rej, qv_out


def welch(A, B):
    from scipy import stats
    n1, n0 = A.shape[0], B.shape[0]
    m1, m0 = A.mean(0), B.mean(0)
    v1, v0 = A.var(0, ddof=1), B.var(0, ddof=1)
    se = np.sqrt(v1 / n1 + v0 / n0)
    with np.errstate(invalid="ignore", divide="ignore"):
        t = (m1 - m0) / se
        dfn = (v1 / n1 + v0 / n0) ** 2
        dfd = (v1 / n1) ** 2 / max(n1 - 1, 1) + (v0 / n0) ** 2 / max(n0 - 1, 1)
        dof = np.where(dfd > 0, dfn / dfd, 1.0)
        p = 2 * stats.t.sf(np.abs(t), dof)
    return m1 - m0, p, n1, n0


def main():
    dep, dep_m, dep_g = load("dep")
    expr, expr_m, expr_g = load("expr")
    cn, cn_m, cn_g = load("cn")
    hot, hot_m, _ = load("mut_hot")
    models = pd.read_parquet(f"{WORK}/models.parquet")
    hgnc = pd.read_parquet(f"{WORK}/hgnc.parquet")

    keep = set(dep_m) & set(expr_m) & set(cn_m) & set(hot_m)
    meta = models.loc[sorted(keep)]
    meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]
                & meta["OncotreeLineage"].notna()]
    ids = meta.index.tolist()
    log(f"analysis set: {len(ids)} models")

    def rows(ml):
        pos = {m: i for i, m in enumerate(ml)}
        return np.array([pos[m] for m in ids])

    Y = dep[rows(dep_m)].astype(np.float64)
    C = cn[rows(cn_m)].astype(np.float64)
    E = expr[rows(expr_m)].astype(np.float64)

    complete = np.isfinite(Y).all(axis=0)
    Y = np.where(np.isfinite(Y), Y, 0.0)
    di = {}
    for i, g in enumerate(dep_g):
        if complete[i]:
            di.setdefault(g, i)
    ci, ei = col_index(cn_g), col_index(expr_g)

    L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
    Yadj = Y - L @ np.linalg.lstsq(L, Y, rcond=None)[0]

    # cytoband and sex-chromosome annotation
    loc = hgnc.dropna(subset=["location"]).set_index("symbol")["location"].to_dict()
    def is_sex(g):
        v = str(loc.get(g, ""))
        return v.startswith("X") or v.startswith("Y") or v.startswith("mito")
    def band(g):
        return str(loc.get(g, "")).split()[0] if g in loc else ""
    ts_bands = {band(t) for t in TUMOR_SUPPRESSORS if band(t)}

    fam = hgnc.dropna(subset=["gene_group_id"]).copy()
    fam["gid"] = fam["gene_group_id"].astype(str).str.split("|")
    fam = fam.explode("gid")
    groups = fam.groupby("gid")["symbol"].apply(lambda s: sorted(set(s)))
    groups = groups[(groups.str.len() >= 2) & (groups.str.len() <= MAX_FAMILY)]
    gene_to_fams = fam.groupby("symbol")["gid"].apply(set).to_dict()
    gid_members = groups.to_dict()

    all_rows = []
    counts = {}
    for thr in THRESHOLDS:
        deep = C < thr
        ndel = deep.sum(axis=0)
        cand = [cn_g[i] for i in np.where(ndel >= MIN_GROUP)[0]]
        cand = [g for g in cand if not is_sex(g)]
        log(f"threshold {thr}: {len(cand)} autosomal genes deleted in >= "
            f"{MIN_GROUP} models")
        rows_t = []
        for k, d in enumerate(cand, 1):
            if d not in ci:
                continue
            partners = set()
            for gid in gene_to_fams.get(d, ()):
                partners.update(gid_members.get(gid, []))
            partners.discard(d)
            tnames = [a for a in sorted(partners) if a in di and not is_sex(a)]
            if not tnames:
                continue
            grp = deep[:, ci[d]]
            if grp.sum() < MIN_GROUP or (~grp).sum() < MIN_GROUP:
                continue
            tcols = np.array([di[a] for a in tnames])
            diff, p, n1, n0 = welch(Y[grp][:, tcols], Y[~grp][:, tcols])
            diff_a, p_a, _, _ = welch(Yadj[grp][:, tcols], Yadj[~grp][:, tcols])
            # is the deleted gene's own transcript actually lost as well
            lost = (np.nanmean(E[grp][:, ei[d]]) - np.nanmean(E[~grp][:, ei[d]])
                    if d in ei else np.nan)
            rows_t.append(pd.DataFrame({
                "threshold": thr, "deleted_gene": d, "target": tnames,
                "n_deleted": n1, "n_intact": n0,
                "deleted_band": band(d),
                "shares_band_with_suppressor": band(d) in ts_bands,
                "expr_shift_of_deleted_gene": lost,
                "diff": diff, "p": p,
                "diff_lineage_adj": diff_a, "p_lineage_adj": p_a}))
            if k % 1000 == 0:
                log(f"  {k}/{len(cand)}")
        if rows_t:
            t_df = pd.concat(rows_t, ignore_index=True)
            t_df["bh_reject"], t_df["q"] = bh(t_df["p"].to_numpy())
            t_df["bh_reject_adj"], t_df["q_lineage_adj"] = bh(t_df["p_lineage_adj"].to_numpy())
            all_rows.append(t_df)
            counts[str(thr)] = {
                "tests": int(len(t_df)),
                "deleted_genes_tested": int(t_df["deleted_gene"].nunique()),
                "hits_lineage_adjusted": int(t_df["bh_reject_adj"].sum()),
                "hits_in_expected_direction": int(
                    (t_df["bh_reject_adj"] & (t_df["diff_lineage_adj"] < 0)).sum()),
                "hits_collateral_to_a_suppressor_band": int(
                    (t_df["bh_reject_adj"] & (t_df["diff_lineage_adj"] < 0)
                     & t_df["shares_band_with_suppressor"]).sum())}
            log(f"  {counts[str(thr)]}")

    df = pd.concat(all_rows, ignore_index=True)
    df.to_parquet(f"{OUT}/screen_B2_collateral_autosomal.parquet")
    summary = {"parameters": {"n_models": len(ids), "thresholds": THRESHOLDS,
                              "min_group": MIN_GROUP, "max_family": MAX_FAMILY,
                              "sex_chromosomes_excluded": True,
                              "bh_q": 0.10},
               "counts": counts,
               "note": "Exploratory pilot. The first pass of this screen was "
                       "dominated by loss of the Y chromosome in female-derived "
                       "lines; sex-chromosome genes are excluded here."}
    hits = df[df["bh_reject_adj"] & (df["diff_lineage_adj"] < 0)].sort_values(
        "diff_lineage_adj")
    summary["hits"] = hits.head(40).round(4).to_dict(orient="records")
    with open(f"{OUT}/screen_B2_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2, default=str)
    log(f"directional hits: {len(hits)}")
    log("done")


if __name__ == "__main__":
    main()
