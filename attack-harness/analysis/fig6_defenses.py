# -*- coding: utf-8 -*-
"""FIG 6 — defence effect across attacker observation capability.  ONE sentence to prove:

  "Without issuance accounting, attacker success scales with what the attacker can
   observe: 0.12 blind, 0.80-1.00 with mailbox access, 1.00 with an oracle.  With M1
   enabled, success is flat at the blind-attacker ceiling regardless of observation
   capability.  M1' alone leaves the curve unchanged."

A2 IS A RANGE, NOT A POINT, AND THE PANEL USED TO SAY OTHERWISE.  The A2 (mailbox)
attacker's win rate is set by how fast challenges are DELIVERED, and this package
measured that same cell at two delivery rates: 1.000 on the loopback sink
(results/rate_enforced_attack.csv, omega = 24, 50/50) and 0.800 at the simulated public
rate (results/injected_delay_attack.csv, omega = 24, 40/50, deviations.md D2).  Drawing
one number there -- 0.83, which was the pre-registered MODEL value at a computed budget
of N = 42 -- put a single arbitrary point where the package's own data has an interval,
and made this panel disagree with Fig 4, which draws both.  A2/no-defence is therefore
drawn as the measured BAND 0.80-1.00 and the no-defence line passes THROUGH it: the
band's width is the delivery-rate dependence, and it is the finding, not noise.

The M1 line is a different matter: with the issuance budget engaged, A2 is a single
point (0.11986 = 1-(1-1/|Omega|)^B, B = 3).  There is no range there because the budget,
not the delivery rate, is what bounds the attacker -- and that contrast is exactly what
this panel exists to show.

Observation capability is on x because that is the dimension the finding lives in; a bar
chart or a 2x2 matrix collapses it.

Values (prefix/suffix L = 6, |Omega| = 24, B = 3), taken from preregistration/predictions.csv and
cross-checked against the closed forms in this script:
  A1 blind    1-(1-1/|Omega|)^B          = 0.11986   lockout-bounded
  A2 mailbox  MEASURED, 0.800 - 1.000    the two delivery rates this package ran; the
                                         pre-registered 0.83262 = 1-(1-1/|Omega|)^42,
                                         N = floor(90 s / 2.131 s), is still asserted
                                         below as a record check but is no longer what
                                         the panel draws
  A3 oracle   1-(1-1/|Omega|)^N_A3       = 1.0   N_A3 = 3284 in the frozen record
                                                 (T_rtt = 0.0137 s); the current
                                                 measured T_rtt = 0.0130164 s gives
                                                 N_A3 = 3457. Both give 1.0 at
                                                 |Omega| = 24 to 6 dp, so this panel
                                                 is unaffected -- see
                                                 results/model_corrections.md sec. 7.
M1' alone is asserted to be IDENTICAL to no-defence in all three arms, so it is not a
third line -- the top line's label says so instead.

Only two cells were ever measured directly, both at A3:
  shopping_m1p    M1' alone, N=300   observed 1.000  -> top line, A3
  shopping_capped M1 + M1', N=1000   observed 0.114  -> M1 line, A3
Those two are drawn filled at their MEASURED values; the other four are open.  No error
bars: the CIs live in Table A1 and at P ~ 1.0 a whisker is an unreadable smudge.
"""
import csv, math, os
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
RES = os.path.join(ROOT, "results")
PRED = list(csv.DictReader(open(os.path.join(ROOT, "preregistration", "predictions.csv"))))
OBS = list(csv.DictReader(open(os.path.join(RES, "attack_results.csv"))))

def predicted(arm, mode):
    h = [r for r in PRED if r["attacker"] == "Shopping_new_txn" and r["arm"] == arm
         and r["segment_policy"] == "PREFIX_SUFFIX" and r["tsw_length"] == "6"
         and r["defense_mode"] == mode and r["metric"] == "P_success"]
    assert len(h) == 1, (arm, mode, len(h))
    return float(h[0]["predicted"])

def measured(cell):
    h = [r for r in OBS if r["cell"] == cell and r["metric"] == "P_success"]
    assert len(h) == 1, cell
    return float(h[0]["observed"]), int(h[0]["N"])

ARMS = ["A1", "A2", "A3"]
OMEGA = int([r for r in csv.DictReader(open(os.path.join(RES, "design_space.csv")))
             if r["policy"] == "PREFIX_SUFFIX" and r["tswLength"] == "6"
             and r["m"] == "agg"][0]["omega"])                                    # 24
BUDGET = int([r for r in OBS if r["cell"] == "m1_budget_enforcement"][0]["B"])    # 3
T_DELIV = max(float(r["t_delivery_s"]) for r in
              csv.DictReader(open(os.path.join(RES, "shopping_feasibility.csv")))
              if r["measured_delivery"] == "True")                               # 2.131 s
N_A2 = math.floor(90.0 / T_DELIV)                                                # 42

assert abs((1 - (1 - 1 / OMEGA) ** BUDGET) - predicted("A1", "NONE")) < 1e-4
assert abs((1 - (1 - 1 / OMEGA) ** N_A2) - predicted("A2", "NONE")) < 1e-4
for a in ARMS:                       # M1' alone == no defence -> one line, not two
    assert abs(predicted(a, "M1P_IDEMPOTENT") - predicted(a, "NONE")) < 1e-9, a

def a2_measured():
    """The A2/no-defence band: the same cell measured at the two delivery rates this
    package ran, read from the observation CSVs rather than written into this file.

      loopback sink        results/rate_enforced_attack.csv   omega = 24, 50/50 = 1.000
      simulated public     results/injected_delay_attack.csv  omega = 24, 40/50 = 0.800

    Both are arm A2, defense_mode NONE, PREFIX_SUFFIX L = 6, |Omega| = 24 -- the same
    configuration this whole panel is drawn at -- so they are two measurements of the
    quantity the figure used to assert as one number, not two different cells.
    """
    vals = []
    for name, keep in (("rate_enforced_attack.csv",
                        lambda r: r["environment"] == "local_sink"),
                       ("injected_delay_attack.csv", lambda r: True)):
        rows = [r for r in csv.DictReader(open(os.path.join(RES, name)))
                if int(r["omega"]) == OMEGA and keep(r)
                and r["arm"] == "A2" and r["defense_mode"] == "NONE"]
        assert len(rows) == 1, (name, len(rows))
        vals.append(float(rows[0]["P_observed"]))
    return min(vals), max(vals)


A2_LO, A2_HI = a2_measured()                       # 0.800 (public rate) .. 1.000 (loopback)

m1p_obs, m1p_n = measured("shopping_m1p")          # top line, A3
cap_obs, cap_n = measured("shopping_capped")       # M1 line, A3
CEIL = predicted("A1", "NONE")

TOP = [predicted(a, "NONE") for a in ARMS];  TOP[2] = m1p_obs
M1L = [predicted(a, "M1_BUDGET") for a in ARMS]; M1L[2] = cap_obs
# A2/no-defence is a measured BAND, so the top line has no single value there.  TOP[1] is
# kept only for the record assertion above; nothing is drawn at it.
TOP_FILLED = [False, None, True]                   # None = A2 is a band, not a marker
M1_FILLED = [False, False, True]                   # M1 line: A3 was run, A1/A2 derived

X = range(3)
fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(66)), layout="constrained")
# Bottom rect reserves the strip the two-line key sits in; it used to be one line.
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, rect=(0, 0.105, 1, 0.945))

# No dashed reference at the ceiling: the M1 line lies exactly on it, so the two elements
# were one line drawn twice.  The phrase now lives in the annotation instead.
# The no-defence line is drawn as a RIBBON through A2: it leaves A1 as a line, opens to
# the measured 0.80-1.00 band at A2, and closes again at A3.  Its two edges are the two
# delivery rates that were measured, so the line passes THROUGH the band rather than
# skirting it, and no arbitrary mid-value is asserted anywhere.
NONE_COL = fs.COLOR_DEFENCE["none"]
ax.fill_between([0, 1, 2], [TOP[0], A2_LO, TOP[2]], [TOP[0], A2_HI, TOP[2]],
                color=NONE_COL, alpha=0.20, linewidth=0, zorder=2)
for edge in ([TOP[0], A2_LO, TOP[2]], [TOP[0], A2_HI, TOP[2]]):
    ax.plot(list(X), edge, color=NONE_COL, lw=1.5, zorder=3)
# The band itself, drawn as a capped bar so its extent is unmistakable at a glance.
ax.plot([1, 1], [A2_LO, A2_HI], color=NONE_COL, lw=2.6, solid_capstyle="butt", zorder=4)
for y in (A2_LO, A2_HI):
    ax.plot([0.93, 1.07], [y, y], color=NONE_COL, lw=1.4, zorder=4)

for ys, key, lab, fills in ((TOP, "none", "no defence", TOP_FILLED),
                            (M1L, "m1", "M1 enabled", M1_FILLED)):
    col = fs.COLOR_DEFENCE[key]
    if key == "m1":
        ax.plot(X, ys, color=col, lw=1.5, zorder=3)
    for x, y, filled in zip(X, ys, fills):
        if filled is None:                 # A2/no-defence is the band, not a marker
            continue
        ax.scatter([x], [y], s=30, zorder=5, marker="o",
                   facecolor=col if filled else "white",
                   edgecolor="white" if filled else col, linewidth=1.0)
    ax.text(2.1, ys[2], lab, fontsize=6.6, color=col, ha="left", va="center",
            clip_on=False, zorder=7)

# A1 is right-aligned to the LEFT of its mark: both lines start there (the value is shared)
# and the rising line passes through the space directly above it.
ax.text(-0.05, TOP[0] + 0.035, f"{TOP[0]:.2f}", fontsize=6.4, color=fs.INK,
        ha="right", va="bottom")
# The A2 label is the band, written as a range.  Its width IS the delivery-rate
# dependence, so the number that used to sit there (0.83, a model value) is replaced.
ax.text(1, A2_HI + 0.035, "%.2f-%.2f" % (A2_LO, A2_HI), fontsize=6.4,
        color=fs.COLOR_DEFENCE["none"], ha="center", va="bottom")
ax.text(2, TOP[2] + 0.035, "%.2f" % TOP[2], fontsize=6.4,
        color=fs.COLOR_DEFENCE["none"], ha="center", va="bottom")
# the flat line is not flat at 0.12 all the way: its A3 end is the measured 0.114
ax.text(2, M1L[2] + 0.035, f"{M1L[2]:.3f}", fontsize=6.4, color=fs.COLOR_DEFENCE["m1"],
        ha="center", va="bottom")

ax.text(0.85, 0.45, "M1 makes the attacker's observation\n"
                    "capability irrelevant; the flat line sits\n"
                    "at the blind-attacker ceiling. M1' alone\n"
                    "is identical to no defence.",
        fontsize=6.0, color=fs.MUTED, style="italic", ha="left", va="center",
        linespacing=1.4, zorder=7)

ax.set_xticks(list(X)); ax.set_xticklabels(["A1\nblind", "A2\nmailbox", "A3\noracle"],
                                           fontsize=7.4)
ax.set_xlim(-0.25, 2.25); ax.set_ylim(-0.02, 1.10)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
ax.set_xlabel("Attacker observation capability  (increasing →)", fontsize=7.6)
ax.set_ylabel("P(shopping success in one TOTP window)", fontsize=7.0)
fs.finish_axes(ax, ygrid=True)
ax.tick_params(axis="x", length=0)
# fig.text, NOT ax.text: a wide string in AXES coordinates is counted by the constrained
# layout engine as axes decoration and squeezes the panel to fit it -- lengthening this
# key by one clause collapsed the panel to a hairline the first time it was tried.
# Two lines, not one: the panel is 88 mm by the journal template contract, and a single
# long key line widens the tight bounding box past it.
fig.text(0.5, 0.006, "filled = measured,  open = derived from the latency/lockout model" + chr(10) +
         "the A2 band is measured, at the two delivery rates this package ran",
         fontsize=5.9, color=fs.MUTED, ha="center", va="bottom", linespacing=1.4)

fig.savefig(os.path.join(FIG, "fig6_defenses.pdf"))
fig.savefig(os.path.join(FIG, "fig6_defenses.png"), dpi=600)

print("=== FIG 6 — prefix/suffix L=6, |O|=%d, B=%d, N_A2=%d (90s / %.3fs) ==="
      % (OMEGA, BUDGET, N_A2, T_DELIV))
print("  no issuance budget :", [f"{v:.3f}" for v in TOP],
      f"  <- A2 DRAWN AS A BAND {A2_LO:.3f}-{A2_HI:.3f} (measured at two delivery rates);"
      f" {TOP[1]:.5f} is the pre-registered model value, asserted not drawn")
print("  M1 enabled         :", [f"{v:.3f}" for v in M1L])
print("  M1' alone identical to no-defence in all three arms (asserted)")
print(f"  measured, drawn filled: A3 top = {m1p_obs:.3f} (shopping_m1p, N={m1p_n});"
      f"  A3 M1 = {cap_obs:.3f} (shopping_capped, N={cap_n})")
print(f"  blind-attacker ceiling = {CEIL:.5f} = 1-(1-1/{OMEGA})^{BUDGET}")
print("saved: fig6_defenses.{pdf,png}")
