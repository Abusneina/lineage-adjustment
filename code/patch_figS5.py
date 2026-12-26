"""Supplementary Figure S5: show every lineage, and clear the labels."""
p = "code/24_posthoc_figure.py"
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "NOT FOUND: " + " ".join(old.split())[:70]
    s = s.replace(old, new, 1)

rep('''    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.1))''',
    '''    fig, axes = plt.subplots(1, 3, figsize=(7.4, 4.5))''')

rep('''        st = sorted(strata.items(), key=lambda t: t[1][1])[:9]''',
    '''        st = sorted(strata.items(), key=lambda t: t[1][1])''')

rep('''        ax.barh(yy, vals, height=0.6, color=cols, alpha=0.85,
                edgecolor=CHARCOAL, linewidth=0.4)''',
    '''        ax.barh(yy, vals, height=0.68, color=cols, alpha=0.85,
                edgecolor=CHARCOAL, linewidth=0.4)''')

rep('''        ax.set_yticklabels([f"{l} ({n})" for l, n in zip(labs, ns)],
                           fontsize=7)
        ax.set_xlabel("Spearman, target expression\\nagainst ln IC$_{50}$")
        ax.set_xlim(-0.75, 0.50)
        ax.set_title(letter, loc="left", fontweight="bold")
        name = "Dacomitinib" if drug == "PF-00299804" else drug
        ax.text(0.97, 0.04, f"{name}\\n{gene}", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=7.5, color=CHARCOAL,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
        ax.text(rho_panel, len(st) - 0.4, "  panel-wide", color=PURPLE,
                fontsize=6.8, va="center")''',
    '''        ax.set_yticklabels([f"{l} ({n})" for l, n in zip(labs, ns)],
                           fontsize=6.4)
        ax.set_xlabel("Spearman, target expression\\nagainst ln IC$_{50}$")
        ax.set_xlim(-0.80, 0.52)
        ax.set_ylim(-0.8, len(st) + 0.4)
        ax.text(-0.02, 1.04, letter, transform=ax.transAxes,
                fontweight="bold", fontsize=10, ha="right", va="bottom")
        name = "Dacomitinib" if drug == "PF-00299804" else drug
        ax.set_title(f"{name}, {gene}", loc="center", fontsize=7.2,
                     color=CHARCOAL, pad=7)
        ax.text(rho_panel, len(st) - 0.3, "  panel-wide", color=PURPLE,
                fontsize=6.8, va="center")''')

# C: one group per compound, with a gap between them and a legend above the
# panel, so no label sits over the data
rep('''    rows = sorted(rows, key=lambda r: r[3])
    yy = np.arange(len(rows))
    for i, (label, color, dropped, inc, lo) in enumerate(rows):
        ax.plot([lo, inc], [i, i], color=color, lw=1.6, solid_capstyle="round")
        ax.plot([inc], [i], "o", color=color, ms=3.0)
    ax.axvline(0, color=CHARCOAL, lw=0.8)
    ax.axvline(ph.ZERO_MARGIN, color=PURPLE, lw=1.0, ls=":")
    ax.set_yticks(yy)
    ax.set_yticklabels([r[2] for r in rows], fontsize=6.2)
    ax.set_xlabel("Increment over lineage\\nwith the lineage dropped")
    ax.set_title("C", loc="left", fontweight="bold")
    ax.set_ylim(-0.9, len(rows) + 2.2)
    for label, color, yfrac in (("Crizotinib, ALK", CRIMSON, 0.99),
                                ("Dacomitinib, ERBB2", AMBER, 0.94)):
        ax.text(0.99, yfrac, label, transform=ax.transAxes, ha="right",
                va="top", fontsize=6.8, color=color)''',
    '''    groups, ticks, labels_y, i = [], [], [], 0
    for label, color in (("Dacomitinib, ERBB2", AMBER),
                         ("Crizotinib, ALK", CRIMSON)):
        block = sorted([r for r in rows if r[0] == label], key=lambda r: r[3])
        for _, c, dropped, inc, lo in block:
            ax.plot([lo, inc], [i, i], color=c, lw=1.6,
                    solid_capstyle="round")
            ax.plot([inc], [i], "o", color=c, ms=3.0)
            ticks.append(i)
            labels_y.append(dropped)
            i += 1
        groups.append(label)
        i += 1.4          # a gap between the two compounds
    ax.axvline(0, color=CHARCOAL, lw=0.8)
    ax.axvline(ph.ZERO_MARGIN, color=PURPLE, lw=1.0, ls=":")
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels_y, fontsize=6.2)
    ax.set_xlabel("Increment over lineage\\nwith the lineage dropped")
    ax.text(-0.02, 1.04, "C", transform=ax.transAxes, fontweight="bold",
            fontsize=10, ha="right", va="bottom")
    ax.set_ylim(-0.9, i + 0.2)
    handles = [plt.Line2D([], [], color=AMBER, lw=1.8,
                          label="Dacomitinib, ERBB2"),
               plt.Line2D([], [], color=CRIMSON, lw=1.8,
                          label="Crizotinib, ALK")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0),
              fontsize=6.6, handlelength=1.2, ncol=1, labelspacing=0.25)''')

open(p, "w", encoding="utf-8").write(s)
print("S5 redrawn")
