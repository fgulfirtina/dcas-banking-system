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
  T_round ~ 0.036 s   local_sink, SECOND SESSION  results/r8_second_point_windows.csv
                      (deviations.md R8)          results/r8_second_point_attack.csv

The third pair is optional -- the figure builds without it -- and is drawn with SQUARE
markers.  It exists because deviations.md R8 found the same cell at 1918 and 4327.5
issuances per window in two sessions, 2.26x apart, with nothing recorded that could
reconcile them.  Two loopback sessions at two different x, both sitting on the same
curves, is the difference between "the capacity is chaotic" and "the model form is right
and its parameter is local".  That is a claim the reader should be able to SEE, which is
why the sessions are separable by marker rather than merged.

The second pair of files is a CALIBRATED SUBSTITUTE for the public relay, not a
public-relay measurement (deviations.md D2): the latency is injected server-side at the
same javaMailSender.send() call site, so the mechanism is real and the SOURCE of the
latency is simulated.

THE FIGURE NOW SAYS THAT IN WORDS.  The right-hand reference line used to be labelled
"public SMTP rate", on the reasoning -- written here, in this docstring -- that it marks
the rate and not the provider.  A reviewer does not read docstrings (final review round,
item 5a).  Read off the panel alone, that label invited the sentence "they measured
0.80 / 0.20 / 0.02 on Gmail", which is false.  The line is now DASHED, labelled
"simulated public SMTP rate (2.24 s/round) -- injected delay, not a public relay (D2)",
and its three markers are drawn HOLLOW against the filled loopback markers, with the
fill/hollow distinction keyed in its own legend under the panel.

EACH POINT SITS AT ITS OWN CELL'S ROUND TIME (final review round, item 5b).  Previously
all three loopback markers shared one x -- the STEP A median 0.046964 s -- even though
the three cells are three DIFFERENT configurations (omega=24 PREFIX_SUFFIX L=6,
omega=140 CONTIGUOUS L=8, omega=1700 ARBITRARY L=6) and sec. 9.7 measured the capacity
moving 1.37x across exactly that axis.  Now x = 90 / N_issuances_median_unsuccessful,
the cell's own measured capacity, wherever the cell has one.  Cells that won 50/50 have
no unsuccessful trial and therefore no in-cell capacity: they fall back to the STEP A
median and are flagged with a dagger on the figure, not left to be assumed.

HOW FAR EACH POINT IS FROM ITS CURVE, stated rather than hidden (the script prints all
six every run; the curves are NOT fitted to the points):

  loopback  |O|=24 +0.000000 (x:STEPA)  |O|=140 +0.000001 (x:STEPA)  |O|=1700 -0.026346
  pub. rate |O|=24 -0.025345            |O|=140 **-0.054655**        |O|=1700 -0.003836

All six model values fall inside the observed 95 % Wilson intervals.  Putting each point
at its own x REMOVED the one offset that used to point the wrong way:

* the loopback |Omega| = 1700 point used to sit +0.084 ABOVE its curve, because it was
  drawn at the STEP-A x of 0.046964 s (N = 1918, a PREFIX_SUFFIX L=6 measurement) while
  the cell itself measured 2623 issuances in-cell.  At its own x, 90/2623 = 0.034312 s,
  the model gives 0.786346 against 0.760000 observed: the point now sits 0.026 BELOW its
  curve.  Nothing about the data changed; the marker was in the wrong place.
* the public-rate points sit at 90/41 = 2.195122 s, their own in-cell capacity.  The
  model values there (0.825345 / 0.254655 / 0.023836) are then EXACTLY the pre-registered
  predictions of predictions_injected_delay.csv, which were computed from the same
  measured N = 41 -- so the curve the figure draws through them is the registered model,
  not a re-fit.
* the public-rate |Omega| = 140 point is now the largest residual, 0.200 against 0.249.
  Its interval [0.112, 0.330] covers the model comfortably; at n = 50 one trial is 0.02,
  so 10/50 and 12/50 are neighbours.

Every remaining offset is NEGATIVE, i.e. in the direction sec. 9 and deviations.md S4
predict: the oracle read leg makes every measured budget an UPPER bound on a real A2
attacker's, so observed win rates should if anything fall below the curve.  Loopback
|Omega| = 24 and |Omega| = 140 both measured 50/50 and share the STEP A x, so their
markers still COINCIDE exactly at (0.046964, 1.000) -- five markers are visible, not six.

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


def cell_x(row, t_fallback):
    """The x of a measured point is the round time OF THAT CELL, not of the STEP A
    windows -- correcting the defect the final review round raised as item 5(b).

    Every attack cell records `N_issuances_median_unsuccessful`: the median issuance
    count over the trials that ran the full 90 s window WITHOUT matching.  That is the
    cell's own measured capacity, so the cell's own round time is T_WINDOW / N and the
    point belongs at that x.  Section 9.7 measured this to move by 1.37x across segment
    policies inside one environment, so the three loopback cells -- which are three
    DIFFERENT policies (omega=24 PREFIX_SUFFIX L=6, omega=140 CONTIGUOUS L=8,
    omega=1700 ARBITRARY L=6) -- have no business sharing an x.

    A cell in which EVERY trial succeeded has no unsuccessful trial and therefore no
    in-cell capacity measurement: a successful trial stops at the first match, so its
    issuance count is a draw from a truncated geometric and measures omega, not the
    window (deviations.md S5).  Those cells fall back to the STEP A window median and are
    drawn differently, because their x is borrowed rather than measured.

    Returns (x, x_is_from_this_cell).
    """
    raw = (row.get("N_issuances_median_unsuccessful") or "").strip()
    if raw:
        n = float(raw)
        if n > 0:
            return T_WINDOW / n, True
    # t_fallback is either one round time for the whole environment, or a per-omega map
    # where the capacity run was done separately for each configuration.
    if isinstance(t_fallback, dict):
        return t_fallback[int(row["omega"])], False
    return t_fallback, False


# --- the R8 SECOND OPERATING POINT, if this package has one -------------------------
# deviations.md R8: the same cell, the same code and the same machine gave 1918 and
# 4327.5 issuances per 90 s window in two sessions.  A second, independently measured
# operating point is what turns that from "the numbers do not reproduce" into a testable
# claim -- P = 1-(1-1/omega)^N holding in EACH session against that session's OWN N.
# Drawn as a separate marker shape so the reader can see two loopback sessions land at
# two different x and both sit on the same curves.  Optional: the figure still builds
# from the older evidence alone if these files are absent.
def _r8_second_point():
    try:
        att = read_csv("r8_second_point_attack.csv")
        win = read_csv("r8_second_point_windows.csv")
    except FileNotFoundError:
        return None
    if not att:
        return None
    cells = {int(r["omega"]): r for r in att}
    # per-cell STEP A median, used only where the attack cell measured no capacity itself
    fallback = {}
    for om in cells:
        ns = [float(r["T_round_median_s"]) for r in win
              if int(r["omega"]) == om and r["T_round_median_s"]]
        if ns:
            fallback[om] = round(statistics.median(ns), 6)
    return cells, fallback


R8 = _r8_second_point()

#           label          fallback x            cells    real latency?  marker
POINTS = [("loopback", T_LOOPBACK, A_LOCAL, True, "o"),
          ("public rate", T_PUBRATE, A_INJ, False, "o")]
if R8:
    POINTS.append(("loopback s2", R8[1], R8[0], True, "s"))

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
# Bottom rect leaves room for TWO legends (|Omega|, then the marker key) plus the dagger
# footnote; top rect leaves room for the two reference-line labels and the annotation.
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, rect=(0, 0.17, 1, 0.95))

# The two MEASURED round times, one per environment.
#
# The right-hand line is drawn DASHED and says "simulated" in words.  It used to read
# "public SMTP rate", and the reasoning for that -- it marks the rate, not the provider --
# lived in this docstring.  A reviewer does not read docstrings (final review round,
# item 5a): read off the figure alone, "public SMTP rate" invites the sentence "they
# measured 0.80/0.20/0.02 on Gmail", which is false.  Those points come from the loopback
# sink with a 2131 ms Thread.sleep injected server-side (deviations.md D2).
for t_ref, label, ha, xtext, dashed in [
        (T_LOOPBACK, "loopback\n(real latency)", "left", T_LOOPBACK * 1.15, False),
        (T_PUBRATE, f"simulated public SMTP rate\n({T_PUBRATE:.2f} s/round) — injected\n"
                    "delay, not a public relay (D2)", "right", T_PUBRATE * 0.88, True)]:
    ax.plot([t_ref] * 2, [0, 1.0], color="#BBBBBB", lw=0.7, zorder=1,
            linestyle=(0, (2.5, 2.0)) if dashed else "-")
    ax.text(xtext, 1.02, label, fontsize=6.0, color=fs.MUTED, ha=ha, va="bottom",
            zorder=6, linespacing=1.35)

for om, tone, label in DESIGNS:
    cx, cy = curve(om)
    ax.plot(cx, cy, color=tone, lw=1.6, solid_joinstyle="round", zorder=3, label=label)

# Measured points last, so a marker is never buried under a curve; error bars BEHIND them.
# FILLED  = the delivery latency that paced this point was real (loopback sink).
# HOLLOW  = the delivery latency was INJECTED (Thread.sleep), i.e. simulated (D2).
# Each point sits at ITS OWN cell's measured round time -- see cell_x().
BORROWED = []
OUTSIDE = []
for _env, t_fallback, cells, real_latency, mk in POINTS:
    for om, tone, _lab in DESIGNS:
        r = cells.get(om)
        if r is None:
            continue
        obs, lo, hi = float(r["P_observed"]), float(r["ci_low"]), float(r["ci_high"])
        x, own_x = cell_x(r, t_fallback)
        if not (lo - 1e-9 <= p_success(om, x) <= hi + 1e-9):
            OUTSIDE.append((x, obs, om, p_success(om, x), _env))
        ax.errorbar([x], [obs], yerr=[[obs - lo], [hi - obs]], fmt="none",
                    ecolor=tone, elinewidth=0.8, capsize=2, capthick=0.8, zorder=4)
        ax.scatter([x], [obs], s=26 if mk == "o" else 24, marker=mk,
                   facecolor=tone if real_latency else "white",
                   edgecolor="white" if real_latency else tone,
                   linewidth=0.7 if real_latency else 1.0, zorder=5)
        if not own_x:
            BORROWED.append((x, obs, om))

# Points whose x is BORROWED from the STEP A windows rather than measured in their own
# cell get a dagger, keyed under the legend.  At loopback these are the omega = 24 and
# 140 cells: both went 50/50, so no trial ran a full window and the cell has no capacity
# of its own to report (deviations.md S5).  A dagger rather than a sentence in the panel:
# the two points coincide at (0.047, 1.000) and any in-panel text there lands on a curve.
# One dagger per distinct marker position: cells that coincide (omega = 24 and 140 both
# at 50/50) would otherwise stack daggers on top of each other.
for bx, by in sorted({(round(x, 6), round(o, 6)) for x, o, _om in BORROWED}):
    ax.annotate("†", xy=(bx, by), xytext=(6.0, -13.0), textcoords="offset points",
                fontsize=7.0, color=fs.MUTED, ha="left", va="center", zorder=6)

# A point whose MODEL VALUE falls outside its observed interval is a falsification, and
# the figure names it.  Leaving the reader to notice a marker sitting under a curve is
# exactly the "the reader cannot build the sentence" failure the review round is about --
# and this is the one point in the package where the model is rejected against a budget
# that was MEASURED rather than computed.
for x, obs, om, mod, env in OUTSIDE:
    ax.annotate(f"|Ω| = {om}, {env}: model {mod:.3f} vs\n"
                f"observed {obs:.3f} — outside the interval,\n"
                f"the registered model is REJECTED here",
                xy=(x, obs), xytext=(x * 1.9, 0.30),
                textcoords="data", fontsize=5.8, color=fs.INK, style="italic",
                ha="left", va="center", linespacing=1.35, zorder=7,
                arrowprops=dict(arrowstyle="-", lw=0.6, color="#888888",
                                shrinkA=2, shrinkB=6))

ax.text(0.0215, 1.51, "N must be measured per RUN, not per deployment\n"
                      "(R8: 2.26× across sessions); the closed-form\n"
                      "estimate overpredicts by 3.6× when delivery\n"
                      "does not dominate",
        fontsize=6.0, color=fs.MUTED, style="italic", ha="left", va="center",
        linespacing=1.35, zorder=6)

ax.set_xscale("log")
ax.set_xlabel("Per-issuance round time $T_{round}$ (s)")
ax.set_ylabel("P(shopping success within one\n90 s TOTP window)", fontsize=6.8,
              linespacing=1.4)
ax.set_xlim(X0, X1); ax.set_ylim(0, 1.62)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
fs.finish_axes(ax, ygrid=True)
# No log minor ticks.  They are not data: on a log axis they fall at 2..9 within each
# decade, so they crowd toward the decade's upper end and read as a varying sampling
# density that does not exist.  Both measured round times carry their own reference line.
ax.tick_params(axis="x", which="minor", length=0)

# The marker legend is separate from the |Omega| legend because it keys a different
# variable: |Omega| is what the curve is, filled-vs-hollow is where the latency came from.
from matplotlib.lines import Line2D
MARKS = [Line2D([0], [0], lw=0, marker="o", markersize=4.4, markerfacecolor="#555555",
                markeredgecolor="white", markeredgewidth=0.7,
                label="loopback, session 1" if R8 else "measured, real latency"),
         Line2D([0], [0], lw=0, marker="o", markersize=4.4, markerfacecolor="white",
                markeredgecolor="#555555", markeredgewidth=1.0,
                label="measured, SIMULATED latency (D2)")]
if R8:
    MARKS.insert(1, Line2D([0], [0], lw=0, marker="s", markersize=4.2,
                           markerfacecolor="#555555", markeredgecolor="white",
                           markeredgewidth=0.7, label="loopback, session 2 (R8)"))
leg1 = ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.27), ncol=3, frameon=False,
                 fontsize=7.0, handlelength=1.9, handletextpad=0.55, columnspacing=1.8,
                 borderpad=0.0)
ax.add_artist(leg1)
ax.legend(handles=MARKS, loc="upper center", bbox_to_anchor=(0.5, -0.38), ncol=2,
          frameon=False, fontsize=6.2, handlelength=1.0, handletextpad=0.45,
          columnspacing=2.0, borderpad=0.0)
if BORROWED:
    # fig.text, NOT ax.text: a wide string in axes coordinates is counted by the
    # constrained layout engine as axes decoration and squeezes the panel to fit it.
    fig.text(0.5, 0.035, "†  x borrowed from the STEP A windows: this cell won 50/50, so no\n"
                         "trial ran a full window and it measured no capacity of its own",
             fontsize=5.8, color=fs.MUTED, style="italic", ha="center", va="bottom",
             linespacing=1.35)

fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.pdf"))
fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.png"), dpi=600)

print("=== FIG 4 — P = 1 - (1 - 1/|O|)^floor(90/T_round), measured T_round on x ===")
print(f"  T_round measured: loopback {T_LOOPBACK} s (N={math.floor(T_WINDOW/T_LOOPBACK)}, "
      f"{len(W_LOCAL)} windows) | public SMTP rate {T_PUBRATE} s "
      f"(N={math.floor(T_WINDOW/T_PUBRATE)}, {len(W_INJ)} windows)")
print("  point-on-curve check (model value vs observed 95 % Wilson interval).")
print("  x is each cell's OWN measured round time (90/N_unsuccessful) where the cell has")
print("  one; 'x:STEPA' marks a point whose x is borrowed from the STEP A windows.")
worst = 0.0
for env, t_fallback, cells, real_latency, _mk in POINTS:
    for om, _tone, _lab in DESIGNS:
        r = cells.get(om)
        if r is None:
            continue
        obs, lo, hi = float(r["P_observed"]), float(r["ci_low"]), float(r["ci_high"])
        x, own_x = cell_x(r, t_fallback)
        mod = p_success(om, x)
        inside = lo - 1e-9 <= mod <= hi + 1e-9
        worst = max(worst, abs(obs - mod))
        print(f"    {env:<12} {'real' if real_latency else 'SIMULATED':<10} "
              f"x={x:<10.6f} {'x:cell ' if own_x else 'x:STEPA'} |O|={om:<5} "
              f"model={mod:.6f}  observed={obs:.6f} [{lo:.6f},{hi:.6f}]  "
              f"delta={obs-mod:+.6f}  "
              f"{'model INSIDE CI' if inside else 'model OUTSIDE CI  <-- REPORT'}")
print(f"  largest |observed - model| = {worst:.6f}")
print("saved: fig4_shopping_feasibility.{pdf,png}")
