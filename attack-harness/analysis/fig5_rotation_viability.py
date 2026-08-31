# -*- coding: utf-8 -*-
"""FIG 5 — rotation viability vs segment policy.  ONE sentence to prove:

  "TSW rotation is not an independent defence: its viability depends on the segment
   policy.  In the as-shipped configuration only r = 2 protects, which is unusable.
   Once the segment policy is widened, rotation becomes effective at practical periods."

Model.  P(recover before rotation) = P(K <= r-1), K = observed sessions until the attacker
has seen every TSW support position.  K is drawn with the project's OWN leakage analyzer
(analysis/make_predictions_phase4.py: select / support_size / sim_K), same seed and same
100k trials that produced preregistration/predictions_phase4.csv -- this script imports those
functions rather than restating the model, and asserts on load that they still reproduce
the recorded E[k] values in design_space.csv and the recorded curve in
m2_corrected_curve.csv.  The per-r values are written to results/m2_viability.csv.

r is a rotation period and therefore integer-valued, so P(K <= r-1) is a DISCRETE CDF.
The drawn lines are monotone (PCHIP) interpolations through the integer values -- a guide
to the eye that cannot overshoot them.

EPISTEMIC STATUS IS DRAWN, NOT ASSUMED.  The three curves are not the same kind of
object and the panel used to hide that: all three were solid, and the only configuration
with any measurement behind it was indistinguishable from the two that were never run.
The `measured` column of results/m2_viability.csv is the record of which is which -- it
is "yes" for PREFIX_SUFFIX L=6 and "no" for the other two -- and this script now READS
that column back after writing it and encodes it:

  SOLID line  + observation points  = the configuration that was measured
  DASHED line, no points            = a model of a configuration that was never run

The six observations (r = 2,3,4,5,7,10, each n = 500, from table2_calibration.csv) are
drawn ON the measured curve with their 95 % Wilson intervals.  A previous round left
them out on the grounds that every residual is <= 0.038 and the marks "only thickened
the curve".  That argument is about ink and the objection is about evidence: a reader
cannot tell a measured curve from an unmeasured one unless the measurements are on the
panel.  Error bars are drawn BEHIND the markers (capsize 2, white marker edge) so the
points read as points and the intervals do not smear them.
"""
import csv, os, statistics
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import PchipInterpolator
import fig_style as fs
fs.apply()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
RES = os.path.join(ROOT, "results")

# --- the project's existing leakage analyzer, imported, not re-implemented ------------
_ANALYZER = os.path.join(ROOT, "analysis", "make_predictions_phase4.py")
_src = open(_ANALYZER).read().split("ms = [2, 3, 4]")[0]      # definitions only
_g = {"__file__": _ANALYZER}; exec(_src, _g)
sim_K, support_size = _g["sim_K"], _g["support_size"]

MS, R_MAX = [2, 3, 4], 20
CONFIGS = [("PREFIX_SUFFIX", 6, "prefix/suffix L = 6", None, 1.6),
           ("ARBITRARY", 10, "arbitrary L = 10", None, 1.1),
           ("CONTIGUOUS", 10, "contiguous L = 10", None, 1.1)]

EK = {(r["policy"], r["tswLength"]): float(r["ekFunctional"])
      for r in csv.DictReader(open(os.path.join(RES, "design_space.csv"))) if r["m"] == "agg"}

K, P = {}, {}
for pol, L, *_ in CONFIGS:
    ks = sim_K(pol, MS, L, seed=0)
    K[(pol, L)] = ks
    P[(pol, L)] = {r: sum(1 for k in ks if k <= r - 1) / len(ks) for r in range(1, R_MAX + 1)}
    assert abs(statistics.fmean(ks) - EK[(pol, str(L))]) < 0.05, (pol, L)   # matches design_space
for row in csv.DictReader(open(os.path.join(RES, "m2_corrected_curve.csv"))):
    r = int(row["r"])                                    # matches the recorded PS curve
    assert abs(P[("PREFIX_SUFFIX", 6)][r] - float(row["p_corrected"])) < 0.005, r

with open(os.path.join(RES, "m2_viability.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["policy", "tswLength", "r", "p_recover_before_rotation", "E_K",
                "mc_trials", "seed", "measured"])
    for pol, L, *_ in CONFIGS:
        for r in range(1, R_MAX + 1):
            w.writerow([pol, L, r, round(P[(pol, L)][r], 5),
                        round(statistics.fmean(K[(pol, L)]), 4), len(K[(pol, L)]), 0,
                        "yes" if pol == "PREFIX_SUFFIX" else "no"])

# Which configuration is MEASURED is read back out of the file just written, so the panel
# and the CSV cannot drift apart: results/m2_viability.csv carries a `measured` column.
MEASURED = {(r["policy"], int(r["tswLength"])): r["measured"].strip().lower() == "yes"
            for r in csv.DictReader(open(os.path.join(RES, "m2_viability.csv")))}
assert sum(1 for (pol, L, *_ ) in CONFIGS if MEASURED[(pol, L)]) == 1, MEASURED

OBS = sorted((int(c["r"]), float(c["observed"]), float(c["ci_low"]), float(c["ci_high"]))
             for c in csv.DictReader(open(os.path.join(RES, "table2_calibration.csv")))
             if c["cell"].startswith("collector_M2_ON_"))

X0, X1, THRESH = 1.6, 12.4, 0.10
fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(66)), layout="constrained")
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01)

ax.axhline(THRESH, color="#C4C4C4", lw=0.7, zorder=1)
ax.text(X1 + 0.25, THRESH, "10% risk threshold", fontsize=6.0, color=fs.MUTED,
        ha="left", va="center", clip_on=False, zorder=7)

xs = np.linspace(1, X1, 500)
MEASURED_COL = None
for pol, L, lab1, lab2, lw in CONFIGS:
    col = fs.COLOR_POLICY[{"PREFIX_SUFFIX": "prefix_suffix", "ARBITRARY": "arbitrary",
                           "CONTIGUOUS": "contiguous"}[pol]]
    is_meas = MEASURED[(pol, L)]
    if is_meas:
        MEASURED_COL = col
    rr = np.arange(1, R_MAX + 1, dtype=float)
    f = PchipInterpolator(rr, np.array([P[(pol, L)][int(r)] for r in rr]))
    # SOLID = the configuration that was MEASURED; DASHED = a model of a
    # configuration that was never run.  The `measured` column of m2_viability.csv,
    # read back above, is the source -- the panel cannot drift from the CSV.
    ax.plot(xs, f(xs), color=col, lw=lw, zorder=3,
            linestyle="-" if is_meas else (0, (4.0, 2.2)))
    txt = lab1 if lab2 is None else lab1 + "\n" + lab2
    # Status on the label itself: no key to hunt for, no second legend.
    txt += "\n(measured)" if is_meas else "\n(model)"
    ax.text(X1 + 0.25, float(f(X1)), txt, fontsize=6.4, color=col, ha="left", va="center",
            linespacing=1.35, clip_on=False, zorder=7)

# The observations are drawn ON the curve they test.  Leaving them off (the previous
# round, on the grounds that every residual is <= 0.038 so the marks "only thickened
# the curve") is an argument about ink against an objection about evidence: with no
# points on the panel, the one configuration that was measured is indistinguishable
# from the two that were never run.  Error bars go BEHIND the markers (capsize 2,
# white marker edge) so a point reads as a point and the interval does not smear it.
for r, obs, lo, hi in OBS:
    assert lo <= P[("PREFIX_SUFFIX", 6)][r] <= hi, (r, obs, lo, hi)
    ax.errorbar([r], [obs], yerr=[[obs - lo], [hi - obs]], fmt="none",
                ecolor=MEASURED_COL, elinewidth=0.8, capsize=2, capthick=0.8, zorder=4)
ax.scatter([r for r, *_ in OBS], [o for _r, o, *_ in OBS], s=26, marker="o",
           facecolor=MEASURED_COL, edgecolor="white", linewidth=0.8, zorder=5)

ax.set_xlabel("TSW rotation period r (successful uses between secret changes)", fontsize=7.6)
ax.set_ylabel("P(attacker recovers support before rotation)", fontsize=7.6)
# no headroom band: it existed only to hold an annotation that restated the curves
ax.set_xlim(X0, X1); ax.set_ylim(-0.03, 1.06)
ax.set_xticks(range(2, 13)); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
fs.finish_axes(ax, ygrid=True)

fig.savefig(os.path.join(FIG, "fig5_rotation_viability.pdf"))
fig.savefig(os.path.join(FIG, "fig5_rotation_viability.png"), dpi=600)

print("=== FIG 5 — rotation viability (leakage analyzer, seed 0, 100k trials) ===")
for pol, L, lab1, *_ in CONFIGS:
    ek = statistics.fmean(K[(pol, L)])
    first = next(r for r in range(1, R_MAX + 1) if P[(pol, L)][r] > THRESH)
    print(f"  {lab1:<28} E[K]={ek:6.2f} (design_space {EK[(pol, str(L))]:.4f})"
          f"   largest r with P<=10%: r={first - 1}")
    print("      P(K<=r-1) at r=2,3,4,5,6,8,10,12: "
          + ", ".join(f"{P[(pol, L)][r]:.3f}" for r in (2, 3, 4, 5, 6, 8, 10, 12)))
print(f"  measured configuration (m2_viability.csv `measured` column): "
      f"{[k for k, v in MEASURED.items() if v]}  -> SOLID + points; others DASHED")
print("  observations drawn on the measured curve, residual (model - observed):",
      [(r, round(P[("PREFIX_SUFFIX", 6)][r] - o, 4)) for r, o, *_ in OBS])
print("wrote results/m2_viability.csv; saved fig5_rotation_viability.{pdf,png}")
