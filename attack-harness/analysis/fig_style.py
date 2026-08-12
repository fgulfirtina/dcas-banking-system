# -*- coding: utf-8 -*-
"""Single style module for the DCAS figure set (journal template contract, SECTION 0).
RC_PARAMS, mm2in(), finish_axes(), panel_label(), apply() and INK/MUTED/GRID are copied
VERBATIM from the source template (Akademik/code/analysis/fig_style.py) — do not modify.
The IoT palettes are NOT copied (different entities); DCAS palettes are defined below
under the same rule: ONE COLOUR = ONE ENTITY, constant across the whole figure set."""
import matplotlib as mpl

RC_PARAMS = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "axes.labelsize": 9, "axes.titlesize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.direction": "out", "ytick.direction": "out",
    "lines.linewidth": 1.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "ps.fonttype": 42,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "savefig.dpi": 600,
}

INK, MUTED, GRID = "#1a1a1a", "#666666", "#E8E8E8"

# --- DCAS palettes (Okabe-Ito; three non-overlapping groups) ---
COLOR_POLICY = {            # Fig 2 — segment policy
    "prefix_suffix": "#D55E00",   # vermillion — as-shipped, stands out
    "contiguous":    "#E69F00",   # amber
    "arbitrary":     "#009E73",   # green
}
COLOR_ARM = {               # Fig 1, 4 — threat-model arm
    "A1_blind":   "#0072B2",
    "A2_mailbox": "#56B4E9",
    "A3_oracle":  "#CC79A7",
}
# Defense mode is ORDINAL (NONE<M1<M1'<BOTH) -> single hue ramp + distinct markers,
# NOT a categorical hue.
DEFENSE_RAMP = ["#BDBDBD", "#7A9BC4", "#3B6FA8", "#12395F"]   # none -> both
MARKER_DEFENSE = {"none": "o", "m1": "s", "m1p": "^", "both": "D"}

# Fig 7 (and Fig 1) — DEFENCE CONFIGURATION, a third entity class: not a segment policy
# and not a threat-model arm.  Two categories only, so a hue pair rather than a ramp.
# WARNING: "#CC79A7" is also the current value of COLOR_ARM["A3_oracle"].  No drawn figure
# uses COLOR_ARM yet, but Fig 1 is meant to; if it does, that arm must be re-hued or the
# same purple will mean "oracle attacker" there and "no defence" here.
COLOR_DEFENCE = {"none": "#CC79A7", "m1": INK}

# --- drawn text for the CSV / Java enum values ---------------------------------
# The enum names are SHOUTED_SNAKE_CASE; a reader should never have to parse that on
# a figure.  CSV values and code identifiers keep the enum spelling -- only the drawn
# string changes.  Every figure in the set reads its policy text from here.
DISPLAY_NAME = {"PREFIX_SUFFIX": "prefix/suffix",
                "CONTIGUOUS": "contiguous",
                "ARBITRARY": "arbitrary"}

def display_name(key, sentence_case=False):
    """Human-readable name for an enum value; sentence_case=True for legend entries."""
    s = DISPLAY_NAME[key]
    return s[0].upper() + s[1:] if sentence_case else s

def apply():
    mpl.rcParams.update(RC_PARAMS)
    mpl.rcParams.update({"axes.edgecolor": INK, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})

def mm2in(mm): return mm / 25.4

def finish_axes(ax, ygrid=True):
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    if ygrid:
        ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.tick_params(length=3, width=0.8)

def panel_label(ax, letter, x=0.03, y=0.97):
    ax.annotate(f"({letter})", xy=(x, y), xycoords="axes fraction",
                fontsize=8.5, fontweight="bold", va="top", ha="left")
