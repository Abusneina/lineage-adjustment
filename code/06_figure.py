#!/usr/bin/env python3
"""
Paper B redesign pilot, step 6: the one figure for the design note.

Panel A  out-of-fold R-squared increment over a lineage-and-growth baseline,
         panel-wide, by predictor class, for the 3,027 selectively essential
         genes, against the registered Protocol B increment for pathway mRNA.
Panel B  the lineage-adjustment test: increment with its 95 per cent interval
         for each claim, with the two decision margins marked.

No title is drawn inside the figure; the title belongs in the caption.
"""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "/mnt/project-files/protocol_b/newdesign/out"
STAMP = "2026-12-23_1540"

CHARCOAL = "#2E2E34"
CRIMSON = "#B3123C"
AMBER = "#D99E0B"
PURPLE = "#5B4B8A"
GRAY = "#8A8A93"

plt.rcParams.update({
    "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "axes.edgecolor": CHARCOAL, "axes.labelcolor": CHARCOAL,
    "text.color": CHARCOAL, "xtick.color": CHARCOAL, "ytick.color": CHARCOAL,
    "figure.dpi": 300, "savefig.dpi": 300,
})

df = pd.read_parquet(f"{OUT}/variance_decomposition_per_gene.parquet")
sel = df[df["sd_dependency"] >= 0.20]
lt = json.load(open(f"{OUT}/lineage_adjustment_test.json"))["claims"]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.5, 3.4))

# ---- panel A ----
short = pd.read_parquet(f"{OUT}/shortlist_confirmation.parquet")
rng = np.random.default_rng(7)
groups = [("C_genotype", "Driver genotype", CRIMSON),
          ("A_paralog", "Paralog partner low", PURPLE)]
for i, (key, label, col) in enumerate(groups):
    d = short.loc[short["screen"] == key, "cohens_d"].to_numpy()
    yj = (len(groups) - i) + rng.uniform(-0.17, 0.17, d.size)
    ax1.scatter(np.abs(d), yj, s=22, color=col, alpha=0.75,
                edgecolor=CHARCOAL, linewidth=0.3, zorder=3)
ax1.scatter([0.0], [0.6], s=46, marker="D", color=CHARCOAL, zorder=4)
ax1.set_yticks([2, 1, 0.6])
ax1.set_yticklabels(["Driver genotype\n(30 candidates)",
                     "Paralog partner low\n(30 candidates)",
                     "Pathway mRNA\n(registered null)"])
ax1.set_ylim(0.25, 2.5)
ax1.axvline(0.0, color=GRAY, lw=0.9, ls="--")
ax1.axvline(0.5, color=CHARCOAL, lw=0.7, ls=":")
ax1.axvline(0.8, color=CHARCOAL, lw=0.7, ls=":")
ax1.text(0.5, 2.44, "medium", ha="center", va="bottom", fontsize=7, color=GRAY)
ax1.text(0.8, 2.44, "large", ha="center", va="bottom", fontsize=7, color=GRAY)
ax1.set_xlabel("Effect size |Cohen's $d$| after adjustment for lineage,\n"
               "growth rate and the target's own expression")
ax1.set_xlim(-0.05, 1.55)
ax1.set_title("A", loc="left", fontweight="bold")

# ---- panel B ----
order = ["SLFN11_topotecan", "SLFN11_SN38", "ERBB2_lapatinib",
         "MGMT_temozolomide", "GLSGLUL_CB839"]
names = ["SLFN11 / topotecan", "SLFN11 / SN-38", "ERBB2 / lapatinib",
         "MGMT / temozolomide", "GLS:GLUL / CB-839"]
vcolor = {"survives": CRIMSON, "lineage_masked": PURPLE,
          "inconclusive": AMBER, "lineage_explained": GRAY,
          "no_association": GRAY}
y = np.arange(len(order))[::-1]
for yi, key in zip(y, order):
    r = lt[key]
    lo, hi = r["step3_increment_ci95"]
    c = vcolor.get(r["step5_verdict"], GRAY)
    ax2.plot([lo, hi], [yi, yi], color=c, lw=2.2, solid_capstyle="round")
    ax2.plot([r["step3_increment"]], [yi], marker="o", ms=5, color=c)
ax2.axvline(0.0, color=GRAY, lw=0.9, ls="--")
ax2.axvline(0.01, color=CHARCOAL, lw=0.8, ls=":")
ax2.axvline(0.02, color=CHARCOAL, lw=0.8, ls=":")
ax2.set_yticks(y)
ax2.set_yticklabels(names)
ax2.set_xlabel("Increment in out-of-fold $R^2$ when the marker is\nadded to lineage")
ax2.set_xlim(-0.05, 0.31)
handles = [plt.Line2D([], [], color=CRIMSON, lw=2.2, label="Survives"),
           plt.Line2D([], [], color=PURPLE, lw=2.2, label="Masked by lineage"),
           plt.Line2D([], [], color=AMBER, lw=2.2, label="Inconclusive")]
ax2.legend(handles=handles, loc="lower right", frameon=False, handlelength=1.4)
ax2.text(0.0155, 4.52, "margins", ha="center", va="center", fontsize=7,
         color=CHARCOAL)
ax2.set_title("B", loc="left", fontweight="bold")

for ax in (ax1, ax2):
    ax.spines[["top", "right"]].set_visible(False)

fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_pilot_figure.png", bbox_inches="tight",
            facecolor="white")
print("wrote", f"{OUT}/{STAMP}_pilot_figure.png")
