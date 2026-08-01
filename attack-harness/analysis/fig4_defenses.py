# -*- coding: utf-8 -*-
"""FIG 4 — defense comparison: P(shopping success) for NONE / M1 / M1' / BOTH, blind (A1)
and oracle (A3) arms side by side. The A3 visibility advantage (A3/NONE ~ 1.0) collapses
to the blind baseline under M1 (A3/M1 = A1/NONE = 0.120), and M1' alone does NOT help
(A3/M1' ~ 1.0). Observed cells carry 95% CI; analytic/derived cells are hatched."""
import csv, math, os
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

def wilson_from(o, n):
    p = o; z = 1.96; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)

# observed A3 cells
comp = load("comparison.csv")
def obs_cell(cell):
    for r in comp:
        if r["cell"] == cell:
            return float(r["observed"]), float(r["ci_low"]), float(r["ci_high"])
    return None

p = 0.0455  # measured per-sample match rate (|O|=24)
NA3 = 3284; B = 3; LOCK = 3
DEF = ["none", "m1", "m1p", "both"]; DEFLAB = ["NONE", "M1", "M1'", "BOTH"]
# (value, lo, hi, kind)  kind: 'obs' | 'derived'
A3 = {
    "none": (1 - (1 - p) ** NA3, None, None, "derived"),
    "m1":   (1 - (1 - p) ** B, None, None, "derived"),
    "m1p":  (*obs_cell("shopping_m1p"), "obs"),
    "both": (*obs_cell("shopping_capped"), "obs"),
}
A1val = 1 - (1 - 1 / 24) ** LOCK  # blind, lockout-bounded, defense-independent
A1 = {d: (A1val, None, None, "derived") for d in DEF}

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(72)))
x = range(len(DEF)); w = 0.36
for i, d in enumerate(DEF):
    for series, data, off, col in [("A1", A1, -w / 2, fs.COLOR_ARM["A1_blind"]),
                                   ("A3", A3, +w / 2, fs.COLOR_ARM["A3_oracle"])]:
        v, lo, hi, kind = data[d]
        bar = ax.bar(i + off, v, w, color=col, edgecolor=fs.INK, linewidth=0.7,
                     hatch="///" if kind == "derived" else None,
                     alpha=0.95 if kind == "obs" else 0.75, zorder=3)
        if kind == "obs" and lo is not None:
            ax.errorbar(i + off, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=fs.INK,
                        elinewidth=0.9, capsize=2.2, zorder=5)

# contrast annotation: A3/M1 == A1/NONE == 0.120
ax.axhline(A1val, ls=(0, (1, 2)), lw=0.8, color=fs.MUTED, zorder=1)
ax.annotate("blind lockout ceiling = 0.12\n(M1 pulls A3 down to here)", xy=(2.6, A1val),
            xytext=(0, 20), textcoords="offset points", fontsize=6.2, color=fs.MUTED, ha="center")

ax.set_xticks(list(x)); ax.set_xticklabels(DEFLAB)
ax.set_xlabel("Defense mode  (issuance-side)")
ax.set_ylabel("P(shopping success)")
ax.set_ylim(0, 1.08)
from matplotlib.patches import Patch
leg = [Patch(fc=fs.COLOR_ARM["A1_blind"], ec=fs.INK, label="A1 blind"),
       Patch(fc=fs.COLOR_ARM["A3_oracle"], ec=fs.INK, label="A3 oracle"),
       Patch(fc="white", ec=fs.INK, hatch="///", label="analytic / derived")]
ax.legend(handles=leg, loc="upper center", frameon=False, fontsize=6.6, ncol=3, handletextpad=0.3, columnspacing=0.9)
fs.finish_axes(ax, ygrid=True)
fig.savefig(os.path.join(FIG, "fig4_defenses.pdf"))
fig.savefig(os.path.join(FIG, "fig4_defenses.png"), dpi=600)

print("=== FIG 4 drawn values ===")
for d, lab in zip(DEF, DEFLAB):
    a1 = A1[d]; a3 = A3[d]
    print(f"  {lab:<5} A1={a1[0]:.3f}({a1[3]})  A3={a3[0]:.3f}({a3[3]})" +
          (f" CI[{a3[1]:.3f},{a3[2]:.3f}]" if a3[1] is not None else ""))
print("saved: fig4_defenses.{pdf,png}")
