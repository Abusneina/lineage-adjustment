#!/usr/bin/env python3
"""
Step 17: Vincristine is not in GDSC release 8.5, so the cytotoxic benchmark
ran on four drugs. This adds Vinorelbine, the microtubule destabilizer that
release 8.5 does carry, and rebuilds the analysis A summary over five drugs.
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "/mnt/project-files/protocol_b/newdesign/code")
import importlib.util
spec = importlib.util.spec_from_file_location(
    "h", "/mnt/project-files/protocol_b/newdesign/code/16_hardening.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

OUT = h.OUT
rng = np.random.default_rng(h.SEED + 1)

h.log("loading matrices")
expr, expr_g, eidx, epos, models = h.load()
h.log("loading GDSC")
frames, modcsv = h.load_gdsc(models)

sd = expr.std(axis=0)
order = np.argsort(sd)[::-1]
chosen, seen = [], set()
for i in order:
    g = expr_g[i]
    if g in seen:
        continue
    seen.add(g)
    chosen.append((g, int(i)))
    if len(chosen) == h.N_VAR_GENES:
        break

rows = []
for dname in ["Vinorelbine"]:
    got = h.drug_panel(frames, epos, models, name=dname)
    if got is None:
        h.log(f"{dname}: not usable")
        continue
    ids, y, meta, platform = got
    L = pd.get_dummies(meta["OncotreeLineage"]).to_numpy(dtype=np.float64)
    one = np.ones((len(ids), 1))
    folds = rng.permutation(np.arange(len(ids)) % h.FOLDS)
    XL = np.hstack([one, L])
    p_l = h.ofold_pred(XL, y, folds)
    r2_l = h.r2(y, p_l)
    rowsx = np.array([epos[m] for m in ids])
    h.log(f"{dname} [{platform}] n={len(ids)} lineage R2={r2_l:.3f}")
    for k, (g, gi) in enumerate(chosen, 1):
        x = expr[rowsx, gi]
        if x.std() <= 1e-9:
            continue
        xz = ((x - x.mean()) / x.std()).reshape(-1, 1)
        rho, prho = stats.spearmanr(x, y)
        p_lm = h.ofold_pred(np.hstack([XL, xz]), y, folds)
        inc = h.r2(y, p_lm) - r2_l
        lo, hi = h.boot_ci(y, p_l, p_lm, rng)
        pooled, _ = h.pooled_within(x, y, meta, ids)
        raw_ok = (prho < 0.01) and (rho < 0)
        rows.append({"drug": dname, "platform": platform, "gene": g,
                     "n_models": len(ids), "spearman_raw": float(rho),
                     "p_raw": float(prho), "increment": float(inc),
                     "ci_lo": float(lo), "ci_hi": float(hi),
                     "within_lineage_spearman": float(pooled),
                     "raw_as_claimed": bool(raw_ok),
                     "verdict": h.verdict_of(
                         lo, hi, raw_ok,
                         pooled < 0 if np.isfinite(pooled) else False)})
        if k % 250 == 0:
            h.log(f"   {k}/{len(chosen)} genes")

old = pd.read_parquet(f"{OUT}/hardening_A_cytotoxic_benchmark.parquet")
df = pd.concat([old, pd.DataFrame(rows)], ignore_index=True)
df.to_parquet(f"{OUT}/hardening_A_cytotoxic_benchmark.parquet")

marg = df[df["raw_as_claimed"]]
out = {
    "pairs_tested": int(len(df)),
    "drugs": sorted(df["drug"].unique().tolist()),
    "genes_per_drug": h.N_VAR_GENES,
    "drug_not_in_gdsc_85": ["Vincristine"],
    "substitution_note": ("Vincristine is absent from GDSC release 8.5. "
                          "Vinorelbine, the microtubule destabilizer the "
                          "release does carry, was used in its place."),
    "verdicts": df["verdict"].value_counts().to_dict(),
    "marginal_hits": int(len(marg)),
    "marginal_hits_surviving": int((marg["ci_lo"] > h.ZERO_MARGIN).sum()),
    "marginal_hits_lineage_explained": int(
        (marg["verdict"] == "lineage_explained").sum()),
    "attrition_rate": float(1 - (marg["ci_lo"] > h.ZERO_MARGIN).mean()),
    "per_drug": {},
}
for d, g in df.groupby("drug"):
    m = g[g["raw_as_claimed"]]
    out["per_drug"][d] = {
        "n_models": int(g["n_models"].iloc[0]),
        "pairs": int(len(g)),
        "marginal_hits": int(len(m)),
        "surviving": int((m["ci_lo"] > h.ZERO_MARGIN).sum()),
        "attrition_rate": (float(1 - (m["ci_lo"] > h.ZERO_MARGIN).mean())
                           if len(m) else None),
        "verdicts": g["verdict"].value_counts().to_dict()}

res = json.load(open(f"{OUT}/hardening_results.json"))
res["A_cytotoxic_benchmark"] = out
json.dump(res, open(f"{OUT}/hardening_results.json", "w"), indent=1)
h.log(f"A rebuilt over {len(out['drugs'])} drugs, {out['pairs_tested']} pairs, "
      f"attrition {out['attrition_rate']:.4f}")
