#!/usr/bin/env python3
"""
Paper B method paper, step 8: separating confounding from loss of power.

The pilot reported that lineage adjustment removes 74 percent of the paralog
hits and 91 percent of the genotype hits. Two things cause that and they mean
opposite things. If the effect itself shrinks, lineage was manufacturing the
association and the claim was confounded. If the effect holds its size but the
standard error grows, adjustment has only cost power and the claim may well be
real. No attrition figure can go in the paper until the two are separated.

Two analyses.

1. DIRECT DECOMPOSITION, on the real hits. For every raw hit, the drop in the
   test statistic factorizes exactly:

       log|t_adj / t_raw| = log|effect_adj / effect_raw| + log(se_raw / se_adj)

   The first term is effect shrinkage, the second is standard-error inflation.
   Reported as the share of the median drop attributable to each, and per hit,
   so a hit can be labeled confounded, power-limited, or both.

2. PERMUTATION CALIBRATION. A null in which no confounding exists by
   construction: dependency values are permuted within lineage strata, which
   destroys any gene-level signal while preserving the lineage structure of the
   data exactly, and a known effect is then planted on the real group indicator.
   Running both tests over a grid of planted effects gives the power of each,
   and therefore the attrition that pure power loss predicts. Anything observed
   above that is confounding.
"""
import json
import os
import numpy as np
import pandas as pd
from scipy import stats

WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"
SEED = 20261223
MIN_GROUP = 10
MAX_FAMILY = 8
LOW_EXPR_Q = 1 / 3
N_PERM = 300
DELTAS = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40]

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
    p = np.asarray(p, dtype=float)
    rej = np.zeros(p.shape, dtype=bool)
    qv_out = np.full(p.shape, np.nan)
    idx = np.where(np.isfinite(p))[0]
    if idx.size == 0:
        return rej, qv_out
    order = idx[np.argsort(p[idx])]
    m = order.size
    qv = p[order] * m / np.arange(1, m + 1)
    qv = np.minimum.accumulate(qv[::-1])[::-1]
    qv_out[order] = np.clip(qv, 0, 1)
    rej[order] = qv_out[order] <= q
    return rej, qv_out


def welch_full(A, B):
    """Mean difference, its standard error, t and p, per column."""
    n1, n0 = A.shape[0], B.shape[0]
    m1, m0 = A.mean(0), B.mean(0)
    v1, v0 = A.var(0, ddof=1), B.var(0, ddof=1)
    se = np.sqrt(v1 / n1 + v0 / n0)
    with np.errstate(invalid="ignore", divide="ignore"):
        diff = m1 - m0
        t = diff / se
        dfn = (v1 / n1 + v0 / n0) ** 2
        dfd = (v1 / n1) ** 2 / max(n1 - 1, 1) + (v0 / n0) ** 2 / max(n0 - 1, 1)
        dof = np.where(dfd > 0, dfn / dfd, 1.0)
        p = 2 * stats.t.sf(np.abs(t), dof)
    return diff, se, t, p


def main():
    rng = np.random.default_rng(SEED)
    dep, dep_m, dep_g = load("dep")
    expr, expr_m, expr_g = load("expr")
    cn, cn_m, _ = load("cn")
    hot, hot_m, hot_g = load("mut_hot")
    dam, dam_m, dam_g = load("mut_dam")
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
    E = expr[rows(expr_m)].astype(np.float64)
    H = hot[rows(hot_m)].astype(np.float64)
    D = dam[rows(dam_m)].astype(np.float64)
    complete = np.isfinite(Y).all(axis=0)
    Y = np.where(np.isfinite(Y), Y, 0.0)
    di = {}
    for i, g in enumerate(dep_g):
        if complete[i]:
            di.setdefault(g, i)
    ei, hi, dmi = col_index(expr_g), col_index(hot_g), col_index(dam_g)

    lineage = meta["OncotreeLineage"].to_numpy()
    L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
    Yadj = Y - L @ np.linalg.lstsq(L, Y, rcond=None)[0]

    # ---------------- build the same contrasts, keeping standard errors -----
    cache = f"{OUT}/attrition_contrasts.parquet"
    log("[1] the screens, keeping standard errors")
    records = []

    # genotype
    drivers = []
    for g in ONCOGENES:
        if g in hi and H[:, hi[g]].sum() >= MIN_GROUP:
            drivers.append((f"{g}_hotspot", H[:, hi[g]] > 0))
    for g in SUPPRESSORS:
        if g in dmi and D[:, dmi[g]].sum() >= MIN_GROUP:
            drivers.append((f"{g}_damaging", D[:, dmi[g]] > 0))
    cols = np.array(list(di.values()))
    names = np.array(list(di.keys()))
    have_cache = os.path.exists(cache)
    for k, (dname, grp) in enumerate(drivers, 1):
        if have_cache:
            break
        dr, sr, tr, pr = welch_full(Y[grp][:, cols], Y[~grp][:, cols])
        da, sa, ta, pa = welch_full(Yadj[grp][:, cols], Yadj[~grp][:, cols])
        records.append(pd.DataFrame({
            "screen": "C_genotype", "contrast": dname, "target": names,
            "n_group": int(grp.sum()),
            "diff_raw": dr, "se_raw": sr, "t_raw": tr, "p_raw": pr,
            "diff_adj": da, "se_adj": sa, "t_adj": ta, "p_adj": pa}))
        if k % 10 == 0:
            log(f"  genotype {k}/{len(drivers)}")

    # paralogs
    fam = hgnc.dropna(subset=["gene_group_id"]).copy()
    fam["gid"] = fam["gene_group_id"].astype(str).str.split("|")
    fam = fam.explode("gid")
    groups = fam.groupby("gid")["symbol"].apply(lambda s: sorted(set(s)))
    groups = groups[(groups.str.len() >= 2) & (groups.str.len() <= MAX_FAMILY)]
    seen = set()
    for n_done, (gid, members) in enumerate(groups.items(), 1):
        if have_cache:
            break
        for b in members:
            if b not in ei:
                continue
            x = E[:, ei[b]]
            grp = x <= np.quantile(x, LOW_EXPR_Q)
            if grp.sum() < MIN_GROUP or (~grp).sum() < MIN_GROUP:
                continue
            tn, tc = [], []
            for a in members:
                if a == b or a not in di or (a, b) in seen:
                    continue
                seen.add((a, b))
                tn.append(a)
                tc.append(di[a])
            if not tc:
                continue
            tc = np.array(tc)
            dr, sr, tr, pr = welch_full(Y[grp][:, tc], Y[~grp][:, tc])
            da, sa, ta, pa = welch_full(Yadj[grp][:, tc], Yadj[~grp][:, tc])
            records.append(pd.DataFrame({
                "screen": "A_paralog", "contrast": f"low {b}", "target": tn,
                "n_group": int(grp.sum()),
                "diff_raw": dr, "se_raw": sr, "t_raw": tr, "p_raw": pr,
                "diff_adj": da, "se_adj": sa, "t_adj": ta, "p_adj": pa}))
        if n_done % 400 == 0:
            log(f"  paralog families {n_done}/{len(groups)}")

    if have_cache:
        df = pd.read_parquet(cache)
        log(f"  reused {len(df)} cached contrasts")
    else:
        df = pd.concat(records, ignore_index=True)
    # Benjamini-Hochberg within each screen, written as whole columns so the
    # assignment does not depend on pandas enlarging a frame through .loc
    n = len(df)
    hit_raw = np.zeros(n, dtype=bool)
    q_raw = np.full(n, np.nan)
    hit_adj = np.zeros(n, dtype=bool)
    q_adj = np.full(n, np.nan)
    for scr in ("A_paralog", "C_genotype"):
        idx = np.where((df["screen"] == scr).to_numpy())[0]
        if idx.size == 0:
            continue
        r1, v1 = bh(df["p_raw"].to_numpy()[idx])
        r2_, v2 = bh(df["p_adj"].to_numpy()[idx])
        hit_raw[idx], q_raw[idx] = r1, v1
        hit_adj[idx], q_adj[idx] = r2_, v2
    df["hit_raw"], df["q_raw"] = hit_raw, q_raw
    df["hit_adj"], df["q_adj"] = hit_adj, q_adj
    df.to_parquet(cache)
    log(f"  {len(df)} contrasts kept with standard errors")

    # ---------------- decomposition ----------------
    log("[2] decomposing the drop in the test statistic")
    out = {}
    for scr in ("A_paralog", "C_genotype"):
        d = df[(df["screen"] == scr) & df["hit_raw"]].copy()
        d = d[(d["t_raw"].abs() > 0) & (d["t_adj"].abs() > 0)
              & (d["se_raw"] > 0) & (d["se_adj"] > 0)]
        shrink = np.log(np.abs(d["diff_adj"]) / np.abs(d["diff_raw"]))
        infl = np.log(d["se_raw"] / d["se_adj"])
        total = np.log(np.abs(d["t_adj"]) / np.abs(d["t_raw"]))
        d["log_effect_ratio"] = shrink
        d["log_se_ratio"] = infl
        d["log_t_ratio"] = total
        d["effect_retained"] = np.abs(d["diff_adj"]) / np.abs(d["diff_raw"])
        d["se_ratio"] = d["se_adj"] / d["se_raw"]
        lost = d[~d["hit_adj"]]
        # of the median drop, how much is each term
        med_total = float(total.median())
        med_shrink = float(shrink.median())
        med_infl = float(infl.median())
        out[scr] = {
            "raw_hits": int(len(d)),
            "lost_after_adjustment": int(len(lost)),
            "attrition": round(float(len(lost) / max(len(d), 1)), 4),
            "median_log_t_ratio": round(med_total, 4),
            "median_log_effect_ratio": round(med_shrink, 4),
            "median_log_se_ratio": round(med_infl, 4),
            "share_of_median_drop_from_effect_shrinkage": round(
                med_shrink / med_total, 3) if med_total != 0 else None,
            "share_of_median_drop_from_se_inflation": round(
                med_infl / med_total, 3) if med_total != 0 else None,
            "median_effect_retained_all_raw_hits": round(
                float(d["effect_retained"].median()), 3),
            "median_effect_retained_lost_hits": round(
                float(lost["effect_retained"].median()), 3),
            "median_se_ratio_all_raw_hits": round(float(d["se_ratio"].median()), 3),
            "lost_hits_keeping_80pc_of_effect": int(
                (lost["effect_retained"] >= 0.8).sum()),
            "lost_hits_losing_half_their_effect": int(
                (lost["effect_retained"] < 0.5).sum()),
        }
        log(f"  {scr}: {out[scr]}")
        d.to_parquet(f"{OUT}/attrition_decomposition_{scr}.parquet")

    # ---------------- permutation calibration ----------------
    log("[3] permutation calibration, no confounding by construction")
    lin_codes = pd.Categorical(lineage).codes
    strata = [np.where(lin_codes == c)[0] for c in np.unique(lin_codes)]
    cal = []
    # use a representative set of real group indicators, spanning group size
    reps = []
    for dname, grp in drivers:
        reps.append((f"genotype:{dname}", grp))
    xs = E[:, ei["GAPDH"]] if "GAPDH" in ei else E[:, 0]
    reps.append(("paralog-like tertile", xs <= np.quantile(xs, LOW_EXPR_Q)))
    reps = [r for r in reps if MIN_GROUP <= r[1].sum() <= len(ids) - MIN_GROUP]
    reps = reps[:: max(1, len(reps) // 6)][:6]
    log(f"  calibrating on {len(reps)} group indicators and {len(DELTAS)} effects")

    base_cols = rng.choice(len(di), size=N_PERM, replace=True)
    base_vals = Y[:, np.array(list(di.values()))[base_cols]]
    for label, grp in reps:
        for delta in DELTAS:
            sig_raw = sig_adj = 0
            for j in range(N_PERM):
                y = base_vals[:, j].copy()
                # permute within lineage: kills signal, keeps lineage structure
                for s in strata:
                    y[s] = rng.permutation(y[s])
                y = y + delta * grp
                yadj = y - L @ np.linalg.lstsq(L, y, rcond=None)[0]
                _, _, _, p1 = welch_full(y[grp].reshape(-1, 1),
                                         y[~grp].reshape(-1, 1))
                _, _, _, p2 = welch_full(yadj[grp].reshape(-1, 1),
                                         yadj[~grp].reshape(-1, 1))
                sig_raw += int(p1[0] < 0.05)
                sig_adj += int(p2[0] < 0.05)
            pr, pa = sig_raw / N_PERM, sig_adj / N_PERM
            cal.append({"indicator": label, "n_group": int(grp.sum()),
                        "planted_effect": delta,
                        "power_raw": pr, "power_adjusted": pa,
                        "predicted_attrition_from_power_alone":
                            round(1 - pa / pr, 4) if pr > 0 else None})
        log(f"  done {label}")
    cal_df = pd.DataFrame(cal)
    cal_df.to_parquet(f"{OUT}/attrition_power_calibration.parquet")
    pooled = cal_df[cal_df["power_raw"] >= 0.2]
    out["power_calibration"] = {
        "permutations_per_cell": N_PERM,
        "planted_effects": DELTAS,
        "indicators": [r[0] for r in reps],
        "median_predicted_attrition_from_power_alone": round(
            float(pooled["predicted_attrition_from_power_alone"].median()), 4),
        "max_predicted_attrition_from_power_alone": round(
            float(pooled["predicted_attrition_from_power_alone"].max()), 4),
        "note": "Within-lineage permutation destroys any gene-level signal "
                "while preserving lineage structure exactly, so a planted "
                "effect here is unconfounded by construction. Any attrition "
                "observed on the real data above this level is confounding."}
    log(f"  {out['power_calibration']}")

    with open(f"{OUT}/attrition_decomposition.json", "w") as fh:
        json.dump(out, fh, indent=2)
    log("done")


if __name__ == "__main__":
    main()
