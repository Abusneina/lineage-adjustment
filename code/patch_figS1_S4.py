"""Supplementary Figures S1 to S4: readable survivors, a stated survival
rule, and labels clear of the data."""
p = "code/18_supp_figures.py"
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:70]
    s = s.replace(old, new, 1)

rep('''import json
import numpy as np''', '''import json
import os
import numpy as np''')
rep('''OUT = "/mnt/project-files/protocol_b/newdesign/out"
STAMP = "2026-12-24_1130"''',
    '''OUT = "/mnt/project-files/paperb/build/out"
STAMP = os.environ.get("STAMP", "2026-12-24_1130")''')

# ---- S1A: a bar of 0 or 1 cannot be seen against a bar of 112, so the
# survivors are drawn as a marker and named in the row label.
rep('''ax.barh(yy, hits, height=0.55, color=LIGHT, edgecolor=CHARCOAL, linewidth=0.5,
        label="Marginal hits")
ax.barh(yy, surv, height=0.55, color=CRIMSON, edgecolor=CHARCOAL,
        linewidth=0.5, label="Survive adjustment")
for i, (hh, ss) in enumerate(zip(hits, surv)):
    ax.text(hh + 2, i, f"{ss} of {hh}", va="center", fontsize=7,
            color=CHARCOAL)
ax.set_yticks(yy)
ax.set_yticklabels(drugs, fontsize=7.5)
ax.set_xlim(0, max(hits) * 1.35)
ax.set_xlabel("Gene-drug pairs")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0),
          fontsize=7, ncol=2)
ax.text(-0.22, 1.10, "A", transform=ax.transAxes, fontweight="bold",
        fontsize=10)''',
    '''ax.barh(yy, hits, height=0.55, color=LIGHT, edgecolor=CHARCOAL, linewidth=0.5,
        label="Marginal hits")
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
ax.legend([h_bar, h_sur], ["Marginal hits",
                           "Pairs surviving adjustment"],
          loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7, ncol=2,
          handlelength=1.4)
ax.set_title("A", loc="left", fontweight="bold", pad=18)''')

# ---- S1B: the threshold label covered points, and the line is the margin,
# not the rule. The rule is on the lower bound, so the two pairs that meet it
# are named.
rep('''ax = axes[1]
df = pd.read_parquet(f"{OUT}/hardening_A_cytotoxic_benchmark.parquet")
m = df[df["raw_as_claimed"]]
ax.scatter(m["spearman_raw"], m["increment"], s=9, alpha=0.5, color=PURPLE,
           edgecolors="none")
ax.axhline(0.01, color=CRIMSON, lw=0.9, ls="--")
ax.text(ax.get_xlim()[0], 0.013, "survival threshold", fontsize=6.8,
        color=CRIMSON, va="bottom")
ax.axhline(0, color=CHARCOAL, lw=0.7)
ax.set_xlabel("Marginal Spearman correlation")
ax.set_ylabel("Out-of-fold increment over lineage")
ax.text(-0.17, 1.10, "B", transform=ax.transAxes, fontweight="bold",
        fontsize=10)''',
    '''ax = axes[1]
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
                va="center", fontsize=6.3, color=CRIMSON)
ax.set_xlabel("Marginal Spearman correlation")
ax.set_ylabel("Out-of-fold increment over lineage")
ax.set_xlim(ax.get_xlim()[0], ax.get_xlim()[1] + 0.07)
ax.text(ax.get_xlim()[1], 0.0115, "zero margin, 0.01  ", fontsize=6.4,
        color=CRIMSON, va="bottom", ha="right")
ax.set_title("B", loc="left", fontweight="bold", pad=18)''')

rep('''fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7))

ax = axes[0]
drugs = sorted''',
    '''fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))

ax = axes[0]
drugs = sorted''')

# ---- S2B: the "no shrinkage" label crossed the boxes
rep('''ax.axhline(1.0, color=CHARCOAL, lw=0.8, ls="--")
ax.text(0.55, 1.03, "no shrinkage", fontsize=6.8, color=GRAY)''',
    '''ax.axhline(1.0, color=CHARCOAL, lw=0.8, ls="--")
ax.set_ylim(ax.get_ylim()[0], max(1.18, ax.get_ylim()[1]))
ax.text(3.45, 1.02, "no shrinkage", fontsize=6.8, color=GRAY, ha="right",
        va="bottom")''')

# S2 and S4 panel letters, set the same way as every other panel
for old, new in [
    ('''ax.text(0.02, 1.04, "A", transform=ax.transAxes, fontweight="bold",
        fontsize=10)

ax = axes[1]
surv = pcb''',
     '''ax.set_title("A", loc="left", fontweight="bold")

ax = axes[1]
surv = pcb'''),
    ('''ax.text(0.02, 1.04, "B", transform=ax.transAxes, fontweight="bold",
        fontsize=10)

ax = axes[2]
betas''',
     '''ax.set_title("B", loc="left", fontweight="bold")

ax = axes[2]
betas'''),
    ('''ax.text(0.02, 1.04, "C", transform=ax.transAxes, fontweight="bold",
        fontsize=10)
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figureS2.png"''',
     '''ax.set_title("C", loc="left", fontweight="bold")
fig.tight_layout()
fig.savefig(f"{OUT}/{STAMP}_figureS2.png"'''),
    ('''ax.text(-0.18, 1.12, "A", transform=ax.transAxes, fontweight="bold",
        fontsize=10)''',
     '''ax.set_title("A", loc="left", fontweight="bold", pad=18)'''),
    ('''ax.set_xlabel("Increment of ERBB2 over receptor status, breast lines only")
ax.text(0.02, 1.04, "B", transform=ax.transAxes, fontweight="bold",
        fontsize=10)''',
     '''ax.set_xlabel("Increment of ERBB2 over receptor\\nstatus, breast lines only")
ax.set_title("B", loc="left", fontweight="bold", pad=18)'''),
]:
    rep(old, new)

# ---- S3: the "drop X" labels crossed the marks; the worst point is the
# leftmost of its row, so the label goes to its left
rep('''    ax.annotate(f"drop {worst['dropped']}", (worst["increment"], i),
                textcoords="offset points", xytext=(-6, 8), fontsize=6.3,
                ha="right", color=GRAY)''',
    '''    ax.annotate(f"drop {worst['dropped']}", (worst["increment"], i),
                textcoords="offset points", xytext=(-7, 0), fontsize=6.3,
                ha="right", va="center", color=GRAY)''')
rep('''ax.set_xlim(min(0, lo_x) - 0.012, hi_x + 0.006)''',
    '''ax.set_xlim(min(0, lo_x) - 0.052, hi_x + 0.006)''')

open(p, "w", encoding="utf-8").write(s)
print("S1 to S4 redrawn")
