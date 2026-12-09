#!/usr/bin/env python3
"""budget_sweep figure: staging bandwidth (bar chart), two stacked panels.

Top: (a) staging bandw (save); bottom: (b) reverse staging bandw (load).
Single-column width (3.5 in), total height 1.458 in. Bars per group:
DRAM, 1/2/8/16 ch (CXL-only) and one hatched Dual Path bar (= DRAM + 16 ch,
additive). Times (STIX fallback), min font 6, fixed canvas.

LaTeX include (single column):

    \\begin{figure}[t]
      \\centering
      \\includegraphics[width=\\columnwidth]{figs/budget_sweep.pdf}
      \\caption{(a) staging and (b) reverse-staging bandwidth vs.\\
        checkpoint size ($f_\\mathrm{DRAM}=0.65$); the hatched bar is the
        additive Dual Path mode (DRAM + 16 CXL channels).}
      \\label{fig:budget}
    \\end{figure}
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

# ---- v1 palette, cyclic reuse over the six bars -------------------------
PALETTE = [
    "#6BAED6",  # DRAM / Dual Path (blue)
    "#FEE0D2",  # 1 ch         (light peach)
    "#FC9271",  # 2 ch         (coral)
    "#C6DBEF",  # 8 ch         (light blue)
    "#EF3B2C",  # 16 ch        (red)
]


PALETTE = ['#F4B183', '#D9D9D9', '#BDD7EE', '#5B9BD5', '#C6E0B4', '#D9D2E9']
hatches = ['', '', '//', '\\\\\\\\', '---', 'xx'] 

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": [
            "STIXGeneral", "Times New Roman", "Times", "DejaVu Serif"
        ],
        "mathtext.fontset": "stix",
        "font.size": 7,
        "axes.labelsize": 7,
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 6.5,
        "legend.fontsize": 7,
        "axes.linewidth": 0.5,
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "pdf.fonttype": 42,  # embed TrueType; text editable in LaTeX
        "ps.fonttype": 42,
        "hatch.linewidth": 0.39,
    }
)

# ---- measured bandwidth (GB/s), m5out-t6-ch{1,2,8,16} -------------------
SIZES = ["16", "32", "64", "512"]
CHS = ["1 ch", "2 ch", "8 ch", "16 ch"]
LEGEND = ["DRAM", "1ch", "2ch", "8ch", "16ch", "Dual Path"]

SAVE = {
    "DRAM": [55.39, 55.42, 55.43, 55.45],
    "1 ch": [15.76, 15.85, 15.90, 15.95],
    "2 ch": [28.83, 29.16, 29.32, 29.45],
    "8 ch": [29.09, 29.28, 29.38, 29.46],
    "16 ch": [29.09, 29.28, 29.38, 29.46],
}
LOAD = {
    "DRAM": [23.89, 23.89, 23.89, 23.89],
    "1 ch": [15.96, 16.05, 16.09, 16.13],
    "2 ch": [31.58, 31.91, 32.10, 32.25],
    "8 ch": [53.84, 54.64, 55.04, 55.39],
    "16 ch": [53.84, 54.61, 55.03, 55.40],
}


def dual_vals(data):
    """Dual Path = DRAM + 16 ch (additive channel capacity)."""
    return [d + c for d, c in zip(data["DRAM"], data["16 ch"])]


# ---- figure layout: two stacked panels, 3.5 x 1.458 in ------------------
FIG_W = 3.3
FIG_H = 1.60
BAR_W = 0.128

fig, (ax_s, ax_l) = plt.subplots(
    2, 1, figsize=(FIG_W, FIG_H), sharex=True, sharey=True
)
# fig.subplots_adjust(left=0.16, right=0.99, bottom=0.15, top=0.80, hspace=0.55)
fig.subplots_adjust(left=0.10, right=0.99, bottom=0.24, top=0.88, hspace=0.50)

X = np.arange(len(SIZES))


def draw_panel(ax, data):
    bars = (
        [("DRAM", data["DRAM"])]
        + [(ch, data[ch]) for ch in CHS]
        + [("Dual Path", dual_vals(data))]
    )
    for ci, (_, vals) in enumerate(bars):
        x = X - 0.4 + BAR_W * (ci + 0.5)
        hatch = hatches[ci % len(hatches)] or None
        ax.bar(
            x, vals, BAR_W, color=PALETTE[ci % len(PALETTE)],
            hatch=hatch, edgecolor="black", linewidth=0.2, zorder=3,
        )
    ax.set_ylim(0, 95)
    ax.set_yticks([0, 40, 80])
    ax.grid(axis="y", linestyle="--", alpha=0.35, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="y", which="both", length=2)


draw_panel(ax_s, SAVE)
draw_panel(ax_l, LOAD)

# sharex hides the top x labels; bottom panel carries them
ax_l.set_xticks(X)
ax_l.set_xticklabels(SIZES)
# ax_l.set_xlabel("Checkpoint size (MiB)", labelpad=0)
ax_l.text(1.0, -0.48, "Data Size (MiB)", transform=ax_l.transAxes,
          ha="right", va="top", fontsize=6.5)
ax_s.tick_params(labelbottom=False)

# panel titles inside, top-left
ax_s.text(0.33, -0.20, "(a) Staging Bandwidth", transform=ax_s.transAxes,
          fontsize=8.5, va="top")
ax_l.text(0.33, -0.48, "(b) Reverse Bandwidth", transform=ax_l.transAxes,
          fontsize=8.5, va="top")

# one shared y label, rotated, at the left edge
fig.text(0.02, 0.5, "Bandwidth (GB/s)", rotation=90, ha="center",
         va="center", fontsize=8.5)

legend_elems = []
for ci, lab in enumerate(LEGEND):
    hatch = hatches[ci % len(hatches)] or None
    legend_elems.append(
        Patch(facecolor=PALETTE[ci % len(PALETTE)], hatch=hatch,
              edgecolor="black", linewidth=0.2, label=lab)
    )
fig.legend(
    handles=legend_elems, loc="upper center", ncol=len(LEGEND),
    frameon=False, bbox_to_anchor=(0.52, 1.02), handlelength=1.1,
    columnspacing=0.7,
)

# fixed page size: no bbox_inches (layout locked by subplots_adjust)
fig.savefig("figs/budget_sweep.pdf", dpi=300)
fig.savefig("figs/budget_sweep.png", dpi=600)
print("saved figs/budget_sweep.pdf / .png")
