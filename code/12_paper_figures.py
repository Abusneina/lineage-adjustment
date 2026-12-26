#!/usr/bin/env python3
"""Figures for the lineage-adjustment method paper."""
import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "/mnt/project-files/paperb/build/out"
STAMP = os.environ.get("STAMP", "2026-12-23_2130")

CHARCOAL = "#2E2E34"
CRIMSON = "#B3123C"
AMBER = "#D99E0B"
PURPLE = "#5B4B8A"
GRAY = "#8A8A93"
LIGHT = "#C9C9D1"

NICE = {"PF-00299804": "Dacomitinib"}
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5, "axes.labelsize": 8.5, "axes.titlesize": 9,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.edgecolor": CHARCOAL, "axes.labelcolor": CHARCOAL,
    "text.color": CHARCOAL, "xtick.color": CHARCOAL, "ytick.color": CHARCOAL,
    "figure.dpi": 300, "savefig.dpi": 300,
})

scan = pd.read_parquet(f"{OUT}/biomarker_scan_drug_target.parquet")
att = json.load(open(f"{OUT}/attrition_decomposition.json"))
cal = pd.read_parquet(f"{OUT}/attrition_power_calibration.parquet")
stab = json.load(open(f"{OUT}/verdict_seed_stability.json"))
hard = json.load(open(f"{OUT}/masked_class_hardening.json"))

# ===================== Figure 1 =====================
fig, axes = plt.subplots(1, 3, figsize=(8.2, 2.9))

# A: verdicts among claims with raw support
ax = axes[0]
claimed = (scan["p_raw"] < 0.01) & (scan["spearman_raw"] < 0)
sub = scan[claimed]["verdict"].value_counts()
order = ["lineage_explained", "inconclusive", "survives"]
labels = ["Lineage\nexplained", "Inconclusive", "Survives"]
vals = [int(sub.get(k, 0)) for k in order]
colors = [CRIMSON, AMBER, PURPLE]
bars = ax.bar(labels, vals, color=colors, alpha=0.85, edgecolor=CHARCOAL,
              linewidth=0.5)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, str(v), ha="center",
            va="bottom", fontsize=8)
ax.tick_params(axis="x", labelsize=6.8)
ax.set_ylabel("Drug and target-gene pairs")
ax.set_ylim(0, max(vals) * 1.32)
ax.text(-0.11, 1.02, "A", transform=ax.transAxes, fontweight="bold",
        fontsize=10, ha="right", va="bottom")
ax.text(0.98, 0.98, f"{int(claimed.sum())} claims with\nmarginal support",
        transform=ax.transAxes, ha="right", va="top", fontsize=7.5,
        color=GRAY)

# B: attrition decomposition
ax = axes[1]
scr = ["A_paralog", "C_genotype"]
names = ["Paralog\nbuffering", "Driver\ngenotype"]
shrink = [att[s]["median_log_effect_ratio"] for s in scr]
se = [att[s]["median_log_se_ratio"] for s in scr]
y = np.arange(len(scr)) * 1.0
ax.barh(y + 0.20, shrink, height=0.34, color=CRIMSON, alpha=0.85,
        edgecolor=CHARCOAL, linewidth=0.5, label="Effect shrinkage")
ax.barh(y - 0.20, se, height=0.34, color=AMBER, alpha=0.85,
        edgecolor=CHARCOAL, linewidth=0.5, label="Standard-error change")
for i, s in enumerate(scr):
    ax.text(0.05, y[i],
            f"{att[s]['attrition'] * 100:.0f}% of marginal\nassociations lost",
            va="center", ha="left", fontsize=7.2, color=CHARCOAL)
ax.axvline(0, color=CHARCOAL, lw=0.8)
ax.set_yticks(y)
ax.set_yticklabels(names)
ax.set_xlim(-0.60, 0.52)
ax.set_xlabel("Median change in log |t|\nafter lineage adjustment")
ax.legend(loc="lower center", frameon=False, handlelength=1.2,
          bbox_to_anchor=(0.58, 1.00), ncol=1, fontsize=6.8)
ax.set_ylim(-0.70, 2.00)
ax.text(-0.11, 1.02, "B", transform=ax.transAxes, fontweight="bold",
        fontsize=10, ha="right", va="bottom")

# C: power calibration
ax = axes[2]
g = cal.groupby("planted_effect")[["power_raw", "power_adjusted"]].mean()
ax.plot(g.index, g["power_raw"], marker="o", ms=4, color=CHARCOAL,
        label="Unadjusted test")
ax.plot(g.index, g["power_adjusted"], marker="s", ms=4, color=PURPLE,
        ls="--", label="Lineage-adjusted test")
ax.set_xlabel("Planted effect, unconfounded\nby construction")
ax.set_ylabel("Power at $p$ < 0.05")
ax.set_ylim(0.45, 1.04)
ax.legend(loc="lower right", frameon=False, handlelength=1.6)
ax.text(-0.11, 1.02, "C", transform=ax.transAxes, fontweight="bold",
        fontsize=10, ha="right", va="bottom")

for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figure1.png", bbox_inches="tight", facecolor="white")
print("wrote figure1")

# ===================== Figure 2 =====================
fig, axes = plt.subplots(1, 3, figsize=(7.4, 4.5))

# A and B: per-lineage detail for two masked cases. Every lineage carrying
# at least 15 models is plotted, as the caption states; bars running in the
# claimed direction are colored and the rest are gray.
cases = {c["drug"]: c for c in hard["masked_cases"]}
pick = [("Afatinib", "ERBB2", axes[0], "A"),
        ("CP724714", "ERBB2", axes[1], "B")]
for drug, gene, ax, letter in pick:
    c = cases.get(drug)
    if c is None:
        continue
    st = sorted(c["strata"].items(), key=lambda t: t[1]["spearman"])
    labs = [k for k, _ in st]
    vals = [v["spearman"] for _, v in st]
    ns = [v["n"] for _, v in st]
    yy = np.arange(len(st))[::-1]
    cols = [CRIMSON if v < 0 else GRAY for v in vals]
    ax.barh(yy, vals, height=0.68, color=cols, alpha=0.85,
            edgecolor=CHARCOAL, linewidth=0.4)
    ax.axvline(0, color=CHARCOAL, lw=0.8)
    ax.axvline(c["rho"], color=PURPLE, lw=1.4, ls="--")
    ax.set_yticks(yy)
    ax.set_yticklabels([f"{l} ({n})" for l, n in zip(labs, ns)], fontsize=7.2)
    ax.set_xlabel(f"Spearman, {gene} against\nln IC$_{{50}}$")
    ax.set_xlim(-0.75, 0.62)
    ax.set_xticks([-0.5, 0, 0.5])
    ax.set_xticklabels(["-0.5", "0", "0.5"])
    ax.set_ylim(-0.8, len(st) + 0.4)
    ax.text(-0.13, 1.02, letter, transform=ax.transAxes, fontweight="bold",
            fontsize=10, ha="right", va="bottom")
    ax.text(c["rho"], len(st) - 0.3, "  panel-wide", color=PURPLE,
            fontsize=6.8, va="center")

# C: BCL2 control
ax = axes[2]
b = pd.DataFrame(hard["bcl2_control"]).sort_values("increment")
cmap = {"survives": PURPLE, "lineage_explained": CRIMSON,
        "no_association": GRAY}
yy = np.arange(len(b))
for i, (_, r) in enumerate(b.iterrows()):
    c = cmap.get(r["verdict"], GRAY)
    ax.plot([r["ci_lo"], r["ci_hi"]], [i, i], color=c, lw=2.0,
            solid_capstyle="round")
    ax.plot([r["increment"]], [i], marker="o", ms=4.5, color=c)
ax.axvline(0, color=CHARCOAL, lw=0.8, ls="--")
ax.set_yticks(yy)
ax.set_yticklabels([{"ABT737": "ABT-737", "TW 37": "TW-37", "Obatoclax Mesylate": "Obatoclax"}.get(d, d)
                    for d in b["drug"]], fontsize=7.2)
ax.set_xlabel("Increment in out-of-fold\n$R^2$ over lineage")
ax.set_xlim(-0.07, 0.24)
ax.set_xticks([0, 0.2])
ax.set_xticklabels(["0", "0.2"])
ax.set_ylim(-0.7, len(b) - 0.3)
ax.text(-0.13, 1.02, "C", transform=ax.transAxes, fontweight="bold",
        fontsize=10, ha="right", va="bottom")
# The three classes are named in the caption, so that no legend sits over
# an interval.

for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figure2.png", bbox_inches="tight", facecolor="white")
print("wrote figure2")
