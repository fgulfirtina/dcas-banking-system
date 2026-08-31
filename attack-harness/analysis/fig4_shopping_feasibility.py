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

WHAT IS ON THE PANEL, AND NOTHING ELSE.  A previous round answered every reviewer
objection by ADDING ink to this panel: four separate text blocks, a leader line, dagger
marks with a two-line key, and two legends.  The panel had become the caption.  Every
one of those sentences is true and every one of them now lives in the CAPTION, where a
sentence belongs; what is left on the panel is only what has to be SEEN to read it:

    3 model curves + 9 measured points with their 95 % Wilson intervals
  + 2 measured-round-time reference lines + 1 legend, outside the panel
  + 1 one-word label on the single rejected point.

ENCODING, one variable per channel.  COLOUR = |Omega| (the curve the point belongs to).
MARKER SHAPE = the session that produced it: circle = loopback session 1, square =
loopback session 2 (deviations.md R8), triangle = the SIMULATED public rate, i.e. the
calibrated substitute of deviations.md D2, whose 2.24 s comes from a Thread.sleep
injected server-side and NOT from a public relay.  Because shape now carries the
session, fill is free to carry the one thing a reader must not miss: the ONE point whose
model value falls outside its own observed interval is drawn HOLLOW and labelled
"rejected" -- loopback session 2, |Omega| = 1700, model 0.772 against observed 0.640.
That is the package's only falsification against a MEASURED budget.

Points whose x is borrowed from the STEP A windows (the cells that won 50/50 measured no
capacity of their own -- deviations.md S5) are no longer flagged on the panel; the
caption says which they are.  The x lower limit is 0.01 s so the two loopback sessions
have room to separate instead of piling against the axis.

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
POINTS = [("loopback, session 1", T_LOOPBACK, A_LOCAL, "o"),
          ("simulated public rate", T_PUBRATE, A_INJ, "^")]
if R8:
    POINTS.append(("loopback, session 2", R8[1], R8[0], "s"))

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

X0, X1 = 0.01, 10.0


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
# Bottom rect leaves room for ONE legend, outside the panel.  Top rect leaves room for the
# two short reference-line labels.  It used to reserve space for two legends, a dagger
# footnote and a four-line annotation; all of that is caption text now.
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, rect=(0, 0.14, 1, 0.96))

# The two MEASURED round times, one per environment.  Two words each: the qualification
# ("injected delay, not a public relay") is a caption sentence, not a panel sentence.
# The right-hand line stays DASHED, which is the panel's own mark that its latency is
# simulated; the legend entry says so in words.
for t_ref, label, ha, xtext, dashed in [
        (T_LOOPBACK, "loopback", "left", T_LOOPBACK * 1.15, False),
        (T_PUBRATE, "simulated public rate", "right", T_PUBRATE * 0.88, True)]:
    ax.plot([t_ref] * 2, [0, 1.0], color="#BBBBBB", lw=0.7, zorder=1,
            linestyle=(0, (2.5, 2.0)) if dashed else "-")
    ax.text(xtext, 1.02, label, fontsize=6.4, color=fs.MUTED, ha=ha, va="bottom",
            zorder=6)

for om, tone, label in DESIGNS:
    cx, cy = curve(om)
    ax.plot(cx, cy, color=tone, lw=1.6, solid_joinstyle="round", zorder=3, label=label)

# Measured points last, so a marker is never buried under a curve; error bars BEHIND them.
# COLOUR = |Omega|.  SHAPE = session.  FILL = whether the model value falls inside this
# point's own observed interval: the ONE hollow marker is the ONE rejection, and it is the
# only thing on the panel that carries a word.
REJECTED = []
for _env, t_fallback, cells, mk in POINTS:
    for om, tone, _lab in DESIGNS:
        r = cells.get(om)
        if r is None:
            continue
        obs, lo, hi = float(r["P_observed"]), float(r["ci_low"]), float(r["ci_high"])
        x, _own_x = cell_x(r, t_fallback)
        inside = lo - 1e-9 <= p_success(om, x) <= hi + 1e-9
        ax.errorbar([x], [obs], yerr=[[obs - lo], [hi - obs]], fmt="none",
                    ecolor=tone, elinewidth=0.8, capsize=2, capthick=0.8, zorder=4)
        ax.scatter([x], [obs], s=26, marker=mk,
                   facecolor=tone if inside else "white",
                   edgecolor="white" if inside else tone,
                   linewidth=0.7 if inside else 1.1, zorder=5)
        if not inside:
            REJECTED.append((x, obs))

# One word.  The reader needs to know that the hollow marker is a rejection and not a
# fourth encoding; everything else about it -- which session, which |Omega|, the model
# value, the interval, what it falsifies -- is in the caption and in deviations.md R8.
for x, obs in REJECTED:
    ax.annotate("rejected", xy=(x, obs), xytext=(7.0, -7.0), textcoords="offset points",
                fontsize=6.4, color=fs.INK, style="italic", ha="left", va="center",
                zorder=7)

ax.set_xscale("log")
ax.set_xlabel("Per-issuance round time $T_{round}$ (s)")
ax.set_ylabel("P(shopping success within one" + chr(10) + "90 s TOTP window)", fontsize=6.8,
              linespacing=1.4)
# Headroom is now only what the two reference labels need: the annotation that used to
# live above y = 1.1 is gone, so the panel is not stretched to hold text any more.
ax.set_xlim(X0, X1); ax.set_ylim(0, 1.12)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
fs.finish_axes(ax, ygrid=True)
# No log minor ticks.  They are not data: on a log axis they fall at 2..9 within each
# decade, so they crowd toward the decade's upper end and read as a varying sampling
# density that does not exist.  Both measured round times carry their own reference line.
ax.tick_params(axis="x", which="minor", length=0)

# ONE legend, outside the panel, keying both channels: the first row is COLOUR (|Omega|),
# the second is SHAPE (session).  Two legends keyed two variables and made the reader
# check twice; one legend with two rows says the same thing once.
from matplotlib.lines import Line2D
HANDLES = [Line2D([0], [0], color=tone, lw=1.6, label=lab) for _om, tone, lab in DESIGNS]
# ncol = 2 with the handles in this order puts the three COLOUR entries in column one and
# the three SHAPE entries in column two: matplotlib fills a legend column-major, so the
# two channels stay separated instead of interleaving.
HANDLES += [Line2D([0], [0], lw=0, marker=mk, markersize=4.4,
                   markerfacecolor="#555555", markeredgecolor="white",
                   markeredgewidth=0.7, label=env)
            for env, _t, _c, mk in sorted(POINTS, key=lambda q: q[0])]
ax.legend(handles=HANDLES, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2,
          frameon=False, fontsize=6.6, handlelength=1.7, handletextpad=0.5,
          columnspacing=3.0, borderpad=0.0, labelspacing=0.55)

fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.pdf"))
fig.savefig(os.path.join(FIG, "fig4_shopping_feasibility.png"), dpi=600)

print("=== FIG 4 - P = 1 - (1 - 1/|O|)^floor(90/T_round), measured T_round on x ===")
print(f"  T_round measured: loopback {T_LOOPBACK} s (N={math.floor(T_WINDOW/T_LOOPBACK)}, "
      f"{len(W_LOCAL)} windows) | simulated public rate {T_PUBRATE} s "
      f"(N={math.floor(T_WINDOW/T_PUBRATE)}, {len(W_INJ)} windows)")
print("  point-on-curve check (model value vs observed 95 % Wilson interval).")
print("  x is each cell's OWN measured round time (90/N_unsuccessful) where the cell has")
print("  one; 'x:STEPA' marks a point whose x is borrowed from the STEP A windows.")
worst = 0.0
npts = 0
for env, t_fallback, cells, _mk in POINTS:
    for om, _tone, _lab in DESIGNS:
        r = cells.get(om)
        if r is None:
            continue
        npts += 1
        obs, lo, hi = float(r["P_observed"]), float(r["ci_low"]), float(r["ci_high"])
        x, own_x = cell_x(r, t_fallback)
        mod = p_success(om, x)
        inside = lo - 1e-9 <= mod <= hi + 1e-9
        worst = max(worst, abs(obs - mod))
        print(f"    {env:<22} x={x:<10.6f} {'x:cell ' if own_x else 'x:STEPA'} "
              f"|O|={om:<5} model={mod:.6f}  observed={obs:.6f} [{lo:.6f},{hi:.6f}]  "
              f"delta={obs-mod:+.6f}  "
              f"{'model INSIDE CI' if inside else 'model OUTSIDE CI -> drawn hollow, labelled rejected'}")
print(f"  largest |observed - model| = {worst:.6f}")
print(f"  panel inventory: 3 curves, {npts} points (+CIs), 2 reference lines, "
      f"1 legend (outside), {len(REJECTED)} one-word label(s), 0 free text blocks")
print("saved: fig4_shopping_feasibility.{pdf,png}")
