# -*- coding: utf-8 -*-
"""FIG 6 — rotation viability vs segment policy.  ONE sentence to prove:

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
to the eye that cannot overshoot them.  All three curves are MODEL: the prefix/suffix one
is the configuration that was also measured, and that comparison is the calibration
record in Table A1, not ink on this panel (see caption).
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
for pol, L, lab1, lab2, lw in CONFIGS:
    col = fs.COLOR_POLICY[{"PREFIX_SUFFIX": "prefix_suffix", "ARBITRARY": "arbitrary",
                           "CONTIGUOUS": "contiguous"}[pol]]
    rr = np.arange(1, R_MAX + 1, dtype=float)
    f = PchipInterpolator(rr, np.array([P[(pol, L)][int(r)] for r in rr]))
    ax.plot(xs, f(xs), color=col, lw=lw, zorder=3)
    txt = lab1 if lab2 is None else lab1 + "\n" + lab2
    ax.text(X1 + 0.25, float(f(X1)), txt, fontsize=6.4, color=col, ha="left", va="center",
            linespacing=1.35, clip_on=False, zorder=7)

# The observations are NOT drawn.  This panel compares three MODEL curves; the empirical
# check of the prefix/suffix curve is the calibration record and lives in Table A1.  Drawn
# here the marks carried nothing: every residual is <= 0.038 and four of six are under
# 0.008, so the points sat on their own curve and only thickened it.  They are still
# asserted against the model below, so the claim stays anchored -- just not in ink.
for r, obs, lo, hi in OBS:
    assert lo <= P[("PREFIX_SUFFIX", 6)][r] <= hi, (r, obs, lo, hi)

ax.set_xlabel("TSW rotation period r (successful uses between secret changes)", fontsize=7.6)
ax.set_ylabel("P(attacker recovers support before rotation)", fontsize=7.6)
# no headroom band: it existed only to hold an annotation that restated the curves
ax.set_xlim(X0, X1); ax.set_ylim(-0.03, 1.06)
ax.set_xticks(range(2, 13)); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
fs.finish_axes(ax, ygrid=True)

fig.savefig(os.path.join(FIG, "fig6_rotation_viability.pdf"))
fig.savefig(os.path.join(FIG, "fig6_rotation_viability.png"), dpi=600)

print("=== FIG 6 — rotation viability (leakage analyzer, seed 0, 100k trials) ===")
for pol, L, lab1, *_ in CONFIGS:
    ek = statistics.fmean(K[(pol, L)])
    first = next(r for r in range(1, R_MAX + 1) if P[(pol, L)][r] > THRESH)
    print(f"  {lab1:<28} E[K]={ek:6.2f} (design_space {EK[(pol, str(L))]:.4f})"
          f"   largest r with P<=10%: r={first - 1}")
    print("      P(K<=r-1) at r=2,3,4,5,6,8,10,12: "
          + ", ".join(f"{P[(pol, L)][r]:.3f}" for r in (2, 3, 4, 5, 6, 8, 10, 12)))
print("  observations checked against the model (not drawn):",
      [(r, round(P[("PREFIX_SUFFIX", 6)][r] - o, 4)) for r, o, *_ in OBS])
print("wrote results/m2_viability.csv; saved fig6_rotation_viability.{pdf,png}")
