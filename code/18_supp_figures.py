#!/usr/bin/env python3
"""Step 18: the four supplementary figures from the hardening analyses."""
import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

OUT = "/mnt/project-files/paperb/build/out"
STAMP = os.environ.get("STAMP", "2026-12-24_1130")

CHARCOAL = "#2E2E34"
CRIMSON = "#B3123C"
AMBER = "#D99E0B"
PURPLE = "#5B4B8A"
GRAY = "#8A8A93"
LIGHT = "#C9C9D1"

plt.rcParams.update({
    "figure.dpi": 300, "savefig.dpi": 300,
    "font.family": "DejaVu Sans", "font.size": 8,
    "axes.edgecolor": CHARCOAL, "axes.labelcolor": CHARCOAL,
    "text.color": CHARCOAL, "xtick.color": CHARCOAL, "ytick.color": CHARCOAL,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.7, "legend.frameon": False,
})

res = json.load(open(f"{OUT}/hardening_results.json"))

# ============================================ S1: cytotoxic benchmark
A = res["A_cytotoxic_benchmark"]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))

ax = axes[0]
drugs = sorted(A["per_drug"], key=lambda d: -A["per_drug"][d]["marginal_hits"])
hits = [A["per_drug"][d]["marginal_hits"] for d in drugs]
surv = [A["per_drug"][d]["surviving"] for d in drugs]
yy = np.arange(len(drugs))
ax.barh(yy, hits, height=0.55, color=LIGHT, edgecolor=CHARCOAL, linewidth=0.5,
        label="Marginal associations")
for i, (hh, ss) in enumerate(zip(hits, surv)):
    if ss:
        ax.plot([ss], [i], marker="D", ms=5.5, color=CRIMSON,
                markeredgecolor=CHARCOAL, markeredgewidth=0.5, zorder=4)
    ax.text(hh + 2, i, f"{ss} of {hh}", va="center", fontsize=7,
            color=CRIMSON if ss else CHARCOAL)
ax.set_yticks(yy)
ax.set_yticklabels(drugs, fontsize=7.5)
ax.set_xlim(0, max(hits) * 1.38)
ax.set_xlabel("Gene-drug pairs")
h_bar = plt.Rectangle((0, 0), 1, 1, facecolor=LIGHT, edgecolor=CHARCOAL,
                      linewidth=0.5)
h_sur = plt.Line2D([], [], marker="D", ms=5.5, color=CRIMSON, ls="none",
                   markeredgecolor=CHARCOAL, markeredgewidth=0.5)
ax.legend([h_bar, h_sur], ["Marginal associations",
                           "Pairs surviving adjustment"],
          loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7, ncol=2,
          handlelength=1.4)
ax.text(-0.13, 1.02, "A", transform=ax.transAxes,
        fontweight="bold", fontsize=10, ha="right", va="bottom")

ax = axes[1]
df = pd.read_parquet(f"{OUT}/hardening_A_cytotoxic_benchmark.parquet")
m = df[df["raw_as_claimed"]]
ax.scatter(m["spearman_raw"], m["increment"], s=9, alpha=0.5, color=PURPLE,
           edgecolors="none")
ax.axhline(0.01, color=CRIMSON, lw=0.9, ls="--")
ax.axhline(0, color=CHARCOAL, lw=0.7)
# The classification is made on the lower bound of the 95 percent interval,
# not on the plotted estimate, so most pairs above the line do not survive.
won = m[m["verdict"] == "survives"]
ax.scatter(won["spearman_raw"], won["increment"], s=26, color=CRIMSON,
           edgecolors=CHARCOAL, linewidths=0.5, zorder=4)
for _, r in won.iterrows():
    ax.annotate(f"{r['gene']}, {r['drug'].lower()}",
                (r["spearman_raw"], r["increment"]),
                textcoords="offset points", xytext=(7, 0), ha="left",
                va="center", fontsize=7.0, color=CRIMSON)
ax.set_xlabel("Marginal Spearman correlation")
ax.set_ylabel("Out-of-fold increment over lineage")
ax.set_xlim(ax.get_xlim()[0] - 0.02, ax.get_xlim()[1] + 0.07)
ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
ax.text(-0.13, 1.02, "B", transform=ax.transAxes,
        fontweight="bold", fontsize=10, ha="right", va="bottom")
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figureS2.png", bbox_inches="tight",
            facecolor="white")
plt.close(fig)
print("S2 written")

# ============================================ S2: PCs against lineage
B = res["B_pc_comparison"]
B2 = res["B2_planted_signal"]
pcb = pd.read_parquet(f"{OUT}/hardening_B_pc_comparison.parquet")
fig, axes = plt.subplots(1, 3, figsize=(7.6, 2.7))

ax = axes[0]
keys = ["lineage", "pc5", "pc10", "pc20"]
names = ["Lineage", "5 PCs", "10 PCs", "20 PCs"]
vals = [B["survivors_still_surviving"][k] for k in keys]
cols = [CRIMSON, PURPLE, PURPLE, PURPLE]
bars = ax.bar(names, vals, color=cols, alpha=0.85, edgecolor=CHARCOAL,
              linewidth=0.5)
ax.axhline(B["survivors_in_scan"], color=CHARCOAL, lw=0.8, ls=":")
ax.text(3.45, B["survivors_in_scan"] * 1.04, f"{B['survivors_in_scan']} in scan",
        fontsize=7.2, va="bottom", ha="right", color=GRAY)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.3, str(v), ha="center",
            fontsize=7.5)
ax.set_ylabel("Survivors retained")
ax.set_ylim(0, B["survivors_in_scan"] * 1.25)
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.text(-0.13, 1.02, "A", transform=ax.transAxes,
        fontweight="bold", fontsize=10, ha="right", va="bottom")

ax = axes[1]
surv = pcb[pcb["scan_verdict"] == "survives"]
data = [(surv[f"increment_pc{k}"] / surv["increment_lineage"]).values
        for k in (5, 10, 20)]
bp = ax.boxplot(data, tick_labels=["5 PCs", "10 PCs", "20 PCs"], widths=0.5,
                patch_artist=True, showfliers=False)
for p in bp["boxes"]:
    p.set_facecolor(LIGHT)
    p.set_edgecolor(CHARCOAL)
    p.set_linewidth(0.6)
for p in bp["medians"]:
    p.set_color(CRIMSON)
    p.set_linewidth(1.3)
ax.axhline(1.0, color=CHARCOAL, lw=0.8, ls="--")
ax.set_ylim(ax.get_ylim()[0], max(1.30, ax.get_ylim()[1]))
ax.set_xlim(0.35, 3.6)
ax.set_ylabel("Increment relative to lineage")
ax.text(-0.13, 1.02, "B", transform=ax.transAxes,
        fontweight="bold", fontsize=10, ha="right", va="bottom")

ax = axes[2]
betas = [float(b) for b in sorted(B2["recovered"], key=float)]
for k, mk in zip(("lineage", "pc5", "pc10", "pc20"), ("o", "s", "^", "D")):
    ys = [B2["recovered"][str(b)][k] for b in betas]
    ax.plot(betas, ys, marker=mk, ms=4,
            color=CRIMSON if k == "lineage" else PURPLE,
            lw=1.1, alpha=1.0 if k == "lineage" else 0.55,
            label={"lineage": "Lineage", "pc5": "5 PCs", "pc10": "10 PCs",
                   "pc20": "20 PCs"}[k])
ax.set_xlabel("Size of planted within-lineage signal")
ax.set_ylabel("Increment recovered")
ax.set_xticks(betas)
ax.legend(loc="upper left", fontsize=7.2)
ax.text(-0.13, 1.02, "C", transform=ax.transAxes,
        fontweight="bold", fontsize=10, ha="right", va="bottom")
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figureS3.png", bbox_inches="tight",
            facecolor="white")
plt.close(fig)
print("S3 written")

# ============================================ S3: jackknife
C = res["C_jackknife"]
C = sorted(C, key=lambda c: -c["stability_share"])
fig, ax = plt.subplots(figsize=(7.2, 0.46 * len(C) + 1.5))
for i, c in enumerate(C):
    incs = [d["increment"] for d in c["drops"]]
    xs = np.array(incs)
    ax.scatter(xs, np.full_like(xs, i, dtype=float), s=18, alpha=0.55,
               color=PURPLE, edgecolors="none", zorder=3)
    worst = min(c["drops"], key=lambda d: d["increment"])
    ax.scatter([worst["increment"]], [i], s=30, color=AMBER,
               edgecolors=CHARCOAL, linewidths=0.5, zorder=4)
    ax.annotate(worst['dropped'], (worst["increment"], i),
                textcoords="offset points", xytext=(0, 9), fontsize=6.9,
                ha="center", va="bottom", color=GRAY)
    ax.scatter([c["full_increment"]], [i], marker="|", s=170, color=CRIMSON,
               linewidths=1.6, zorder=5)
ax.axvline(0, color=CHARCOAL, lw=0.9)
ax.set_yticks(range(len(C)))
NICE = {"PF-00299804": "Dacomitinib"}
ax.set_yticklabels([f"{NICE.get(c['drug'], c['drug'])} / {c['target_gene']}"
                    for c in C], fontsize=7.5)
ax.set_xlabel("Out-of-fold increment over lineage, one lineage excluded")
ax.set_ylim(-0.6, len(C) - 0.4)
h1 = ax.scatter([], [], marker="|", s=170, color=CRIMSON, linewidths=1.6)
h2 = ax.scatter([], [], s=18, color=PURPLE, alpha=0.55, edgecolors="none")
h3 = ax.scatter([], [], s=30, color=AMBER, edgecolors=CHARCOAL,
                linewidths=0.5)
ax.legend([h1, h2, h3], ["All lineages", "One lineage excluded",
                         "Lowest increment, excluded lineage named"],
          loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7, ncol=3)
lo_x = min(min(d["increment"] for d in c["drops"]) for c in C)
hi_x = max(max(d["increment"] for d in c["drops"]) for c in C)
ax.set_xlim(min(0, lo_x) - 0.012, hi_x + 0.006)
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figureS4.png", bbox_inches="tight",
            facecolor="white")
plt.close(fig)
print("S4 written")

# ============================================ S4: receptor status
D = res["D_receptor_status"]
pairs = [p for p in D["pairs"] if "increment_over_receptor_status" in p]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))

ax = axes[0]
all_groups = ["HER2 positive", "ER or PR positive, HER2 negative",
              "Triple negative"]
label_of = {"HER2 positive": "HER2 positive",
            "ER or PR positive, HER2 negative": "ER/PR+, HER2-",
            "Triple negative": "Triple negative"}
groups = [g for g in all_groups
          if any(g in p["per_group"] for p in pairs)]
short = [label_of[g] for g in groups]
w = 0.80 / max(len(pairs), 1)
shades = [CRIMSON, AMBER, PURPLE, GRAY, LIGHT]
for j, p in enumerate(pairs):
    vals = [p["per_group"].get(g, {}).get("spearman", np.nan) for g in groups]
    ax.bar(np.arange(len(groups)) + (j - (len(pairs) - 1) / 2) * w, vals,
           width=w, color=shades[j % len(shades)], alpha=0.85,
           edgecolor=CHARCOAL, linewidth=0.5,
           label={"PF-00299804": "Dacomitinib"}.get(p["drug"], p["drug"]))
ax.axhline(0, color=CHARCOAL, lw=0.8)
ax.set_xticks(range(len(groups)))
ax.set_xticklabels(short, fontsize=7)
ax.set_ylabel("Spearman, ERBB2 against ln IC$_{50}$")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0),
          fontsize=7.0, ncol=3, frameon=False, handlelength=1.1,
          columnspacing=1.2)
ax.set_ylim(min(-0.6, ax.get_ylim()[0]), 0.12)
ax.text(-0.13, 1.20, "A", transform=ax.transAxes,
        fontweight="bold", fontsize=10, ha="right", va="bottom")

ax = axes[1]
nm = [{"PF-00299804": "Dacomitinib"}.get(p["drug"], p["drug"])
      for p in pairs]
inc = [p["increment_over_receptor_status"] for p in pairs]
lo = [p["increment_over_receptor_status"] - p["ci_lo"] for p in pairs]
hi = [p["ci_hi"] - p["increment_over_receptor_status"] for p in pairs]
yy = np.arange(len(nm))
ax.errorbar(inc, yy, xerr=[lo, hi], fmt="o", ms=4.5, color=CRIMSON,
            ecolor=GRAY, elinewidth=0.9, capsize=2.2)
ax.axvline(0, color=CHARCOAL, lw=0.9)
ax.set_yticks(yy)
ax.set_yticklabels(nm, fontsize=7.5)
ax.set_xlabel("Increment of ERBB2 over receptor\nstatus, breast lines only")
ax.text(-0.13, 1.20, "B", transform=ax.transAxes,
        fontweight="bold", fontsize=10, ha="right", va="bottom")
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figureS5.png", bbox_inches="tight",
            facecolor="white")
plt.close(fig)
print("S5 written")
