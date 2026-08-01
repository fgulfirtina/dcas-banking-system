# -*- coding: utf-8 -*-
"""FIG 4 — defense comparison (ONE idea): 2x4 bars, A1 (blind) vs A3 (oracle) across
NONE / M1 / M1' / BOTH, with a 0.12 horizontal reference (blind lockout ceiling).
No hatch; analytic columns starred in the x tick labels (caption: '* analytic').
Legend OUTSIDE (top, single row). No in-panel annotation text."""
import csv, os
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import fig_style as fs
fs.apply()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

def obs_cell(cell):
    for r in load("comparison.csv"):
        if r["cell"] == cell:
            return float(r["observed"]), float(r["ci_low"]), float(r["ci_high"])

p = 0.0455; NA3 = 3284; B = 3; LOCK = 3
DEF = ["none", "m1", "m1p", "both"]
XLAB = ["NONE*", "M1*", "M1'", "BOTH"]          # * = A3 value analytic/derived
A1 = 1 - (1 - 1 / 24) ** LOCK                    # blind, lockout-bounded (analytic, all columns)
A3 = {"none": (1 - (1 - p) ** NA3, None, None),  # derived
      "m1":   (1 - (1 - p) ** B, None, None),    # derived
      "m1p":  obs_cell("shopping_m1p"),          # observed (+CI)
      "both": obs_cell("shopping_capped")}       # observed (+CI)

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(72)))
w = 0.38
for i, d in enumerate(DEF):
    ax.bar(i - w / 2, A1, w, color=fs.COLOR_ARM["A1_blind"], edgecolor=fs.INK, linewidth=0.7, zorder=3)
    v, lo, hi = A3[d]
    ax.bar(i + w / 2, v, w, color=fs.COLOR_ARM["A3_oracle"], edgecolor=fs.INK, linewidth=0.7, zorder=3)
    if lo is not None:
        ax.errorbar(i + w / 2, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=fs.INK,
                    elinewidth=0.9, capsize=2.2, zorder=5)

ax.axhline(A1, ls=(0, (1, 2)), lw=0.9, color=fs.MUTED, zorder=1)
ax.set_xticks(range(len(DEF))); ax.set_xticklabels(XLAB)
ax.set_xlabel("Defense mode")
ax.set_ylabel("P(shopping success)")
ax.set_ylim(0, 1.05)
ax.legend(handles=[Patch(fc=fs.COLOR_ARM["A1_blind"], ec=fs.INK, label="A1 blind"),
                   Patch(fc=fs.COLOR_ARM["A3_oracle"], ec=fs.INK, label="A3 oracle")],
          loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2, frameon=False, fontsize=7.5, columnspacing=1.5)
fs.finish_axes(ax, ygrid=True)
fig.savefig(os.path.join(FIG, "fig4_defenses.pdf"))
fig.savefig(os.path.join(FIG, "fig4_defenses.png"), dpi=600)
print("=== FIG 4 drawn values ===  (ref line A1=%.3f)" % A1)
for d, lab in zip(DEF, XLAB):
    v, lo, hi = A3[d]
    ci = f" CI[{lo:.3f},{hi:.3f}]" if lo is not None else " (derived)"
    print(f"  {lab:<6} A1={A1:.3f}  A3={v:.3f}{ci}")
print("saved: fig4_defenses.{pdf,png}")
