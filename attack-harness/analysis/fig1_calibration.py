# -*- coding: utf-8 -*-
"""FIG 1 — predicted vs observed calibration, all cells. y=x reference (thin, MUTED,
dashed); points INK with 95% CI error bars; the three mismatched M2 cells highlighted
with their CORRECTED predictions as a second (open) series; OOS points (r=4,7) marked."""
import csv, os
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

comp = load("comparison.csv") + load("comparison_phase4.csv")
curve = {int(r["r"]): float(r["p_corrected"]) for r in load("m2_corrected_curve.csv")}

MISS = {"collector_M2_ON_r2": 2, "collector_M2_ON_r3": 3, "collector_M2_ON_r5": 5}
OOS = {"collector_M2_ON_r4": 4, "collector_M2_ON_r7": 7}

main, miss, oos = [], [], []
for r in comp:
    if r.get("predicted", "") in ("", None):
        continue
    pred, obs = float(r["predicted"]), float(r["observed"])
    lo, hi = float(r["ci_low"]), float(r["ci_high"])
    yerr = [[obs - lo], [hi - obs]]
    cell = r["cell"]
    if cell in MISS:
        miss.append((cell, pred, obs, yerr))
    elif cell in OOS:
        oos.append((cell, pred, obs, yerr))
    else:
        main.append((cell, pred, obs, yerr))

VERM = fs.COLOR_POLICY["prefix_suffix"]

def draw(a, ms_main=4.2, ms_x=6.5, ms_star=11, ms_ring=48, small_only=False):
    for cell, pred, obs, yerr in main:
        if small_only and not (pred <= 1.05 and obs <= 1.05):
            continue
        a.errorbar(pred, obs, yerr=yerr, fmt="o", ms=ms_main, color=fs.INK, ecolor=fs.INK,
                   elinewidth=0.9, capsize=2.0, capthick=0.9, zorder=4)
    for cell, pred, obs, yerr in miss:
        corr = curve[MISS[cell]]
        a.annotate("", xy=(corr, obs), xytext=(pred, obs),
                   arrowprops=dict(arrowstyle="->", color=fs.MUTED, lw=0.8, ls=(0, (2, 1.5))), zorder=3)
        a.errorbar(pred, obs, yerr=yerr, fmt="X", ms=ms_x, color=VERM, ecolor=VERM,
                   elinewidth=0.9, capsize=2.0, zorder=6)
        a.scatter(corr, obs, s=ms_ring, facecolor="none", edgecolor=VERM, linewidth=1.3, marker="o", zorder=6)
    for cell, pred, obs, yerr in oos:
        a.errorbar(pred, obs, yerr=yerr, fmt="*", ms=ms_star, color="#12395F", ecolor="#12395F",
                   elinewidth=0.9, capsize=2.0, zorder=7)

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(72)))
lim = 13.5
ax.plot([0, lim], [0, lim], ls=(0, (4, 3)), lw=0.9, color=fs.MUTED, zorder=1)
ax.annotate("y = x", xy=(11.5, 11.9), fontsize=7, color=fs.MUTED, style="italic", rotation=45)
draw(ax)

# zoom inset for the probability-metric cells (0..1), where the M2 shift lives
axin = ax.inset_axes([0.10, 0.40, 0.40, 0.40])
axin.plot([-0.05, 1.05], [-0.05, 1.05], ls=(0, (4, 3)), lw=0.8, color=fs.MUTED, zorder=1)
draw(axin, ms_main=3.0, ms_x=5.0, ms_star=8, ms_ring=26, small_only=True)
axin.set_xlim(-0.06, 1.06); axin.set_ylim(-0.06, 1.06)
axin.set_xticks([0, 0.5, 1]); axin.set_yticks([0, 0.5, 1])
axin.tick_params(labelsize=5.5, length=2, width=0.6)
axin.set_title("zoom: probability metrics", fontsize=6, color=fs.MUTED)
for s in ("top", "right"): axin.spines[s].set_visible(False)
ax.indicate_inset_zoom(axin, edgecolor=fs.MUTED, lw=0.6, alpha=0.5)

# legend proxies
from matplotlib.lines import Line2D
leg = [Line2D([], [], marker="o", ls="none", color=fs.INK, ms=4.2, label="calibrated cell"),
       Line2D([], [], marker="X", ls="none", color=fs.COLOR_POLICY["prefix_suffix"], ms=6.5, label="M2 pre-reg (mismatch)"),
       Line2D([], [], marker="o", ls="none", mfc="none", mec=fs.COLOR_POLICY["prefix_suffix"], ms=6, label="M2 corrected P(K≤r−1)"),
       Line2D([], [], marker="*", ls="none", color="#12395F", ms=11, label="corrected, out-of-sample (r=4,7)")]
ax.legend(handles=leg, loc="lower right", frameon=False, fontsize=6.6, handletextpad=0.3)

ax.set_xlabel("Pre-registered predicted value")
ax.set_ylabel("Observed value (95% CI)")
ax.set_xlim(-0.4, lim); ax.set_ylim(-0.4, lim)
fs.finish_axes(ax, ygrid=True)
fig.savefig(os.path.join(FIG, "fig1_calibration.pdf"))
fig.savefig(os.path.join(FIG, "fig1_calibration.png"), dpi=600)

print("=== FIG 1 drawn values ===")
for cell, pred, obs, yerr in main: print(f"  main   {cell:<26} pred={pred:.4f} obs={obs:.4f}")
for cell, pred, obs, yerr in miss: print(f"  MISS   {cell:<26} preReg={pred:.4f} obs={obs:.4f} corrected={curve[MISS[cell]]:.4f}")
for cell, pred, obs, yerr in oos:  print(f"  OOS    {cell:<26} corrPred={pred:.4f} obs={obs:.4f}")
print("saved: fig1_calibration.{pdf,png}")
