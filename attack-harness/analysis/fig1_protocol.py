# -*- coding: utf-8 -*-
"""FIG 1 — DCAS protocol schematic.  ONE sentence to prove:

  "The challenge Q leaves the system on a different channel (e-mail) from the one the
   response R comes back on (HTTPS): Q is never returned in the HTTP response."

Not a data figure: nothing here is measured.  The two numbers that ARE quantities
(|Omega| and the lockout budget B) are read from results/ rather than typed, so the
schematic cannot drift away from Figs 2/4/7.

SCOPE.  The protocol only.  Earlier drafts carried the attacker dimension here -- first
as three nested brackets, then as an observation matrix in the right margin -- and both
were cut: a protocol diagram shows the protocol, and attacker capability belongs in the
threat-model table.  The A1/A2/A3 distinction already lives in the text and in Fig 7,
which puts observation capability on its x axis; repeating it here bought nothing and
cost the reader a second, unconventional thing to decode.  Dropping it also emptied the
right margin, so the canvas came down with it.

ENCODING.  One visual variable, used once:
  CHANNEL is line STYLE       main channel (HTTPS) solid, out-of-band (e-mail) dashed.
Step (4) is neither: it crosses no wire, so it is a dashed-framed note with no arrow and
no lifeline of its own.  There is no colour in this figure at all -- with the arms gone
nothing is left to distinguish by hue, and fs.INK plus two line styles carries it.

VERTICAL RHYTHM.  Every step is a BLOCK (its arrow plus the label above it); consecutive
blocks are separated by GAP while a label sits only LBL_LIFT above its own arrow, and it
is that ratio, not absolute space, that binds a label to the right arrow.  Every label is
one line now, so GAP is 3.5 mm; when (3) and (4) still ran to two lines they stacked into
an unreadable block and needed 5-6 mm.  The step constants are spelled out rather than
computed so the gaps stay auditable.
"""
import csv, os
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import fig_style as fs
fs.apply()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
RES = os.path.join(ROOT, "results")

OMEGA = int([r for r in csv.DictReader(open(os.path.join(RES, "design_space.csv")))
             if r["policy"] == "PREFIX_SUFFIX" and r["tswLength"] == "6"
             and r["m"] == "agg"][0]["omega"])                                    # 24
BUDGET = int([r for r in csv.DictReader(open(os.path.join(RES, "attack_results.csv")))
              if r["cell"] == "m1_budget_enforcement"][0]["B"])                   # 3

# --- geometry, in millimetres: 1 data unit = 1 mm on the printed page ----------------
# The lifeline gap is set by the widest thing that must sit inside it, which is the (4)
# note; everything else is narrower.
W, H = 119.0, 68.0
U, S = 16.0, 102.0                # the two lifelines
BOX_W, BOX_H = 25.0, 10.0
BOX_B, LIFE_B = 55.8, 5.5         # actor box bottom edge; lifeline bottom
SELF_W = 5.0                      # self-arrow loop opens LEFT, into the free gap
LBL_R = S - 7.0                   # right-hand edge for the two server-side step labels
LBL_LIFT = 1.2                    # a label rides this close above its own arrow

# step blocks, top to bottom.  Gap between consecutive blocks is 3.5 mm throughout.
Y1 = 48.7                         # (1) arrow;      label top 52.8, box bottom 55.8
Y2_TOP, Y2_BOT = 45.2, 40.2       # (2) self loop
Y3 = 32.6                         # (3) arrow;      label top 36.7
NOTE_B, NOTE_H = 22.6, 6.5        # (4) note box;   top 29.1
Y5 = 15.0                         # (5) arrow;      label top 19.1
Y6_TOP, Y6_BOT = 11.5, 6.5        # (6) self loop

fig = plt.figure(figsize=(fs.mm2in(W), fs.mm2in(H)))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
ax.set_xlim(0, W); ax.set_ylim(-1, H - 1); ax.set_aspect("equal")

# (E1, E2) actor boxes + (E3, E4) their lifelines
for x, name in ((U, "User"), (S, "Bank server")):
    ax.add_patch(FancyBboxPatch((x - BOX_W / 2, BOX_B), BOX_W, BOX_H,
                                boxstyle="round,pad=0,rounding_size=1.6",
                                facecolor="white", edgecolor=fs.INK, lw=0.9, zorder=4))
    ax.text(x, BOX_B + BOX_H / 2, name, fontsize=8.0, color=fs.INK,
            ha="center", va="center", zorder=5)
    ax.plot([x, x], [LIFE_B, BOX_B], color=fs.MUTED, lw=0.7, zorder=1,
            solid_capstyle="butt")

def msg(y, x_from, x_to, label, dashed=False):
    """A message between lifelines.  Channel is style; nothing here is coloured."""
    ax.add_patch(FancyArrowPatch((x_from, y), (x_to, y), arrowstyle="-|>",
                                 mutation_scale=7, lw=1.1, color=fs.INK, zorder=3,
                                 linestyle=(0, (3.2, 2.0)) if dashed else "solid",
                                 shrinkA=0, shrinkB=0))
    ax.text((x_from + x_to) / 2, y + LBL_LIFT, label, fontsize=6.8, color=fs.INK,
            ha="center", va="bottom", zorder=3)

def self_msg(y_top, y_bot, label):
    """Server-internal step: rectangular loop off the server lifeline, so steps (2) and
    (6) are drawn as arrows like the other three rather than as free-floating text."""
    v = [(S, y_top), (S - SELF_W, y_top), (S - SELF_W, y_bot), (S, y_bot)]
    ax.add_patch(FancyArrowPatch(path=Path(v, [Path.MOVETO] + [Path.LINETO] * 3),
                                 arrowstyle="-|>", mutation_scale=6, lw=1.0,
                                 color=fs.INK, zorder=3))
    ax.text(LBL_R, (y_top + y_bot) / 2, label, fontsize=6.8, color=fs.INK,
            ha="right", va="center", zorder=3)

msg(Y1, U, S, "(1) initiate high-risk transaction (transfer)")                   # (E5)
self_msg(Y2_TOP, Y2_BOT, f"(2) draw challenge rule Q from |Ω| = {OMEGA}")        # (E6)
msg(Y3, S, U, "(3) Q delivered by e-mail (out of band)", dashed=True)            # (E7)

# (E8) step 4, the user's head: dashed frame, no arrow, no channel
ax.add_patch(FancyBboxPatch((U + 3.0, NOTE_B), (S - 3.0) - (U + 3.0), NOTE_H,
                            boxstyle="round,pad=0,rounding_size=1.2",
                            facecolor="white", edgecolor=fs.MUTED, lw=0.8,
                            linestyle=(0, (2.6, 1.8)), zorder=3))
ax.text((U + S) / 2, NOTE_B + NOTE_H / 2,
        "(4) compute R = TSW segment || TOTP segment (in the user's head)",
        fontsize=6.8, color=fs.INK, ha="center", va="center", zorder=4)

msg(Y5, U, S, "(5) response R over HTTPS")                                       # (E9)
self_msg(Y6_TOP, Y6_BOT, f"(6) verify R; {BUDGET} failed attempts → lockout")    # (E10)

# (E11) the one annotation
ax.text(4.0, 1.8, "the challenge travels out-of-band; it is never returned in the "
                  "HTTP response",
        fontsize=6.2, color=fs.MUTED, style="italic", ha="left", va="center", zorder=3)

fig.savefig(os.path.join(FIG, "fig1_protocol.pdf"))
fig.savefig(os.path.join(FIG, "fig1_protocol.png"), dpi=600)

print("=== FIG 1 — DCAS protocol schematic ===")
print(f"  canvas {W:.0f} x {H:.0f} mm (content-fitted; was 140 x 87 with the arm matrix)")
print(f"  |Omega| = {OMEGA} (design_space.csv, PREFIX_SUFFIX L=6, m=agg)")
print(f"  lockout budget B = {BUDGET} (attack_results.csv, m1_budget_enforcement)")
print("  channel = STYLE only: HTTPS solid, e-mail dashed.  No colour anywhere.")
print("  elements: 2 boxes + 2 lifelines, 5 arrows (3 horizontal + 2 self), 1 note,"
      " 1 annotation")
print("  step gaps (mm): (1)-(2) %.1f, (2)-(3) %.1f, (3)-(4) %.1f, (4)-(5) %.1f, "
      "(5)-(6) %.1f" % (Y1 - Y2_TOP, Y2_BOT - (Y3 + LBL_LIFT + 2.9),
                        Y3 - (NOTE_B + NOTE_H), NOTE_B - (Y5 + LBL_LIFT + 2.9),
                        Y5 - Y6_TOP))
print("saved: fig1_protocol.{pdf,png}")
