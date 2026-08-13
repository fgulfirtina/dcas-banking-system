# -*- coding: utf-8 -*-
"""FIG 4 — shopping feasibility vs PER-ISSUANCE ROUND TIME.  ONE sentence to prove:

  "What paces the A2 attacker is the whole issuance round, not the delivery leg.
   Plotted against the MEASURED round time the model N = floor(90/T_round) holds in
   both environments this package measured -- at loopback round time (~0.047 s) the
   shipped |Omega| = 24 is lost outright and even |Omega| = 1700 falls, while at
   public-SMTP round time (~2.24 s) the same three designs separate."

WHY THE X AXIS CHANGED (model_corrections.md sec. 9).  This figure used to put the
DELIVERY latency T_delivery on x and draw N = 90/T_delivery.  Section 9 MEASURED that
budget instead of computing it, and the computed form is wrong wherever delivery does
not dominate: the attacker pays delivery AND the issue round-trip AND the mailbox read
IN SEQUENCE, so the per-sample cost is a SUM of legs, not a max over them.  Measured on
the loopback sink: 1918 issuances per 90 s window against the 6914 the closed form
predicts, i.e. the estimate overpredicts by 3.6x.  On the public path, where delivery is
2.1 s and the two round-trips are noise beside it, sum and max agree and the closed form
was right (42 predicted, 41 measured) -- which is exactly why the error hid.

Section 9.4 gave up composing the budget from legs.  The honest axis is therefore the
quantity that is actually measured end to end, T_round, and on THAT axis

    N = floor(90 / T_round),   P = 1 - (1 - 1/|Omega|)^N

is exact by construction: there is no composition step left to be wrong.  The same
expression is what results/shopping_feasibility.csv tabulates (it floors 90/T to an
integer), and every row of it is asserted against the drawn curve below.

WHAT IS MEASURED HERE.  Six points, all read from the observation CSVs at run time, none
written into this file:

  T_round ~ 0.047 s   local_sink, rate-enforced   results/rate_enforced_windows.csv
                                                  results/rate_enforced_attack.csv
  T_round ~ 2.239 s   injected 2131 ms delay      results/injected_delay_windows.csv
                                                  results/injected_delay_attack.csv

The second pair of files is a CALIBRATED SUBSTITUTE for the public relay, not a
public-relay measurement (deviations.md D2): the latency is injected server-side at the
same javaMailSender.send() call site, so the mechanism is real and the SOURCE of the
latency is simulated.  The right-hand reference line is labelled "public SMTP rate" for
that reason -- it marks the rate, not the provider.

HOW FAR EACH POINT IS FROM ITS CURVE, stated rather than hidden (the script prints all
six every run; the curves are NOT fitted to the points):

  loopback  |O|=24    +0.000000   |O|=140  +0.000001   |O|=1700  **+0.083877**
  pub. rate |O|=24    -0.017752   |O|=140  **-0.049293**  |O|=1700  -0.003262

All six model values fall inside the observed 95 % Wilson intervals, so all six are
consistent with the drawn model.  Two are nevertheless visibly off it and are named here:

* the loopback |Omega| = 1700 point sits ABOVE its curve, 0.760 observed against 0.676.
  The cause is sec. 9.7: the window capacity is not one number even inside one
  environment.  STEP A measured 1918 issuances (PREFIX_SUFFIX L=6) while the omega = 1700
  attack cell measured 2623 in-cell (ARBITRARY L=6, app restarted every 20 trials, deeper
  challenge store), and 2623 gives P = 0.786.  The x of this marker is the STEP-A median,
  so the offset is that 1.37x capacity spread, not a failure of the model form.
* the public-rate |Omega| = 140 point sits BELOW its curve, 0.200 against 0.249.  Its
  interval [0.112, 0.330] covers the model comfortably; at n = 50 one trial is 0.02, so
  10/50 and 12/50 are neighbours.

Both offsets are in the directions sec. 9 and deviations.md S4 predict: the capacity is
configuration-dependent, and the oracle read leg makes every measured budget an UPPER
bound on a real A2 attacker's, so observed win rates should if anything fall below the
curve.  Loopback |Omega| = 24 and |Omega| = 140 both measured 50/50 and their markers
therefore COINCIDE exactly at (0.047, 1.000) -- five markers are visible, not six.

Encoding: |Omega| is ordinal here, so a single grey-blue hue ramp, darkest = as-shipped.
COLOR_POLICY is not used -- that palette means segment policy elsewhere in the set.
"""
import csv, math, os, statistics
import numpy as np
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
RES = os.path.join(ROOT, "results")

T_WINDOW = 90.0


def read_csv(name):
    """Observation reader.  '#' lines are skipped: the injected-delay files carried a
    provenance banner as a leading comment line (deviations.md R9); the banner has since
    moved to results/injected_delay_PROVENANCE.md, and this filter stays so the script
    reads either form."""
    with open(os.path.join(RES, name)) as fh:
        return list(csv.DictReader(l for l in fh if not l.lstrip().startswith("#")))


def p_success(omega, t_round):
    """The measured-budget model.  floor() is the model, not a cosmetic: a round that
    does not COMPLETE inside the window yields no sample (exp_c_rate_enforced.run_window)."""
    return 1.0 - (1.0 - 1.0 / omega) ** math.floor(T_WINDOW / t_round)


# --- the two measured round times, medians over the observed 90 s windows -------------
W_LOCAL = [r for r in read_csv("rate_enforced_windows.csv") if r["environment"] == "local_sink"]
W_INJ = read_csv("injected_delay_windows.csv")
T_LOOPBACK = round(statistics.median(float(r["T_round_median_s"]) for r in W_LOCAL), 6)
T_PUBRATE = round(statistics.median(float(r["T_round_median_s"]) for r in W_INJ), 6)

# --- the six measured win rates, with the intervals the package scores with -----------
A_LOCAL = {int(r["omega"]): r for r in read_csv("rate_enforced_attack.csv")
           if r["environment"] == "local_sink"}
A_INJ = {int(r["omega"]): r for r in read_csv("injected_delay_attack.csv")}
POINTS = [(T_LOOPBACK, A_LOCAL), (T_PUBRATE, A_INJ)]

#          |Omega|  tone       legend label
DESIGNS = [(24,   "#12395F", "|Ω| = 24"),
           (140,  "#4A83B8", "|Ω| = 140"),
           (1700, "#93B8D8", "|Ω| = 1700")]

# The drawn model IS the tabulated one: results/shopping_feasibility.csv floors 90/T the
# same way, so agreement is exact to the 4 dp the CSV carries.
for om, _tone, _lab in DESIGNS:
    for r in [x for x in csv.DictReader(open(os.path.join(RES, "shopping_feasibility.csv")))
              if int(x["omega"]) == om]:
        t, want = float(r["t_delivery_s"]), float(r["P_shopping"])
        assert abs(p_success(om, t) - want) < 1e-4, (om, t, p_success(om, t), want)

X0, X1 = 0.02, 10.0


def curve(omega):
    """The model drawn EXACTLY, as the step function it is.  N = floor(90/T_round) is
    integral, so P is piecewise constant in T_round with breakpoints at T = 90/n; the
    steps are only resolvable in the right-hand decade, where they are the real shape of
    the model and not a sampling artefact.  Sampling a smooth-looking curve through it
    would draw a function nobody claims."""
    xs, ys = [], []
    n_hi, n_lo = math.floor(T_WINDOW / X0), math.floor(T_WINDOW / X1)
    for n in range(n_hi, n_lo - 1, -1):
        lo, hi = max(X0, T_WINDOW / (n + 1)), min(X1, T_WINDOW / n)
        if hi <= lo:
            continue
        p = 1.0 - (1.0 - 1.0 / omega) ** n
        xs += [lo, hi]; ys += [p, p]
    return np.array(xs), np.array(ys)

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(66)), layout="constrained")
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, rect=(0, 0.05, 1, 0.93))

# the two MEASURED round times, one per environment
for t_ref, label, ha, xtext in [(T_LOOPBACK, "loopback", "left", T_LOOPBACK * 1.10),
                                (T_PUBRATE, "public SMTP rate", "center", T_PUBRATE)]:
    ax.plot([t_ref] * 2, [0, 1.0], color="#BBBBBB", lw=0.7, zorder=1)
    ax.text(xtext, 1.02, label, fontsize=6.0, color=fs.MUTED, ha=ha, va="bottom", zorder=6)

for om, tone, label in DESIGNS:
    cx, cy = curve(om)
    ax.plot(cx, cy, color=tone, lw=1.6, solid_joinstyle="round", zorder=3, label=label)

# measured points last, so a marker is never buried under a curve; error bars BEHIND them
for t_ref, cells in POINTS:
    for om, tone, _lab in DESIGNS:
        r = cells[om]
        obs, lo, hi = float(r["P_observed"]), float(r["ci_low"]), float(r["ci_high"])
        ax.errorbar([t_ref], [obs], yerr=[[obs - lo], [hi - obs]], fmt="none",
                    ecolor=tone, elinewidth=0.8, capsize=2, capthick=0.8, zorder=4)
        ax.scatter([t_ref], [obs], s=26, color=tone, edgecolor="white", linewidth=0.7,
                   zorder=5)

ax.text(0.0215, 1.19, "N must be measured per deployment; the closed-form estimate\n"
                      "overpredicts by 3.6× when delivery does not dominate",
        fontsize=6.2, color=fs.MUTED, style="italic", ha="left", va="center",
        linespacing=1.4, zorder=6)

ax.set_xscale("log")
ax.set_xlabel("Per-issuance round time $T_{round}$ (s)")
ax.set_ylabel("P(shopping success within one\n90 s TOTP window)", fontsize=6.8,
              linespacing=1.4)
ax.set_xlim(X0, X1); ax.set_ylim(0, 1.30)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
fs.finish_axes(ax, ygrid=True)
# No log minor ticks.  They are not data: on a log axis they fall at 2..9 within each
# decade, so they crowd toward the decade's upper end and read as a varying sampling
# density that does not exist.  Both measured round times carry their own reference line.
ax.tick_params(axis="x", which="minor", length=0)

ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=3, frameon=False,
          fontsize=7.0, handlelength=1.9, handletextpad=0.55, columnspacing=1.8,
          borderpad=0.0)

fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.pdf"))
fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.png"), dpi=600)

print("=== FIG 4 — P = 1 - (1 - 1/|O|)^floor(90/T_round), measured T_round on x ===")
print(f"  T_round measured: loopback {T_LOOPBACK} s (N={math.floor(T_WINDOW/T_LOOPBACK)}, "
      f"{len(W_LOCAL)} windows) | public SMTP rate {T_PUBRATE} s "
      f"(N={math.floor(T_WINDOW/T_PUBRATE)}, {len(W_INJ)} windows)")
print("  point-on-curve check (model value vs observed 95 % Wilson interval):")
worst = 0.0
for t_ref, cells in POINTS:
    for om, _tone, _lab in DESIGNS:
        r = cells[om]
        obs, lo, hi = float(r["P_observed"]), float(r["ci_low"]), float(r["ci_high"])
        mod = p_success(om, t_ref)
        inside = lo - 1e-9 <= mod <= hi + 1e-9
        worst = max(worst, abs(obs - mod))
        print(f"    T={t_ref:<9} |O|={om:<5} model={mod:.6f}  observed={obs:.6f} "
              f"[{lo:.6f},{hi:.6f}]  delta={obs-mod:+.6f}  "
              f"{'model INSIDE CI' if inside else 'model OUTSIDE CI  <-- REPORT'}")
print(f"  largest |observed - model| = {worst:.6f}")
print("saved: fig4_shopping_feasibility.{pdf,png}")
