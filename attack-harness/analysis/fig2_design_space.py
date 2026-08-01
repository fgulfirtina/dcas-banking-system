# -*- coding: utf-8 -*-
"""FIG 2 — design space: x=|Omega| (log), y=E[k]_functional. Policy-coloured, as-shipped
highlighted, deadChars>0 marked, shopping-feasibility P=0.5 contours (T_delivery families).
Structural template = fig5_cost.py: dominated points alpha=0.4 + MUTED label; Pareto
(defender-optimal) full opacity + dashed ring + italic label; xerr/yerr errorbars on the
three LIVE-validated E[k] points."""
import csv, math, os
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

PK = {"PREFIX_SUFFIX": "prefix_suffix", "CONTIGUOUS": "contiguous", "ARBITRARY": "arbitrary"}
PM = {"PREFIX_SUFFIX": "o", "CONTIGUOUS": "s", "ARBITRARY": "^"}

# design-space points (aggregate m={2,3,4}): predicted E[k]
pts = []
for r in load("design_space.csv"):
    if r["m"] != "agg":
        continue
    pts.append({"policy": r["policy"], "L": int(r["tswLength"]), "omega": int(r["omega"]),
                "ek": float(r["ekFunctional"]), "dead": int(r["deadChars"])})

# live-validated observed E[k] (collector_M2_OFF) keyed by (policy,L)
obs = {}
for src in ("comparison.csv", "comparison_phase4.csv"):
    for r in load(src):
        if r["cell"] == "collector_M2_OFF":
            obs[(r["policy"], int(r["L"]))] = (float(r["observed"]), float(r["ci_low"]), float(r["ci_high"]))

def dominated(p):  # defender wants HIGH omega AND HIGH E[k]
    return any(q["omega"] > p["omega"] and q["ek"] > p["ek"] for q in pts)

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(72)))

# shopping-feasibility P=0.5 contours: |Omega|* = N/ln2, N=90/T_delivery
for T, lab in [(2.131, "T=2.1 s (measured)"), (0.5, "T=0.5 s"), (0.1, "T=0.1 s (local relay)")]:
    N = math.floor(90.0 / T); omega_star = N / math.log(2)
    ax.axvline(omega_star, ls=(0, (1, 2)), lw=0.9, color=fs.MUTED, zorder=1)
    ax.annotate(f"$P_{{shop}}$=0.5  {lab}", xy=(omega_star, 1.1), xytext=(3, 0),
                textcoords="offset points", fontsize=5.6, color=fs.MUTED, ha="left",
                va="bottom", rotation=90)

for p in pts:
    k = PK[p["policy"]]; dom = dominated(p); al = 0.4 if dom else 1.0
    val = obs.get((p["policy"], p["L"]))
    is_shipped = (p["policy"] == "PREFIX_SUFFIX" and p["L"] == 6)
    if not dom:  # Pareto (defender-optimal) frontier ring
        ax.scatter(p["omega"], p["ek"], s=210, facecolor="none", edgecolor="#999999",
                   linewidth=1.0, linestyle=(0, (2, 1.5)), zorder=2)
    if val:  # live-validated: plot OBSERVED with 95% CI + black ring
        o, lo, hi = val
        ax.errorbar(p["omega"], o, yerr=[[o - lo], [hi - o]], fmt="none",
                    ecolor=fs.COLOR_POLICY[k], elinewidth=1.0, capsize=2.2, capthick=1.0, zorder=4)
        ax.scatter(p["omega"], o, s=80, facecolor=fs.COLOR_POLICY[k], edgecolor=fs.INK,
                   linewidth=1.1, marker=PM[p["policy"]], zorder=6, alpha=al)
        yv = o
    else:  # computed only
        ax.scatter(p["omega"], p["ek"], s=58, facecolor=fs.COLOR_POLICY[k], edgecolor="white",
                   linewidth=0.9, marker=PM[p["policy"]], zorder=5, alpha=al)
        yv = p["ek"]
    if p["dead"] > 0:  # never-queried TSW characters
        ax.scatter(p["omega"], yv, s=95, color=fs.INK, linewidth=1.2, marker="x", zorder=8)
    if is_shipped:
        ax.annotate("as-shipped\n(|Ω|=24, E[k]=3.4)", xy=(p["omega"], yv), xytext=(9, -16),
                    textcoords="offset points", fontsize=6.6, color=fs.COLOR_POLICY[k],
                    fontweight="bold", ha="left")

ax.annotate("defender-optimal\nfrontier", xy=(188, 12.58), xytext=(20, 10),
            textcoords="offset points", fontsize=6.2, color="#777777", style="italic", ha="left")
from matplotlib.lines import Line2D
leg = [Line2D([], [], marker="o", ls="none", color=fs.COLOR_POLICY["prefix_suffix"], ms=5, label="PREFIX_SUFFIX"),
       Line2D([], [], marker="s", ls="none", color=fs.COLOR_POLICY["contiguous"], ms=5, label="CONTIGUOUS"),
       Line2D([], [], marker="^", ls="none", color=fs.COLOR_POLICY["arbitrary"], ms=5, label="ARBITRARY"),
       Line2D([], [], marker="x", ls="none", color=fs.INK, ms=6, label="deadChars > 0"),
       Line2D([], [], marker="o", ls="none", mfc="none", mec=fs.INK, ms=6, label="live-validated E[k] (95% CI)")]
ax.legend(handles=leg, loc="lower right", frameon=False, fontsize=6.2, handletextpad=0.3, labelspacing=0.25)

ax.set_xscale("log")
ax.set_xlabel("Challenge space |Ω|  (→ shopping resistance)")
ax.set_ylabel("E[k] to full TSW support recovery\n(→ secret lifetime)", fontsize=8)
ax.set_xlim(15, 20000); ax.set_ylim(0, 14)
fs.finish_axes(ax, ygrid=True)
fig.savefig(os.path.join(FIG, "fig2_design_space.pdf"))
fig.savefig(os.path.join(FIG, "fig2_design_space.png"), dpi=600)

print("=== FIG 2 drawn values ===")
for p in pts:
    v = obs.get((p["policy"], p["L"]))
    tag = "PARETO" if not dominated(p) else "dom"
    vs = f" obs={v[0]:.2f}[{v[1]:.2f},{v[2]:.2f}]" if v else ""
    print(f"  {p['policy']:<14} L={p['L']:<2} |O|={p['omega']:<6} E[k]_pred={p['ek']:.2f} dead={p['dead']} {tag}{vs}")
for T in (2.131, 0.5, 0.1):
    print(f"  contour T={T}s -> |O|*={math.floor(90/T)/math.log(2):.0f}")
print("saved: fig2_design_space.{pdf,png}")
