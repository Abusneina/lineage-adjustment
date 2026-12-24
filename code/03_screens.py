#!/usr/bin/env python3
"""
Paper B redesign pilot, step 3: three screens of the high-hit-rate question types.

Exploratory. Nothing here is preregistered. These are pilots run to find out
whether an effect is there before a protocol is written.

  A  paralog buffering: is dependency on gene A stronger where its paralog B is
     low, over HGNC gene families of 2 to 8 members
  B  collateral deletion: is dependency on a family member stronger where a
     neighbouring gene is deeply deleted
  C  genotype-defined dependency: does dependency on any gene differ between
     driver-altered and driver-wild-type models

Every contrast is reported twice, raw and after adjusting the dependency score
for lineage, because the whole point of the redesign is that a claim which does
not survive lineage adjustment is not a claim. Significance is a Welch t test
with Benjamini-Hochberg control at 10 per cent within each screen.
"""
import json
import os
import numpy as np
import pandas as pd

WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
MIN_GROUP = 10          # smallest usable group on either side of a contrast
MAX_FAMILY = 8          # largest HGNC family treated as paralogs
DEEP_DEL = 0.25         # relative copy number below this is a deep deletion
LOW_EXPR_Q = 1 / 3      # bottom tertile of expression marks the low-partner group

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
    out = {}
    for i, g in enumerate(genes):
        out.setdefault(g, i)
    return out


def bh(p, q=0.10):
    """Benjamini-Hochberg. Returns the rejection flag and the q value."""
    p = np.asarray(p, dtype=float)
    ok = np.isfinite(p)
    out_rej = np.zeros(p.shape, dtype=bool)
    out_q = np.full(p.shape, np.nan)
    idx = np.where(ok)[0]
    if idx.size == 0:
        return out_rej, out_q
    order = idx[np.argsort(p[idx])]
    m = order.size
    ranked = p[order]
    qv = ranked * m / np.arange(1, m + 1)
    qv = np.minimum.accumulate(qv[::-1])[::-1]
    out_q[order] = np.clip(qv, 0, 1)
    out_rej[order] = out_q[order] <= q
    return out_rej, out_q


def welch(a_sum, a_sq, n1, b_sum, b_sq, n0):
    """Welch t and two-sided p from group sums, vectorized."""
    from scipy import stats
    m1, m0 = a_sum / n1, b_sum / n0
    v1 = (a_sq - n1 * m1 ** 2) / np.maximum(n1 - 1, 1)
    v0 = (b_sq - n0 * m0 ** 2) / np.maximum(n0 - 1, 1)
    se = np.sqrt(v1 / n1 + v0 / n0)
    with np.errstate(invalid="ignore", divide="ignore"):
        t = (m1 - m0) / se
        dfn = (v1 / n1 + v0 / n0) ** 2
        dfd = (v1 / n1) ** 2 / np.maximum(n1 - 1, 1) + (v0 / n0) ** 2 / np.maximum(n0 - 1, 1)
        dof = np.where(dfd > 0, dfn / dfd, 1.0)
        p = 2 * stats.t.sf(np.abs(t), dof)
    return m1 - m0, t, p


def contrast(Y, group, cols):
    """Mean difference in Y[:, cols] between group and its complement."""
    g = group.astype(bool)
    n1, n0 = int(g.sum()), int((~g).sum())
    A, B = Y[g][:, cols], Y[~g][:, cols]
    return welch(A.sum(0), (A ** 2).sum(0), n1,
                 B.sum(0), (B ** 2).sum(0), n0) + (n1, n0)


def main():
    log("loading")
    dep, dep_m, dep_g = load("dep")
    expr, expr_m, expr_g = load("expr")
    cn, cn_m, cn_g = load("cn")
    hot, hot_m, hot_g = load("mut_hot")
    dam, dam_m, dam_g = load("mut_dam")
    models = pd.read_parquet(f"{WORK}/models.parquet")
    hgnc = pd.read_parquet(f"{WORK}/hgnc.parquet")

    keep = set(dep_m) & set(expr_m) & set(cn_m) & set(hot_m)
    meta = models.loc[sorted(keep)]
    meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]]
    meta = meta[meta["OncotreeLineage"].notna()]
    ids = meta.index.tolist()
    log(f"analysis set: {len(ids)} models")

    def rows(mlist):
        pos = {m: i for i, m in enumerate(mlist)}
        return np.array([pos[m] for m in ids])

    Y = dep[rows(dep_m)].astype(np.float64)
    E = expr[rows(expr_m)].astype(np.float64)
    C = cn[rows(cn_m)].astype(np.float64)
    H = hot[rows(hot_m)].astype(np.float64)
    D = dam[rows(dam_m)].astype(np.float64)

    # dependency columns that are complete across the analysis set
    complete = np.isfinite(Y).all(axis=0)
    Y = np.where(np.isfinite(Y), Y, 0.0)
    di_dep = {}
    for i, g in enumerate(dep_g):
        if complete[i]:
            di_dep.setdefault(g, i)
    log(f"usable dependency columns: {len(di_dep)}")

    ei, ci = col_index(expr_g), col_index(cn_g)
    hi, dmi = col_index(hot_g), col_index(dam_g)

    # lineage-adjusted dependency: residual of Y on the lineage one-hot
    L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
    beta = np.linalg.lstsq(L, Y, rcond=None)[0]
    Yadj = Y - L @ beta
    log("lineage-adjusted dependency matrix built")

    results = {}

    # ---------- screen C: genotype-defined dependency ----------
    log("[C] genotype-defined dependencies")
    drivers = []
    for g in ONCOGENES:
        if g in hi and H[:, hi[g]].sum() >= MIN_GROUP:
            drivers.append((f"{g}_hotspot", H[:, hi[g]]))
    for g in SUPPRESSORS:
        if g in dmi and D[:, dmi[g]].sum() >= MIN_GROUP:
            drivers.append((f"{g}_damaging", D[:, dmi[g]]))
    cols = np.array(list(di_dep.values()))
    names = np.array(list(di_dep.keys()))
    rowsC = []
    for k, (dname, dvec) in enumerate(drivers, 1):
        diff, t, p, n1, n0 = contrast(Y, dvec, cols)
        diff_a, t_a, p_a, _, _ = contrast(Yadj, dvec, cols)
        rowsC.append(pd.DataFrame({
            "driver": dname, "target": names, "n_altered": n1, "n_wt": n0,
            "diff": diff, "p": p, "diff_lineage_adj": diff_a, "p_lineage_adj": p_a}))
        log(f"  {k}/{len(drivers)} {dname}: {n1} altered")
    C_df = pd.concat(rowsC, ignore_index=True)
    C_df["bh_reject"], C_df["q"] = bh(C_df["p"].to_numpy())
    C_df["bh_reject_adj"], C_df["q_lineage_adj"] = bh(C_df["p_lineage_adj"].to_numpy())
    C_df.to_parquet(f"{OUT}/screen_C_genotype.parquet")
    results["C"] = {
        "tests": int(len(C_df)), "drivers": len(drivers),
        "hits_raw": int(C_df["bh_reject"].sum()),
        "hits_lineage_adjusted": int(C_df["bh_reject_adj"].sum()),
        "hits_surviving_both": int((C_df["bh_reject"] & C_df["bh_reject_adj"]).sum())}
    log(f"  {results['C']}")

    # ---------- screen A: paralog buffering ----------
    log("[A] paralog buffering")
    fam = hgnc.dropna(subset=["gene_group_id"]).copy()
    fam["gid"] = fam["gene_group_id"].astype(str).str.split("|")
    fam = fam.explode("gid")
    groups = fam.groupby("gid")["symbol"].apply(lambda s: sorted(set(s)))
    groups = groups[(groups.str.len() >= 2) & (groups.str.len() <= MAX_FAMILY)]
    log(f"  {len(groups)} families of 2 to {MAX_FAMILY} members")

    rowsA = []
    seen = set()
    for n_done, (gid, members) in enumerate(groups.items(), 1):
        for b in members:
            if b not in ei:
                continue
            x = E[:, ei[b]]
            thr = np.quantile(x, LOW_EXPR_Q)
            low = x <= thr
            if low.sum() < MIN_GROUP or (~low).sum() < MIN_GROUP:
                continue
            targets = [a for a in members if a != b and a in di_dep]
            if not targets:
                continue
            key_targets, tcols = [], []
            for a in targets:
                k = (a, b)
                if k in seen:
                    continue
                seen.add(k)
                key_targets.append(a)
                tcols.append(di_dep[a])
            if not tcols:
                continue
            tcols = np.array(tcols)
            diff, t, p, n1, n0 = contrast(Y, low, tcols)
            diff_a, t_a, p_a, _, _ = contrast(Yadj, low, tcols)
            rowsA.append(pd.DataFrame({
                "family": gid, "target": key_targets, "partner": b,
                "n_partner_low": n1, "n_partner_high": n0,
                "diff": diff, "p": p,
                "diff_lineage_adj": diff_a, "p_lineage_adj": p_a}))
        if n_done % 200 == 0:
            log(f"  {n_done}/{len(groups)} families")
    A_df = pd.concat(rowsA, ignore_index=True)
    A_df["bh_reject"], A_df["q"] = bh(A_df["p"].to_numpy())
    A_df["bh_reject_adj"], A_df["q_lineage_adj"] = bh(A_df["p_lineage_adj"].to_numpy())
    A_df.to_parquet(f"{OUT}/screen_A_paralog.parquet")
    results["A"] = {
        "tests": int(len(A_df)),
        "hits_raw": int(A_df["bh_reject"].sum()),
        "hits_lineage_adjusted": int(A_df["bh_reject_adj"].sum()),
        "hits_surviving_both": int((A_df["bh_reject"] & A_df["bh_reject_adj"]).sum()),
        "hits_in_expected_direction": int(
            (A_df["bh_reject_adj"] & (A_df["diff_lineage_adj"] < 0)).sum())}
    log(f"  {results['A']}")

    # ---------- screen B: collateral deletion ----------
    log("[B] collateral deletion of a family member")
    deep = C < DEEP_DEL
    ndel = deep.sum(axis=0)
    cand = [cn_g[i] for i in np.where(ndel >= MIN_GROUP)[0]]
    log(f"  {len(cand)} genes deeply deleted (relative CN < {DEEP_DEL}) "
        f"in at least {MIN_GROUP} models")
    gene_to_fams = fam.groupby("symbol")["gid"].apply(set).to_dict()
    gid_members = groups.to_dict()
    rowsB = []
    for k, d in enumerate(cand, 1):
        if d not in ci:
            continue
        partners = set()
        for gid in gene_to_fams.get(d, ()):
            partners.update(gid_members.get(gid, []))
        partners.discard(d)
        tcols = [di_dep[a] for a in sorted(partners) if a in di_dep]
        tnames = [a for a in sorted(partners) if a in di_dep]
        if not tcols:
            continue
        grp = deep[:, ci[d]]
        if grp.sum() < MIN_GROUP or (~grp).sum() < MIN_GROUP:
            continue
        tcols = np.array(tcols)
        diff, t, p, n1, n0 = contrast(Y, grp, tcols)
        diff_a, t_a, p_a, _, _ = contrast(Yadj, grp, tcols)
        rowsB.append(pd.DataFrame({
            "deleted_gene": d, "target": tnames, "n_deleted": n1, "n_intact": n0,
            "diff": diff, "p": p,
            "diff_lineage_adj": diff_a, "p_lineage_adj": p_a}))
        if k % 500 == 0:
            log(f"  {k}/{len(cand)} deleted genes")
    B_df = pd.concat(rowsB, ignore_index=True)
    B_df["bh_reject"], B_df["q"] = bh(B_df["p"].to_numpy())
    B_df["bh_reject_adj"], B_df["q_lineage_adj"] = bh(B_df["p_lineage_adj"].to_numpy())
    B_df.to_parquet(f"{OUT}/screen_B_collateral.parquet")
    results["B"] = {
        "tests": int(len(B_df)), "deleted_genes_tested": int(B_df["deleted_gene"].nunique()),
        "hits_raw": int(B_df["bh_reject"].sum()),
        "hits_lineage_adjusted": int(B_df["bh_reject_adj"].sum()),
        "hits_surviving_both": int((B_df["bh_reject"] & B_df["bh_reject_adj"]).sum()),
        "hits_in_expected_direction": int(
            (B_df["bh_reject_adj"] & (B_df["diff_lineage_adj"] < 0)).sum())}
    log(f"  {results['B']}")

    results["parameters"] = {
        "n_models": len(ids), "min_group": MIN_GROUP, "max_family": MAX_FAMILY,
        "deep_deletion_threshold": DEEP_DEL, "low_expression_quantile": LOW_EXPR_Q,
        "bh_q": 0.10,
        "paralog_source": "HGNC gene groups, hgnc_complete_set.txt, 23 Dec 2026",
        "note": "Exploratory pilot; no preregistration covers these screens."}
    with open(f"{OUT}/screens_summary.json", "w") as fh:
        json.dump(results, fh, indent=2)
    log("done")


if __name__ == "__main__":
    main()
