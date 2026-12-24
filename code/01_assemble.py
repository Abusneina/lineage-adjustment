#!/usr/bin/env python3
"""
Paper B redesign pilot, step 1: assemble the model-level analysis base.

Exploratory. Nothing here is preregistered. No file in
protocol_b/analysis/2026-12-23_0845_registered_run is read or written.

Builds, into WORK (local, rebuildable):
  dep.npy / dep_models.json / dep_genes.json      CRISPR Chronos gene effect
  expr.npy / expr_models.json / expr_genes.json    log2(TPM+1) expression
  cn.npy / cn_models.json / cn_genes.json          relative copy number (WGS)
  mut_dam.npy, mut_hot.npy and their indices       binarized, default entry only
  models.parquet                                   lineage, growth rate, flags

Inputs are the checksum-pinned DepMap Public 26Q3 files in data_26Q3, plus the
genome-wide copy-number matrix pulled from Adam's Drive folder on 23 Dec 2026
(661,789,195 bytes, sha256 31cace66f202adaace306d975b5661c8b77ea82f07d2ed34045eec9c7958fcd6,
the same file the 16 Dec record verified), and HGNC's complete set for gene
families and cytoband locations.
"""
import json
import os
import sys
import hashlib
import numpy as np
import pandas as pd

DATA = "/mnt/project-files/protocol_b/data_26Q3"
CN_FULL = "/home/user/cn_download/OmicsCNGeneWGS.csv"
HGNC = "/home/user/hgnc/hgnc_complete_set.txt"
WORK = "/home/user/nd_work"
OUT = "/mnt/project-files/protocol_b/newdesign/out"

os.makedirs(WORK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)


def log(msg):
    print(msg, flush=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def strip_symbol(col):
    """'GLS (2744)' -> 'GLS'. Leaves a bare symbol alone."""
    return col.split(" (")[0].strip()


def save_matrix(name, models, genes, values):
    np.save(f"{WORK}/{name}.npy", values.astype(np.float32))
    with open(f"{WORK}/{name}_models.json", "w") as fh:
        json.dump(list(models), fh)
    with open(f"{WORK}/{name}_genes.json", "w") as fh:
        json.dump(list(genes), fh)
    log(f"  saved {name}: {values.shape[0]} models x {values.shape[1]} genes")


def build_dep():
    log("[1/6] CRISPR gene effect")
    df = pd.read_csv(f"{DATA}/CRISPRGeneEffect.csv", index_col=0)
    df.index.name = "ModelID"
    genes = [strip_symbol(c) for c in df.columns]
    save_matrix("dep", df.index.tolist(), genes, df.to_numpy(dtype=np.float32))
    return df.index.tolist()


def build_expr():
    log("[2/6] expression (default entry per model)")
    df = pd.read_csv(f"{DATA}/OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv",
                     low_memory=False)
    df = df[df["IsDefaultEntryForModel"] == "Yes"]
    ids = df["ModelID"].tolist()
    drop = ["", "SequencingID", "ModelConditionID", "ModelID",
            "IsDefaultEntryForMC", "IsDefaultEntryForModel"]
    gcols = [c for c in df.columns if c not in drop and not c.startswith("Unnamed")]
    genes = [strip_symbol(c) for c in gcols]
    save_matrix("expr", ids, genes, df[gcols].to_numpy(dtype=np.float32))
    return ids


def build_cn():
    log("[3/6] genome-wide copy number")
    if not os.path.exists(CN_FULL):
        log("  MISSING: genome-wide copy number not on disk; collateral-deletion "
            "and self-copy-number blocks cannot run")
        return []
    df = pd.read_csv(CN_FULL, low_memory=False)
    # six identifier columns, then genes
    idcols = [c for c in df.columns[:8]
              if c.startswith("Unnamed") or c in
              ("SequencingID", "ModelConditionID", "ModelID",
               "IsDefaultEntryForMC", "IsDefaultEntryForModel", "ProfileID")]
    if "IsDefaultEntryForModel" in df.columns:
        df = df[df["IsDefaultEntryForModel"] == "Yes"]
    ids = df["ModelID"].tolist()
    gcols = [c for c in df.columns if c not in idcols and c != "ModelID"]
    genes = [strip_symbol(c) for c in gcols]
    save_matrix("cn", ids, genes, df[gcols].to_numpy(dtype=np.float32))
    return ids


def build_mut(fname, name):
    log(f"[4/6] mutations: {name}")
    df = pd.read_csv(f"{DATA}/{fname}", low_memory=False)
    df = df[df["IsDefaultEntryForModel"] == "Yes"]
    ids = df["ModelID"].tolist()
    drop = ["SequencingID", "ModelID", "ModelConditionID",
            "IsDefaultEntryForModel", "IsDefaultEntryForMC"]
    gcols = [c for c in df.columns if c not in drop and not c.startswith("Unnamed")]
    genes = [strip_symbol(c) for c in gcols]
    vals = (df[gcols].to_numpy(dtype=np.float32) != 0).astype(np.float32)
    save_matrix(name, ids, genes, vals)
    return ids


def growth_rate():
    """Averaging rule as entered in the fifth amendment: unweighted mean of every
    non-missing value for a model, rows mapped through ScreenSequenceMap by
    stripping the two leading underscore-separated fields of the growth-rate key."""
    gr = pd.read_csv(f"{DATA}/CRISPRInferredSequenceGrowthRate.csv")
    smap = pd.read_csv(f"{DATA}/ScreenSequenceMap.csv")
    key = gr["SequenceID"].str.split("_", n=2).str[2]
    m = dict(zip(smap["SequenceID"], smap["ModelID"]))
    gr = gr.assign(ModelID=key.map(m))
    unmapped = int(gr["ModelID"].isna().sum())
    libs = [c for c in gr.columns if c not in ("SequenceID", "ModelID")]
    long = gr.melt(id_vars="ModelID", value_vars=libs, value_name="v").dropna(subset=["v"])
    out = long.groupby("ModelID")["v"].mean()
    log(f"  growth rate: {len(out)} models, {unmapped} unmapped rows")
    return out


def build_models(dep_ids):
    log("[5/6] model table")
    mod = pd.read_csv(f"{DATA}/Model.csv", low_memory=False)
    keep = ["ModelID", "PatientID", "OncotreeLineage", "OncotreePrimaryDisease",
            "OncotreeSubtype", "DepmapModelType", "GrowthPattern"]
    keep = [c for c in keep if c in mod.columns]
    mod = mod[keep].copy()
    mod["is_fibroblast"] = mod["OncotreeLineage"].eq("Fibroblast")
    eng = mod["OncotreePrimaryDisease"].fillna("").str.contains(
        "Engineered|Non-Cancerous", case=False, regex=True)
    mod["is_engineered"] = eng
    gr = growth_rate()
    mod["growth_rate"] = mod["ModelID"].map(gr)
    mod = mod.set_index("ModelID")
    mod["has_dep"] = mod.index.isin(dep_ids)
    mod.to_parquet(f"{WORK}/models.parquet")
    log(f"  model table: {mod.shape[0]} rows, "
        f"{int(mod['has_dep'].sum())} with dependency data")
    return mod


def build_hgnc():
    log("[6/6] HGNC families and cytobands")
    h = pd.read_csv(HGNC, sep="\t", low_memory=False)
    h = h[h["status"] == "Approved"]
    h = h[h["locus_group"] == "protein-coding gene"]
    cols = ["symbol", "location", "gene_group", "gene_group_id", "entrez_id", "name"]
    h = h[[c for c in cols if c in h.columns]].copy()
    h.to_parquet(f"{WORK}/hgnc.parquet")
    log(f"  HGNC: {h.shape[0]} approved protein-coding genes, "
        f"{h['gene_group_id'].notna().sum()} with a family assignment")
    return h


def main():
    prov = {"built": pd.Timestamp.utcnow().isoformat(), "inputs": {}}
    for f in ["CRISPRGeneEffect.csv",
              "OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv",
              "OmicsSomaticMutationsMatrixDamaging.csv",
              "OmicsSomaticMutationsMatrixHotspot.csv",
              "Model.csv", "CRISPRInferredSequenceGrowthRate.csv",
              "ScreenSequenceMap.csv"]:
        p = f"{DATA}/{f}"
        prov["inputs"][f] = {"bytes": os.path.getsize(p), "sha256": sha256(p)}
        log(f"  pinned {f}")
    for p, label in [(CN_FULL, "OmicsCNGeneWGS.csv"), (HGNC, "hgnc_complete_set.txt")]:
        if os.path.exists(p):
            prov["inputs"][label] = {"bytes": os.path.getsize(p), "sha256": sha256(p)}
            log(f"  pinned {label}")

    dep_ids = build_dep()
    build_expr()
    build_cn()
    build_mut("OmicsSomaticMutationsMatrixDamaging.csv", "mut_dam")
    build_mut("OmicsSomaticMutationsMatrixHotspot.csv", "mut_hot")
    build_models(dep_ids)
    build_hgnc()

    with open(f"{OUT}/provenance_newdesign.json", "w") as fh:
        json.dump(prov, fh, indent=2)
    log("done")


if __name__ == "__main__":
    main()
