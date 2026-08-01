# -*- coding: utf-8 -*-
"""FIG 3 — M2 rotation (ONE idea): corrected model P(K<=r-1) with observations + 95% CI;
OOS points (r=4,7) as a separate marker; legend OUTSIDE. The pre-registered (wrong) curve
is NOT drawn here -- it lives in Table 2 / model_corrections.md."""
import csv, os
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import fig_style as fs
fs.apply()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

curve = sorted([(int(r["r"]), float(r["p_corrected"])) for r in load("m2_corrected_curve.csv")])
rs = [c[0] for c in curve]; cor = [c[1] for c in curve]
obs = {}
for src in ("comparison.csv", "comparison_phase4.csv"):
    for r in load(src):
        if r["cell"].startswith("collector_M2_ON_r"):
            obs[int(r["cell"].split("_r")[-1])] = (float(r["observed"]), float(r["ci_low"]), float(r["ci_high"]))
OOS = {4, 7}

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(72)))
ax.plot(rs, cor, ls="-", lw=1.8, color="#12395F", zorder=2)
for r, (o, lo, hi) in sorted(obs.items()):
    oos = r in OOS
    ax.errorbar(r, o, yerr=[[o - lo], [hi - o]], fmt="*" if oos else "o", ms=13 if oos else 5.5,
                color="#12395F" if oos else fs.INK, ecolor=fs.INK, elinewidth=0.9, capsize=2.2,
                capthick=0.9, zorder=5)

ax.set_xlabel("TSW rotation period r")
ax.set_ylabel("P(recover TSW before rotation)")
ax.set_xlim(0.7, 11.3); ax.set_ylim(-0.03, 1.03)
ax.set_xticks(range(1, 12))
fs.finish_axes(ax, ygrid=True)
leg = [Line2D([], [], ls="-", color="#12395F", lw=1.8, label="corrected model P(K≤r−1)"),
       Line2D([], [], marker="o", ls="none", color=fs.INK, ms=5.5, label="observed (in-sample), 95% CI"),
       Line2D([], [], marker="*", ls="none", color="#12395F", ms=13, label="observed (out-of-sample, r=4,7)")]
ax.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=1,
          frameon=False, fontsize=7, handletextpad=0.4)
fig.savefig(os.path.join(FIG, "fig3_rotation.pdf"))
fig.savefig(os.path.join(FIG, "fig3_rotation.png"), dpi=600)
print("=== FIG 3 drawn values ===")
for r, (o, lo, hi) in sorted(obs.items()): print(f"  r={r:<2} obs={o:.3f} [{lo:.3f},{hi:.3f}] {'OOS' if r in OOS else ''}")
print("saved: fig3_rotation.{pdf,png}")
