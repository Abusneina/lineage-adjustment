#!/usr/bin/env python3
"""
Paper B method paper, step 16: pre-submission hardening.

Four analyses, all exploratory, none registered anywhere:

  A  Does the attrition generalize beyond drug-target expression pairs?
     Five standard cytotoxics against the 1,000 most variable transcripts.

  B  Would principal components do the job better than a lineage indicator?
     The 482 pairs re-tested with the top 5, 10 and 20 PCs in place of
     lineage, plus a planted within-lineage signal that no correct
     adjustment should shrink.

  C  Are the masked claims carried by one lineage?
     Leave-one-lineage-out jackknife on the masked candidates.

  D  Does a finer split inside breast change the ERBB2 results?
     DepMap's own receptor-status annotation, which is not PAM50 and is not
     called PAM50 anywhere in the output.

Nothing here reads or writes the registered run folder.
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

DATA = "/mnt/project-files/protocol_b/data_26Q3"
WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"

SEED = 20261224
FOLDS = 5
BOOT = 2000
MIN_MODELS = 150
MIN_STRATUM = 15
ZERO_MARGIN = 0.01
EQUIV_MARGIN = 0.02
RIDGE = 1e-6
N_VAR_GENES = 1000          # analysis A
N_PCA_GENES = 2000          # genes used to build the PC basis
PC_COUNTS = (5, 10, 20)
PLANT_BETAS = (0.1, 0.2, 0.3)
N_PLANT_PAIRS = 100

CYTOTOXICS = ["Cisplatin", "Paclitaxel", "5-Fluorouracil", "Doxorubicin",
              "Vincristine"]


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


def boot_ci(y, p_base, p_full, rng, boot=BOOT):
    """Paired bootstrap on the increment, vectorized."""
    n = len(y)
    S = rng.integers(0, n, (boot, n))
    ys = y[S]
    tot = ((ys - ys.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    num = ((ys - p_base[S]) ** 2).sum(axis=1) - ((ys - p_full[S]) ** 2).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(tot > 0, num / tot, np.nan)
    return tuple(np.nanpercentile(b, [2.5, 97.5]))


def verdict_of(lo, hi, raw_as_claimed, within_as_claimed):
    if lo > ZERO_MARGIN:
        return "survives"
    if lo > 0 and not raw_as_claimed and within_as_claimed:
        return "lineage_masked"
    if raw_as_claimed and hi < EQUIV_MARGIN:
        return "lineage_explained"
    if not raw_as_claimed and lo <= 0:
        return "no_association"
    return "inconclusive"


def pooled_within(x, y, meta, ids):
    pos = {m: i for i, m in enumerate(ids)}
    strata = {}
    for lin, grp in meta.groupby("OncotreeLineage", observed=True):
        sel = np.array([pos[m] for m in grp.index if m in pos])
        if sel.size >= MIN_STRATUM and x[sel].std() > 1e-9:
            rr, pp = stats.spearmanr(x[sel], y[sel])
            strata[str(lin)] = (int(sel.size), float(rr), float(pp))
    if not strata:
        return float("nan"), strata
    w = sum(v[0] for v in strata.values())
    return sum(v[0] * v[1] for v in strata.values()) / w, strata


# ===================================================================== setup
def load():
    expr = np.load(f"{WORK}/expr.npy")
    expr_m = json.load(open(f"{WORK}/expr_models.json"))
    expr_g = json.load(open(f"{WORK}/expr_genes.json"))
    models = pd.read_parquet(f"{WORK}/models.parquet")
    eidx = {}
    for i, g in enumerate(expr_g):
        eidx.setdefault(g, i)
    epos = {m: i for i, m in enumerate(expr_m)}
    return expr, expr_g, eidx, epos, models


def load_gdsc(models):
    mod = pd.read_csv(f"{DATA}/Model.csv", low_memory=False)
    s2d = mod.dropna(subset=["SangerModelID"]).set_index(
        "SangerModelID")["ModelID"].to_dict()
    frames = {}
    for fname, label in [("GDSC2_fitted_dose_response_27Oct23.xlsx", "GDSC2"),
                         ("GDSC1_fitted_dose_response_27Oct23.xlsx", "GDSC1")]:
        log(f"  reading {label}")
        df = pd.read_excel(f"{DATA}/{fname}", sheet_name=0)
        df = df.assign(ModelID=df["SANGER_MODEL_ID"].map(s2d))
        frames[label] = df.dropna(subset=["ModelID"])
    return frames, mod


def drug_panel(frames, expr_pos, models, name=None, drug_id=None):
    """Return (ids, y, meta, platform) for one compound, best platform."""
    best = None
    for label in ("GDSC2", "GDSC1"):
        sub = frames[label]
        sub = (sub[sub["DRUG_ID"] == drug_id] if drug_id is not None
               else sub[sub["DRUG_NAME"].str.lower() == name.lower()])
        if len(sub) == 0:
            continue
        ser = sub.groupby("ModelID")["LN_IC50"].mean()
        if best is None or len(ser) > len(best[0]):
            best = (ser, label)
        if len(ser) >= MIN_MODELS:
            break
    if best is None:
        return None
    resp, platform = best
    ids = [m for m in resp.index if m in expr_pos and m in models.index]
    meta = models.loc[ids]
    meta = meta[~meta["is_fibroblast"] & ~meta["is_engineered"]
                & meta["OncotreeLineage"].notna()]
    ids = meta.index.tolist()
    if len(ids) < MIN_MODELS:
        return None
    y = np.array([float(resp[m]) for m in ids])
    y = (y - y.mean()) / y.std()
    return ids, y, meta, platform


# ============================================================== analysis A
def analysis_a(expr, expr_g, eidx, epos, models, frames, rng):
    log("A. cytotoxic benchmark")
    # the 1,000 most variable transcripts across the whole expression matrix
    sd = expr.std(axis=0)
    order = np.argsort(sd)[::-1]
    chosen, seen = [], set()
    for i in order:
        g = expr_g[i]
        if g in seen:
            continue
        seen.add(g)
        chosen.append((g, int(i)))
        if len(chosen) == N_VAR_GENES:
            break
    log(f"   {len(chosen)} variable transcripts, sd "
        f"{sd[chosen[-1][1]]:.3f} to {sd[chosen[0][1]]:.3f}")

    rows = []
    for dname in CYTOTOXICS:
        got = drug_panel(frames, epos, models, name=dname)
        if got is None:
            log(f"   {dname}: not usable")
            continue
        ids, y, meta, platform = got
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        one = np.ones((len(ids), 1))
        folds = rng.permutation(np.arange(len(ids)) % FOLDS)
        XL = np.hstack([one, L])
        p_l = ofold_pred(XL, y, folds)
        r2_l = r2(y, p_l)
        rowsx = np.array([epos[m] for m in ids])
        log(f"   {dname} [{platform}] n={len(ids)} lineage R2={r2_l:.3f}")
        for k, (g, gi) in enumerate(chosen, 1):
            x = expr[rowsx, gi]
            if x.std() <= 1e-9:
                continue
            xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
            rho, prho = stats.spearmanr(x, y)
            p_lm = ofold_pred(np.hstack([XL, xz]), y, folds)
            inc = r2(y, p_lm) - r2_l
            lo, hi = boot_ci(y, p_l, p_lm, rng)
            pooled, _ = pooled_within(x, y, meta, ids)
            raw_ok = (prho < 0.01) and (rho < 0)
            v = verdict_of(lo, hi, raw_ok,
                           pooled < 0 if np.isfinite(pooled) else False)
            rows.append({"drug": dname, "platform": platform, "gene": g,
                         "n_models": len(ids), "spearman_raw": float(rho),
                         "p_raw": float(prho), "increment": float(inc),
                         "ci_lo": float(lo), "ci_hi": float(hi),
                         "within_lineage_spearman": float(pooled),
                         "raw_as_claimed": bool(raw_ok), "verdict": v})
            if k % 250 == 0:
                log(f"      {k}/{len(chosen)} genes")
    df = pd.DataFrame(rows)
    df.to_parquet(f"{OUT}/hardening_A_cytotoxic_benchmark.parquet")
    marg = df[df["raw_as_claimed"]]
    out = {
        "pairs_tested": int(len(df)),
        "drugs": sorted(df["drug"].unique().tolist()),
        "genes_per_drug": N_VAR_GENES,
        "verdicts": df["verdict"].value_counts().to_dict(),
        "marginal_hits": int(len(marg)),
        "marginal_hits_surviving": int((marg["ci_lo"] > ZERO_MARGIN).sum()),
        "marginal_hits_lineage_explained": int(
            (marg["verdict"] == "lineage_explained").sum()),
        "attrition_rate": (float(1 - (marg["ci_lo"] > ZERO_MARGIN).mean())
                           if len(marg) else None),
        "per_drug": {},
    }
    for d, g in df.groupby("drug"):
        m = g[g["raw_as_claimed"]]
        out["per_drug"][d] = {
            "n_models": int(g["n_models"].iloc[0]),
            "pairs": int(len(g)),
            "marginal_hits": int(len(m)),
            "surviving": int((m["ci_lo"] > ZERO_MARGIN).sum()),
            "attrition_rate": (float(1 - (m["ci_lo"] > ZERO_MARGIN).mean())
                               if len(m) else None),
            "verdicts": g["verdict"].value_counts().to_dict()}
    return out


# ============================================================== analysis B
def build_pcs(expr, expr_g, epos, models, rng):
    """PCs of the log-normalized expression matrix, on variable genes."""
    sd = expr.std(axis=0)
    order = np.argsort(sd)[::-1]
    keep, seen = [], set()
    for i in order:
        g = expr_g[i]
        if g in seen:
            continue
        seen.add(g)
        keep.append(int(i))
        if len(keep) == N_PCA_GENES:
            break
    M = expr[:, keep]
    M = M - M.mean(axis=0)
    M = M / np.maximum(M.std(axis=0), 1e-9)
    # economy SVD on 2130 x 2000 is cheap enough
    U, S, _ = np.linalg.svd(M, full_matrices=False)
    scores = U[:, :max(PC_COUNTS)] * S[:max(PC_COUNTS)]
    var = (S ** 2) / (S ** 2).sum()
    return scores, var[:max(PC_COUNTS)]


def analysis_b(expr, eidx, epos, models, frames, scan, pcs, pcvar, rng):
    log("B. principal components against lineage")
    rows = []
    cache = {}
    for n, r in enumerate(scan.itertuples(), 1):
        key = (r.drug_id, r.platform)
        if key not in cache:
            got = drug_panel(frames, epos, models, drug_id=int(r.drug_id))
            cache[key] = got
        got = cache[key]
        if got is None:
            continue
        ids, y, meta, platform = got
        gene = r.target_gene
        if gene not in eidx:
            continue
        rowsx = np.array([epos[m] for m in ids])
        x = expr[rowsx, eidx[gene]]
        if x.std() <= 1e-9:
            continue
        xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
        one = np.ones((len(ids), 1))
        folds = rng.permutation(np.arange(len(ids)) % FOLDS)
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        XL = np.hstack([one, L])
        p_l = ofold_pred(XL, y, folds)
        inc_lin = r2(y, ofold_pred(np.hstack([XL, xz]), y, folds)) - r2(y, p_l)
        lo_lin, _ = boot_ci(y, p_l, ofold_pred(np.hstack([XL, xz]), y, folds),
                            rng)
        rec = {"drug": r.drug, "target_gene": gene, "platform": platform,
               "n_models": len(ids), "scan_verdict": r.verdict,
               "increment_lineage": float(inc_lin),
               "ci_lo_lineage": float(lo_lin)}
        P = pcs[rowsx]
        for k in PC_COUNTS:
            XP = np.hstack([one, P[:, :k]])
            p_p = ofold_pred(XP, y, folds)
            p_pm = ofold_pred(np.hstack([XP, xz]), y, folds)
            inc = r2(y, p_pm) - r2(y, p_p)
            lo, hi = boot_ci(y, p_p, p_pm, rng)
            rec[f"increment_pc{k}"] = float(inc)
            rec[f"ci_lo_pc{k}"] = float(lo)
            rec[f"ci_hi_pc{k}"] = float(hi)
            rec[f"r2_pc{k}"] = float(r2(y, p_p))
        rec["r2_lineage"] = float(r2(y, p_l))
        rows.append(rec)
        if n % 50 == 0:
            log(f"   {n}/{len(scan)} pairs")
    df = pd.DataFrame(rows)
    df.to_parquet(f"{OUT}/hardening_B_pc_comparison.parquet")

    surv = df[df["scan_verdict"] == "survives"]
    out = {"pairs": int(len(df)),
           "pc_variance_explained": {f"pc{k}": float(pcvar[:k].sum())
                                     for k in PC_COUNTS},
           "survivors_in_scan": int(len(surv)),
           "survivors_still_surviving": {}, "median_increment": {},
           "shrinkage_vs_lineage": {}}
    out["median_increment"]["lineage"] = float(df["increment_lineage"].median())
    for k in PC_COUNTS:
        out["survivors_still_surviving"][f"pc{k}"] = int(
            (surv[f"ci_lo_pc{k}"] > ZERO_MARGIN).sum())
        out["median_increment"][f"pc{k}"] = float(df[f"increment_pc{k}"].median())
        rat = (surv[f"increment_pc{k}"] /
               surv["increment_lineage"].replace(0, np.nan))
        out["shrinkage_vs_lineage"][f"pc{k}"] = {
            "median_ratio_on_survivors": float(rat.median()),
            "q1": float(rat.quantile(0.25)), "q3": float(rat.quantile(0.75))}
    out["survivors_still_surviving"]["lineage"] = int(
        (surv["ci_lo_lineage"] > ZERO_MARGIN).sum())
    return out, df, cache


def analysis_b_planted(expr, eidx, epos, models, scan, pcs, cache, rng):
    """A signal planted orthogonal to lineage: no correct adjustment shrinks it."""
    log("B2. planted within-lineage signal")
    rows = []
    sel = scan.head(N_PLANT_PAIRS)
    for n, r in enumerate(sel.itertuples(), 1):
        got = cache.get((r.drug_id, r.platform))
        if got is None:
            continue
        ids, y, meta, platform = got
        gene = r.target_gene
        if gene not in eidx:
            continue
        rowsx = np.array([epos[m] for m in ids])
        x = expr[rowsx, eidx[gene]]
        if x.std() <= 1e-9:
            continue
        one = np.ones((len(ids), 1))
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        XL = np.hstack([one, L])
        folds = rng.permutation(np.arange(len(ids)) % FOLDS)
        # marker component orthogonal to lineage
        beta_l = np.linalg.solve(XL.T @ XL + RIDGE * np.eye(XL.shape[1]),
                                 XL.T @ x)
        xperp = x - XL @ beta_l
        if xperp.std() <= 1e-9:
            continue
        xperp_z = (xperp - xperp.mean()) / xperp.std()
        lin_part = XL @ np.linalg.solve(
            XL.T @ XL + RIDGE * np.eye(XL.shape[1]), XL.T @ y)
        noise = rng.standard_normal(len(ids))
        P = pcs[rowsx]
        for beta in PLANT_BETAS:
            ysim = lin_part + beta * xperp_z + 0.5 * noise
            ysim = (ysim - ysim.mean()) / ysim.std()
            xz = xperp_z.reshape(-1, 1)
            inc_l = (r2(ysim, ofold_pred(np.hstack([XL, xz]), ysim, folds))
                     - r2(ysim, ofold_pred(XL, ysim, folds)))
            rec = {"drug": r.drug, "target_gene": gene, "beta": beta,
                   "increment_lineage": float(inc_l)}
            for k in PC_COUNTS:
                XP = np.hstack([one, P[:, :k]])
                rec[f"increment_pc{k}"] = float(
                    r2(ysim, ofold_pred(np.hstack([XP, xz]), ysim, folds))
                    - r2(ysim, ofold_pred(XP, ysim, folds)))
            rows.append(rec)
        if n % 25 == 0:
            log(f"   {n}/{len(sel)} pairs")
    df = pd.DataFrame(rows)
    df.to_parquet(f"{OUT}/hardening_B2_planted_signal.parquet")
    out = {"pairs": int(df["target_gene"].nunique()), "betas": list(PLANT_BETAS),
           "recovered": {}}
    for beta, g in df.groupby("beta"):
        e = {"lineage": float(g["increment_lineage"].median())}
        for k in PC_COUNTS:
            e[f"pc{k}"] = float(g[f"increment_pc{k}"].median())
            e[f"pc{k}_ratio_to_lineage"] = float(
                (g[f"increment_pc{k}"] / g["increment_lineage"]
                 .replace(0, np.nan)).median())
        out["recovered"][str(beta)] = e
    return out


# ============================================================== analysis C
def analysis_c(expr, eidx, epos, models, frames, stab, rng):
    log("C. leave-one-lineage-out jackknife")
    cases = [c for c in stab["cases"]
             if c["scan_verdict"] == "lineage_masked"
             or c["modal_verdict"] == "lineage_masked"]
    out = []
    for c in cases:
        got = drug_panel(frames, epos, models, name=c["drug"])
        if got is None:
            log(f"   {c['drug']}: not usable")
            continue
        ids, y, meta, platform = got
        gene = c["target_gene"]
        rowsx = np.array([epos[m] for m in ids])
        x = expr[rowsx, eidx[gene]]
        xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
        one = np.ones((len(ids), 1))
        L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
        folds = rng.permutation(np.arange(len(ids)) % FOLDS)
        XL = np.hstack([one, L])
        p_l = ofold_pred(XL, y, folds)
        p_lm = ofold_pred(np.hstack([XL, xz]), y, folds)
        full_inc = r2(y, p_lm) - r2(y, p_l)
        full_lo, _ = boot_ci(y, p_l, p_lm, rng)
        pooled_full, strata = pooled_within(x, y, meta, ids)

        lins = [l for l, (nn, _, _) in strata.items() if nn >= MIN_STRATUM]
        drops = []
        for lin in lins:
            keep = meta["OncotreeLineage"].astype(str).to_numpy() != lin
            if keep.sum() < MIN_MODELS:
                continue
            yk = y[keep]
            yk = (yk - yk.mean()) / yk.std()
            xk = x[keep]
            xkz = ((xk - xk.mean()) / xk.std()).reshape(-1, 1)
            mk = meta[keep]
            idk = mk.index.tolist()
            Lk = pd.get_dummies(mk["OncotreeLineage"]).to_numpy(dtype=np.float64)
            onek = np.ones((keep.sum(), 1))
            fk = rng.permutation(np.arange(keep.sum()) % FOLDS)
            XLk = np.hstack([onek, Lk])
            pk = ofold_pred(XLk, yk, fk)
            pkm = ofold_pred(np.hstack([XLk, xkz]), yk, fk)
            inc = r2(yk, pkm) - r2(yk, pk)
            lo, hi = boot_ci(yk, pk, pkm, rng)
            pooled, _ = pooled_within(xk, yk, mk, idk)
            rho, prho = stats.spearmanr(xk, yk)
            drops.append({"dropped": lin, "n_left": int(keep.sum()),
                          "increment": float(inc), "ci_lo": float(lo),
                          "ci_hi": float(hi),
                          "within_lineage_spearman": float(pooled),
                          "marginal_spearman": float(rho),
                          "marginal_p": float(prho)})
        incs = [d["increment"] for d in drops]
        los = [d["ci_lo"] for d in drops]
        out.append({
            "drug": c["drug"], "target_gene": gene, "platform": platform,
            "n_models": len(ids), "scan_verdict": c["scan_verdict"],
            "modal_verdict": c["modal_verdict"],
            "stability_share": c["runs_with_ci_lo_above_zero"],
            "full_increment": float(full_inc), "full_ci_lo": float(full_lo),
            "full_within_lineage_spearman": float(pooled_full),
            "lineages_dropped": len(drops),
            "increment_min": float(min(incs)) if incs else None,
            "increment_max": float(max(incs)) if incs else None,
            "increment_median": float(np.median(incs)) if incs else None,
            "ci_lo_min": float(min(los)) if los else None,
            "all_increments_positive": bool(all(i > 0 for i in incs)) if incs else None,
            "all_ci_lo_positive": bool(all(l > 0 for l in los)) if los else None,
            "n_ci_lo_positive": int(sum(1 for l in los if l > 0)),
            "most_influential_lineage": (
                min(drops, key=lambda d: d["increment"])["dropped"]
                if drops else None),
            "drops": drops})
        log(f"   {c['drug']}/{gene}: full {full_inc:+.4f}, "
            f"range {min(incs):+.4f} to {max(incs):+.4f}, "
            f"ci_lo>0 in {sum(1 for l in los if l > 0)}/{len(los)}")
    return out


# ============================================================== analysis D
def analysis_d(expr, eidx, epos, models, frames, modcsv, rng):
    log("D. finer split inside breast, DepMap receptor status")

    def rc(v):
        if not isinstance(v, str) or not v.strip():
            return None
        s = v.upper()
        if "HER2+" in s:
            return "HER2 positive"
        if "TNBC" in s:
            return "Triple negative"
        if "ER+" in s or "ER," in s or "LUMINAL" in s:
            return "ER or PR positive, HER2 negative"
        return None

    sub = modcsv[modcsv["OncotreeLineage"] == "Breast"].copy()
    sub["rstatus"] = sub["ModelSubtypeFeatures"].map(rc)
    lut = sub.dropna(subset=["rstatus"]).set_index("ModelID")["rstatus"].to_dict()
    log(f"   {len(lut)} breast models carry a usable receptor-status label")

    out = {"labels_available": int(len(lut)),
           "label_source": ("DepMap Public 26Q3 Model.csv, column "
                            "ModelSubtypeFeatures. Receptor status, not PAM50."),
           "label_counts": pd.Series(list(lut.values())).value_counts().to_dict(),
           "pairs": []}
    for dname, gene in [("Afatinib", "ERBB2"), ("PF-00299804", "ERBB2"),
                        ("CP724714", "ERBB2"), ("Sapitinib", "ERBB2"),
                        ("Lapatinib", "ERBB2")]:
        got = drug_panel(frames, epos, models, name=dname)
        if got is None:
            continue
        ids, y, meta, platform = got
        keep = np.array([m in lut for m in ids])
        if keep.sum() < 20:
            out["pairs"].append({"drug": dname, "target_gene": gene,
                                 "note": f"only {int(keep.sum())} labelled "
                                         "breast models in this panel"})
            continue
        rowsx = np.array([epos[m] for m in ids])
        x = expr[rowsx, eidx[gene]]
        bi = np.where(keep)[0]
        xb, yb = x[bi], y[bi]
        yb = (yb - yb.mean()) / yb.std()
        lab = np.array([lut[ids[i]] for i in bi])
        rho_b, p_b = stats.spearmanr(xb, yb)
        per = {}
        wsum, wn = 0.0, 0
        for g in sorted(set(lab)):
            s = lab == g
            if s.sum() >= 10 and xb[s].std() > 1e-9:
                rr, pp = stats.spearmanr(xb[s], yb[s])
                per[g] = {"n": int(s.sum()), "spearman": float(rr),
                          "p": float(pp)}
                wsum += s.sum() * rr
                wn += s.sum()
        # out-of-fold increment of the marker over receptor status alone
        one = np.ones((len(bi), 1))
        R = pd.get_dummies(pd.Series(lab)).to_numpy(dtype=np.float64)
        f = rng.permutation(np.arange(len(bi)) % FOLDS)
        xz = ((xb - xb.mean()) / xb.std()).reshape(-1, 1)
        XR = np.hstack([one, R])
        p_r = ofold_pred(XR, yb, f)
        p_rm = ofold_pred(np.hstack([XR, xz]), yb, f)
        inc = r2(yb, p_rm) - r2(yb, p_r)
        lo, hi = boot_ci(yb, p_r, p_rm, rng, boot=1000)
        out["pairs"].append({
            "drug": dname, "target_gene": gene, "platform": platform,
            "labelled_breast_models": int(keep.sum()),
            "spearman_within_breast": float(rho_b), "p_within_breast": float(p_b),
            "pooled_within_receptor_status": (float(wsum / wn) if wn else None),
            "increment_over_receptor_status": float(inc),
            "ci_lo": float(lo), "ci_hi": float(hi),
            "per_group": per})
        log(f"   {dname}/{gene}: n={int(keep.sum())}, breast rho "
            f"{rho_b:+.3f}, increment over receptor status {inc:+.4f}")
    return out


# =================================================================== main
def main():
    rng = np.random.default_rng(SEED)
    log("loading matrices")
    expr, expr_g, eidx, epos, models = load()
    log("loading GDSC")
    frames, modcsv = load_gdsc(models)
    scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
    stab = json.load(open(f"{OUT}/verdict_seed_stability.json"))

    res = {"seed": SEED, "folds": FOLDS, "bootstrap": BOOT,
           "zero_margin": ZERO_MARGIN, "equivalence_margin": EQUIV_MARGIN,
           "note": ("Pre-submission hardening. Exploratory throughout; "
                    "nothing here is covered by any preregistration.")}

    res["A_cytotoxic_benchmark"] = analysis_a(
        expr, expr_g, eidx, epos, models, frames, rng)
    json.dump(res, open(f"{OUT}/hardening_results.json", "w"), indent=1)

    log("building principal components")
    pcs, pcvar = build_pcs(expr, expr_g, epos, models, rng)
    log(f"   top {max(PC_COUNTS)} PCs explain "
        f"{pcvar[:max(PC_COUNTS)].sum():.3f} of variance")
    res["B_pc_comparison"], _, cache = analysis_b(
        expr, eidx, epos, models, frames, scan, pcs, pcvar, rng)
    json.dump(res, open(f"{OUT}/hardening_results.json", "w"), indent=1)

    res["B2_planted_signal"] = analysis_b_planted(
        expr, eidx, epos, models, scan, pcs, cache, rng)
    json.dump(res, open(f"{OUT}/hardening_results.json", "w"), indent=1)

    res["C_jackknife"] = analysis_c(
        expr, eidx, epos, models, frames, stab, rng)
    json.dump(res, open(f"{OUT}/hardening_results.json", "w"), indent=1)

    res["D_receptor_status"] = analysis_d(
        expr, eidx, epos, models, frames, modcsv, rng)
    json.dump(res, open(f"{OUT}/hardening_results.json", "w"), indent=1)
    log(f"wrote {OUT}/hardening_results.json")


if __name__ == "__main__":
    main()
