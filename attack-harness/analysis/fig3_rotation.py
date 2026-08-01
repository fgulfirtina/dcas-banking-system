# -*- coding: utf-8 -*-
"""FIG 3 — M2 rotation: P(recover before rotation) vs r. Corrected model P(K<=r-1)
(solid) with the pre-registered uncorrected P(K<=r) as a faded reference; observations
with 95% CI; out-of-sample points (r=4,7) marked separately."""
import csv, os
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

curve = sorted([(int(r["r"]), float(r["p_uncorrected"]), float(r["p_corrected"])) for r in load("m2_corrected_curve.csv")])
rs = [c[0] for c in curve]; unc = [c[1] for c in curve]; cor = [c[2] for c in curve]

obs = {}  # r -> (obs, lo, hi)
for src in ("comparison.csv", "comparison_phase4.csv"):
    for r in load(src):
        if r["cell"].startswith("collector_M2_ON_r"):
            rr = int(r["cell"].split("_r")[-1])
            obs[rr] = (float(r["observed"]), float(r["ci_low"]), float(r["ci_high"]))
INSAMPLE = {2, 3, 5, 10}; OOS = {4, 7}

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(72)))
ax.plot(rs, unc, ls=(0, (5, 3)), lw=1.2, color=fs.MUTED, zorder=2,
        label="pre-registered  P(K≤r)")
ax.plot(rs, cor, ls="-", lw=1.8, color="#12395F", zorder=3,
        label="corrected  P(K≤r−1)")

for r, (o, lo, hi) in sorted(obs.items()):
    oos = r in OOS
    ax.errorbar(r, o, yerr=[[o - lo], [hi - o]], fmt="*" if oos else "o",
                ms=12 if oos else 5.5, color="#12395F" if oos else fs.INK,
                ecolor=fs.INK, elinewidth=0.9, capsize=2.2, capthick=0.9, zorder=6,
                mfc="#12395F" if oos else fs.INK)

from matplotlib.lines import Line2D
leg = [Line2D([], [], ls=(0, (5, 3)), color=fs.MUTED, label="pre-registered P(K≤r)"),
       Line2D([], [], ls="-", color="#12395F", lw=1.8, label="corrected P(K≤r−1)"),
       Line2D([], [], marker="o", ls="none", color=fs.INK, ms=5.5, label="observed (in-sample), 95% CI"),
       Line2D([], [], marker="*", ls="none", color="#12395F", ms=12, label="observed (out-of-sample r=4,7)")]
ax.legend(handles=leg, loc="lower right", frameon=False, fontsize=6.6, handletextpad=0.3, labelspacing=0.3)

ax.set_xlabel("TSW rotation period r  (successful DCAS uses before rotation)")
ax.set_ylabel("P(attacker recovers TSW before rotation)")
ax.set_xlim(0.7, 11.3); ax.set_ylim(-0.03, 1.03)
ax.set_xticks(range(1, 12))
fs.finish_axes(ax, ygrid=True)
fig.savefig(os.path.join(FIG, "fig3_rotation.pdf"))
fig.savefig(os.path.join(FIG, "fig3_rotation.png"), dpi=600)

print("=== FIG 3 drawn values ===")
for r, u, c in curve: print(f"  r={r:<2} P(K<=r)={u:.3f}  P(K<=r-1)={c:.3f}")
for r, (o, lo, hi) in sorted(obs.items()):
    print(f"  obs r={r:<2} {'OOS' if r in OOS else 'in '} = {o:.3f} [{lo:.3f},{hi:.3f}]")
print("saved: fig3_rotation.{pdf,png}")
