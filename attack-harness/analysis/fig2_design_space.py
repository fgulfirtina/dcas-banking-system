# -*- coding: utf-8 -*-
"""FIG 2 — design space (ONE idea): |Omega| (log) vs E[k]. Three policy colours+markers,
as-shipped highlighted with a leader-lined label, dominated region faint grey fill,
legend OUTSIDE the panel. No contours / rings / deadChars / rotated text (-> Table 2)."""
import csv, os
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.lines import Line2D
import fig_style as fs
fs.apply()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

PK = {"PREFIX_SUFFIX": "prefix_suffix", "CONTIGUOUS": "contiguous", "ARBITRARY": "arbitrary"}
PM = {"PREFIX_SUFFIX": "o", "CONTIGUOUS": "s", "ARBITRARY": "^"}
pts = [{"policy": r["policy"], "L": int(r["tswLength"]), "omega": int(r["omega"]), "ek": float(r["ekFunctional"])}
       for r in load("design_space.csv") if r["m"] == "agg"]

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(72)))
# dominated region (below the two-point defender-frontier staircase: CONT L10, ARB L10)
poly = [(15, 0), (15, 12.58), (188, 12.58), (188, 8.94), (12450, 8.94), (12450, 0)]
ax.add_patch(Polygon(poly, closed=True, facecolor="#000000", alpha=0.08, edgecolor="none", zorder=0))

for p in pts:
    k = PK[p["policy"]]; shipped = (p["policy"] == "PREFIX_SUFFIX" and p["L"] == 6)
    ax.scatter(p["omega"], p["ek"], s=120 if shipped else 55, color=fs.COLOR_POLICY[k],
               marker=PM[p["policy"]], edgecolor=fs.INK if shipped else "white",
               linewidth=1.2 if shipped else 0.8, zorder=5)

# as-shipped: the only in-panel label, with a leader line
sh = next(p for p in pts if p["policy"] == "PREFIX_SUFFIX" and p["L"] == 6)
ax.annotate("as-shipped  |Ω|=24, E[k]=3.5", xy=(sh["omega"], sh["ek"]), xytext=(70, 2.0),
            textcoords="data", fontsize=6.8, color=fs.COLOR_POLICY["prefix_suffix"], va="center",
            arrowprops=dict(arrowstyle="-", lw=0.8, color=fs.INK))

ax.set_xscale("log")
ax.set_xlabel("Challenge space |Ω|")
ax.set_ylabel("E[k] to full TSW recovery (sessions)")
ax.set_xlim(15, 20000); ax.set_ylim(0, 14)
fs.finish_axes(ax, ygrid=True)

leg = [Line2D([], [], marker=PM["PREFIX_SUFFIX"], ls="none", color=fs.COLOR_POLICY["prefix_suffix"], ms=6, label="PREFIX_SUFFIX"),
       Line2D([], [], marker=PM["CONTIGUOUS"], ls="none", color=fs.COLOR_POLICY["contiguous"], ms=6, label="CONTIGUOUS"),
       Line2D([], [], marker=PM["ARBITRARY"], ls="none", color=fs.COLOR_POLICY["arbitrary"], ms=6, label="ARBITRARY")]
ax.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, 1.14), ncol=3,
          frameon=False, fontsize=7.5, handletextpad=0.3, columnspacing=1.2)
fig.savefig(os.path.join(FIG, "fig2_design_space.pdf"))
fig.savefig(os.path.join(FIG, "fig2_design_space.png"), dpi=600)
print("=== FIG 2 drawn values ===")
for p in pts: print(f"  {p['policy']:<14} L={p['L']:<2} |O|={p['omega']:<6} E[k]={p['ek']:.2f}")
print("saved: fig2_design_space.{pdf,png}")
