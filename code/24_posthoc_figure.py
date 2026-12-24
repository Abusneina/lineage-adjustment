#!/usr/bin/env python3
"""Step 24: Supplementary Figure S5, the per-lineage and jackknife detail for
the two pairs reported as masked in substance. Post hoc, like the analyses in
21_posthoc.py."""
import importlib.util
import json
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "posthoc", os.path.join(_here, "21_posthoc.py"))
ph = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ph)

OUT = ph.OUT
DATA = ph.DATA
STAMP = os.environ.get("STAMP", "2026-12-24_1500")

CHARCOAL = "#2E2E34"
CRIMSON = "#B3123C"
AMBER = "#D99E0B"
PURPLE = "#5B4B8A"
GRAY = "#8A8A93"

plt.rcParams.update({
    "figure.dpi": 300, "savefig.dpi": 300,
    "font.family": "DejaVu Sans", "font.size": 8,
    "axes.edgecolor": CHARCOAL, "axes.labelcolor": CHARCOAL,
    "text.color": CHARCOAL, "xtick.color": CHARCOAL, "ytick.color": CHARCOAL,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.7, "legend.frameon": False,
})


def load():
    expr = pd.read_parquet(f"{DATA}/expression_target_genes_subset.parquet")
    if "ModelID" in expr.columns:
        expr = expr.set_index("ModelID")
    expr.columns = [c.split(" (")[0].strip() for c in expr.columns]
    resp = pd.read_parquet(f"{DATA}/gdsc_panel.parquet")
    at = pd.read_parquet(f"{DATA}/analysis_table.parquet")
    meta = at.set_index("ModelID")[["OncotreeLineage", "OncotreePrimaryDisease",
                                   "C1_growth_rate"]].copy()
    meta = meta.rename(columns={"C1_growth_rate": "growth_rate"})
    meta["is_fibroblast"] = meta["OncotreeLineage"].eq("Fibroblast")
    meta["is_engineered"] = meta["OncotreePrimaryDisease"].fillna("").str.contains(
        "Engineered|Non-Cancerous", case=False, regex=True)
    return expr, resp, meta


def main():
    expr, resp, meta = load()
    scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
    res = json.load(open(f"{OUT}/posthoc_results.json"))
    jack = {f["drug"]: f["jackknife"] for f in res["focus_pairs"]}

    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.1))
    panels = [("Crizotinib", "ALK", axes[0], "A"),
              ("PF-00299804", "ERBB2", axes[1], "B")]
    strata_out = []
    for drug, gene, ax, letter in panels:
        row = scan[(scan["drug"] == drug) & (scan["target_gene"] == gene)].iloc[0]
        pan = ph.Panel(expr, resp, meta, int(row["drug_id"]), row["platform"],
                       gene)
        rho_panel = float(row["spearman_raw"])
        _, strata = ph.pooled_within(pan.x, pan.y, pan.lineage)
        st = sorted(strata.items(), key=lambda t: t[1][1])[:9]
        labs = [k for k, _ in st]
        vals = [v[1] for _, v in st]
        ns = [v[0] for _, v in st]
        for k, v in strata.items():
            strata_out.append({"drug": drug, "target_gene": gene,
                               "lineage": k, "n": v[0], "spearman": v[1],
                               "p": v[2]})
        yy = np.arange(len(st))[::-1]
        cols = [CRIMSON if v < 0 else GRAY for v in vals]
        ax.barh(yy, vals, height=0.6, color=cols, alpha=0.85,
                edgecolor=CHARCOAL, linewidth=0.4)
        ax.axvline(0, color=CHARCOAL, lw=0.8)
        ax.axvline(rho_panel, color=PURPLE, lw=1.4, ls="--")
        ax.set_yticks(yy)
        ax.set_yticklabels([f"{l} ({n})" for l, n in zip(labs, ns)],
                           fontsize=7)
        ax.set_xlabel("Spearman, target expression\nagainst ln IC$_{50}$")
        ax.set_xlim(-0.75, 0.50)
        ax.set_title(letter, loc="left", fontweight="bold")
        name = "Dacomitinib" if drug == "PF-00299804" else drug
        ax.text(0.97, 0.04, f"{name}\n{gene}", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=7.5, color=CHARCOAL,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
        ax.text(rho_panel, len(st) - 0.4, "  panel-wide", color=PURPLE,
                fontsize=6.8, va="center")

    # C: the jackknife, drop by drop
    ax = axes[2]
    rows = []
    for drug, label, color in (("Crizotinib", "Crizotinib, ALK", CRIMSON),
                               ("PF-00299804", "Dacomitinib, ERBB2", AMBER)):
        for d in jack[drug]["drops"]:
            rows.append((label, color, d["dropped"], d["increment"],
                         d["ci_lo"]))
    rows = sorted(rows, key=lambda r: r[3])
    yy = np.arange(len(rows))
    for i, (label, color, dropped, inc, lo) in enumerate(rows):
        ax.plot([lo, inc], [i, i], color=color, lw=1.6, solid_capstyle="round")
        ax.plot([inc], [i], "o", color=color, ms=3.0)
    ax.axvline(0, color=CHARCOAL, lw=0.8)
    ax.axvline(ph.ZERO_MARGIN, color=PURPLE, lw=1.0, ls=":")
    ax.set_yticks(yy)
    ax.set_yticklabels([r[2] for r in rows], fontsize=6.2)
    ax.set_xlabel("Increment over lineage\nwith the lineage dropped")
    ax.set_title("C", loc="left", fontweight="bold")
    ax.set_ylim(-0.9, len(rows) + 2.2)
    for label, color, yfrac in (("Crizotinib, ALK", CRIMSON, 0.99),
                                ("Dacomitinib, ERBB2", AMBER, 0.94)):
        ax.text(0.99, yfrac, label, transform=ax.transAxes, ha="right",
                va="top", fontsize=6.8, color=color)

    fig.tight_layout(pad=0.6)
    out = f"{OUT}/{STAMP}_figureS5.png"
    fig.savefig(out, bbox_inches="tight")
    pd.DataFrame(strata_out).to_parquet(f"{OUT}/posthoc_per_lineage.parquet")
    print("wrote", out)
    print("per-lineage rows:", len(strata_out))


if __name__ == "__main__":
    main()
