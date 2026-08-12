# -*- coding: utf-8 -*-
"""FIG 4 — shopping feasibility vs DELIVERY LATENCY.  ONE sentence to prove:

  "A design that appears safe on the measured public-SMTP path (|Omega| = 1700,
   P = 0.02) fails at production relay latency (P = 0.65).  The shipped |Omega| = 24
   fails at every latency.  Challenge-space size buys resistance only against a slow
   delivery channel."

Latency is on x precisely because the earlier |Omega|-on-x version could not carry this:
at the shipped |Omega| = 24 all three latencies give P ~ 1, so nothing separated there.
Swept along T the curves fan out, and the shipped design is visibly flat near 1.

Model:  P = 1 - (1 - 1/|Omega|)^(90/max(T, T_RTT)).  Checked against
results/shopping_feasibility.csv: the CSV floors the session count to an integer, so
agreement is EXACT wherever 90/T is a whole number and within 0.002 at T = 2.131 s
(90/T = 42.23 -> 42).  Both are asserted.

The max(., T_RTT) is a POST-HOC correction (results/model_corrections.md sec. 8, made
after the Experiment-B observations).  Delivery latency is not the only thing pacing the
attacker: every sample also costs one HTTP round-trip to request the challenge, so once
delivery is faster than the request channel the request channel binds.  Measured
T_rtt = 0.0130164 s, i.e. the correction only bites on the leftmost 0.11 decade of this
axis (X0 = 0.01 s).  Every tabulated row of shopping_feasibility.csv has T >= 0.05 s,
so no assertion below is affected.

FIGURE NOT REGENERATED with this correction pending a decision.  If it is regenerated,
exactly one thing changes: the |Omega| = 1700 curve flattens at P = 0.982893 below
T = 0.0130164 s instead of climbing to 0.994987 at T = 0.01 (delta -0.012090).  The
|Omega| = 24 and 140 curves are saturated there and do not move at any T on the axis;
the marked values at T = 2.131 s (0.83 / 0.26 / 0.02) and the annotation's T = 0.05 s
comparison (0.6532 vs 0.2600) are unchanged.

Encoding: |Omega| is ordinal here, so a single grey-blue hue ramp, darkest = as-shipped.
COLOR_POLICY is not used -- that palette means segment policy elsewhere in the set.
"""
import csv, math, os
import numpy as np
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
ROWS = list(csv.DictReader(open(os.path.join(ROOT, "results", "shopping_feasibility.csv"))))

T_WINDOW, T_MEASURED, T_PRODUCTION = 90.0, 2.131, 0.1   # s; production relay is T < 0.1
T_RTT = 0.0130164   # s, MEASURED single HTTP round-trip (GET /api/account/balance, N=100)

def p_success(omega, t_d):
    # binding constraint is whichever channel is slower: out-of-band delivery, or the
    # in-band request that asks for the challenge (model_corrections.md sec. 8)
    return 1.0 - (1.0 - 1.0 / omega) ** (T_WINDOW / max(t_d, T_RTT))

# Curve identity is carried by a legend under the panel, not by in-panel labels: with
# three curves that all leave 1.0 together, no in-panel label for the topmost curve is
# unambiguous by proximity -- it always sits between its own curve and its neighbour.
#          |Omega|  tone       legend label
DESIGNS = [(24,   "#12395F", "|Ω| = 24"),
           (140,  "#4A83B8", "|Ω| = 140"),
           (1700, "#93B8D8", "|Ω| = 1700")]
VALUE_AT = {24: 0.90, 140: 0.325, 1700: 0.10}           # y of the value texts, right of the line

for om, _tone, _lab in DESIGNS:                          # the drawn model IS the tabulated one
    for r in [x for x in ROWS if int(x["omega"]) == om]:
        t_d, want = float(r["t_delivery_s"]), float(r["P_shopping"])
        tol = 1e-4 if float(T_WINDOW / t_d).is_integer() else 2e-3
        assert abs(p_success(om, t_d) - want) < tol, (om, t_d, p_success(om, t_d), want)

X0, X1 = 0.01, 10.0
ts = np.logspace(math.log10(X0), math.log10(X1), 600)

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(66)), layout="constrained")
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, rect=(0, 0.05, 1, 0.93))

# the two delivery regimes the argument turns on
ax.axvspan(X0, T_PRODUCTION, color="#F2F2F2", zorder=0)
ax.plot([T_MEASURED] * 2, [0, 1.0], color="#BBBBBB", lw=0.7, zorder=1)
ax.text(math.sqrt(X0 * T_PRODUCTION), 1.02, "production relay", fontsize=6.0,
        color=fs.MUTED, ha="center", va="bottom", zorder=6)
ax.text(T_MEASURED, 1.02, "measured (public SMTP)", fontsize=6.0, color=fs.MUTED,
        ha="center", va="bottom", zorder=6)

for om, tone, label in DESIGNS:
    ax.plot(ts, [p_success(om, t) for t in ts], color=tone, lw=1.6, zorder=3, label=label)
    ax.scatter([T_MEASURED], [p_success(om, T_MEASURED)], s=26, color=tone,
               edgecolor="white", linewidth=0.7, zorder=5)
    ax.text(2.35, VALUE_AT[om], f"{p_success(om, T_MEASURED):.2f}", fontsize=6.4,
            color=fs.INK, ha="left", va="center", zorder=6)

ax.text(0.0115, 1.16, "at production latency, |Ω| = 1700 fails worse\n"
                      "than |Ω| = 140 does on the measured path",
        fontsize=6.2, color=fs.MUTED, style="italic", ha="left", va="center",
        linespacing=1.4, zorder=6)

ax.set_xscale("log")
ax.set_xlabel("Challenge delivery latency T (s)")
ax.set_ylabel("P(shopping success within one TOTP window)", fontsize=6.8)
ax.set_xlim(X0, X1); ax.set_ylim(0, 1.26)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
fs.finish_axes(ax, ygrid=True)
# No log minor ticks.  They are not data: on a log axis they fall at 2..9 within each
# decade, so they crowd toward the decade's upper end and read as a varying sampling
# density that does not exist.  Nothing here needs them -- the measured latency has its
# own reference line and the production band ends on a labelled decade.
ax.tick_params(axis="x", which="minor", length=0)

ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=3, frameon=False,
          fontsize=7.0, handlelength=1.9, handletextpad=0.55, columnspacing=1.8,
          borderpad=0.0)

fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.pdf"))
fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.png"), dpi=600)

print("=== FIG 4 — P = 1 - (1 - 1/|O|)^(90/T), checked against shopping_feasibility.csv ===")
for om, _t, _lab in DESIGNS:
    print(f"  |O|={om:<5} measured T={T_MEASURED}s -> P={p_success(om, T_MEASURED):.4f}"
          f"   production T=0.05s -> P={p_success(om, 0.05):.4f}")
print("  marked values: " + " / ".join(f"{p_success(om, T_MEASURED):.2f}"
                                       for om, _t, _lab in DESIGNS))
print("  annotation check: |O|=1700 @ T=0.05 = %.4f  >  |O|=140 @ measured = %.4f"
      % (p_success(1700, 0.05), p_success(140, T_MEASURED)))
print("saved: fig4_shopping_feasibility.{pdf,png}")
