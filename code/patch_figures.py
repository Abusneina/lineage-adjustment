"""Redraw the figures Adam flagged on 26 Dec. No value changes."""
import json
LOG = []

def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for old, new, note in pairs:
        assert old in s, f"NOT FOUND in {path}: " + " ".join(old.split())[:70]
        s = s.replace(old, new, 1)
        LOG.append((path.split("/")[-1], note))
    open(path, "w", encoding="utf-8").write(s)

# ---------------------------------------------------------------- figure 1, 2
edit("code/12_paper_figures.py", [
 ('''import json
import numpy as np''', '''import json
import os
import numpy as np''', "reads STAMP from the environment"),
 ('''OUT = "/mnt/project-files/protocol_b/newdesign/out"
STAMP = "2026-12-23_2130"''',
  '''OUT = "/mnt/project-files/paperb/build/out"
STAMP = os.environ.get("STAMP", "2026-12-23_2130")''',
  "reads its inputs from this channel's out directory"),

 # Figure 1A and 1B wording
 ('''    ax.text(b.get_x() + b.get_width() / 2, v + 2, str(v), ha="center",
            va="bottom", fontsize=8)
ax.set_ylabel("Drug and target-gene pairs")
ax.set_ylim(0, max(vals) * 1.18)
ax.set_title("A", loc="left", fontweight="bold")
ax.text(0.5, 0.86, f"{int(claimed.sum())} claims with\\nraw support",
        transform=ax.transAxes, ha="center", fontsize=7.5, color=GRAY)''',
  '''    ax.text(b.get_x() + b.get_width() / 2, v + 2, str(v), ha="center",
            va="bottom", fontsize=8)
ax.set_ylabel("Drug and target-gene pairs")
ax.set_ylim(0, max(vals) * 1.18)
ax.set_title("A", loc="left", fontweight="bold")
ax.text(0.5, 0.86, f"{int(claimed.sum())} claims with\\nmarginal support",
        transform=ax.transAxes, ha="center", fontsize=7.5, color=GRAY)''',
  "Figure 1A: raw support becomes marginal support, as in the text"),
 ('''    ax.text(0.04, y[i], f"{att[s]['attrition'] * 100:.0f}% of raw\\nhits lost",
            va="center", ha="left", fontsize=7.2, color=CHARCOAL)''',
  '''    ax.text(0.04, y[i], f"{att[s]['attrition'] * 100:.0f}% of marginal\\nhits lost",
            va="center", ha="left", fontsize=7.2, color=CHARCOAL)''',
  "Figure 1B: raw hits becomes marginal hits"),
 ('''ax.legend(loc="upper left", frameon=False, handlelength=1.2,
          bbox_to_anchor=(0.0, 1.22), ncol=1)
ax.set_ylim(-0.75, 1.55)''',
  '''ax.legend(loc="lower center", frameon=False, handlelength=1.2,
          bbox_to_anchor=(0.60, 0.99), ncol=1, fontsize=6.8)
ax.set_ylim(-0.75, 1.95)''',
  "Figure 1B: the legend moves clear of the panel letter and the axis"),

 # Figure 2 size
 ('''fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.1))

# A and B: per-lineage detail for two masked cases''',
  '''fig, axes = plt.subplots(1, 3, figsize=(7.4, 4.5))

# A and B: per-lineage detail for two masked cases. Every lineage carrying
# at least 15 models is plotted, as the caption states; bars running in the
# claimed direction are colored and the rest are gray.''',
  "Figure 2: taller, to carry every lineage"),
 ('''    st = sorted(c["strata"].items(), key=lambda t: t[1]["spearman"])[:9]
    labs = [k for k, _ in st]
    vals = [v["spearman"] for _, v in st]
    ns = [v["n"] for _, v in st]
    yy = np.arange(len(st))[::-1]
    cols = [CRIMSON if v < 0 else GRAY for v in vals]
    ax.barh(yy, vals, height=0.6, color=cols, alpha=0.85,
            edgecolor=CHARCOAL, linewidth=0.4)
    ax.axvline(0, color=CHARCOAL, lw=0.8)
    ax.axvline(c["rho"], color=PURPLE, lw=1.4, ls="--")
    ax.set_yticks(yy)
    ax.set_yticklabels([f"{l} ({n})" for l, n in zip(labs, ns)], fontsize=7)
    ax.set_xlabel("Spearman, target expression\\nagainst ln IC$_{50}$")
    ax.set_xlim(-0.75, 0.50)
    ax.set_title(letter, loc="left", fontweight="bold")
    ax.text(0.97, 0.04, f"{drug}\\n{gene}", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7.5, color=CHARCOAL,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.text(c["rho"], len(st) - 0.4, "  panel-wide", color=PURPLE,
            fontsize=6.8, va="center")''',
  '''    st = sorted(c["strata"].items(), key=lambda t: t[1]["spearman"])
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
    ax.set_yticklabels([f"{l} ({n})" for l, n in zip(labs, ns)], fontsize=6.4)
    ax.set_xlabel("Spearman, target expression\\nagainst ln IC$_{50}$")
    ax.set_xlim(-0.75, 0.52)
    ax.set_ylim(-0.8, len(st) + 0.4)
    ax.set_title(letter, loc="left", fontweight="bold")
    ax.set_title(f"{drug}, {gene}", loc="right", fontsize=7.2,
                 color=CHARCOAL)
    ax.text(c["rho"], len(st) - 0.3, "  panel-wide", color=PURPLE,
            fontsize=6.8, va="center")''',
  "Figure 2A and 2B: every lineage is plotted and the drug label moves out "
  "of the data, above the panel"),
 ('''ax.set_yticklabels(b["drug"].tolist(), fontsize=7)
ax.set_xlabel("Increment in out-of-fold $R^2$\\nover lineage")
ax.set_xlim(-0.03, 0.22)
ax.set_title("C", loc="left", fontweight="bold")''',
  '''ax.set_yticklabels(b["drug"].tolist(), fontsize=7)
ax.set_xlabel("Increment in out-of-fold $R^2$\\nover lineage")
ax.set_xlim(-0.03, 0.24)
ax.set_ylim(-0.8, len(b) + 1.6)
ax.set_title("C", loc="left", fontweight="bold")
ax.set_title("BCL2 compounds", loc="right", fontsize=7.2, color=CHARCOAL)''',
  "Figure 2C: room above the data for the legend"),
 ('''ax.legend(handles=handles, loc="upper left", frameon=False, handlelength=1.4,
          fontsize=6.8, bbox_to_anchor=(-0.02, 1.02))''',
  '''ax.legend(handles=handles, loc="upper right", frameon=False,
          handlelength=1.4, fontsize=6.6, bbox_to_anchor=(1.02, 1.02),
          labelspacing=0.3)''',
  "Figure 2C: the legend moves off the ABT-737 and navitoclax intervals"),
])

json.dump(LOG, open("/tmp/fig_log_12.json", "w"), indent=1)
print(f"{len(LOG)} edits in 12_paper_figures.py")
