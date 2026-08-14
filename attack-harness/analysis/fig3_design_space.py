# -*- coding: utf-8 -*-
"""FIG 3 — design space, two panels.  ONE sentence to prove:

  "The as-shipped configuration is worst on both security axes.  Under the
   prefix/suffix policy, increasing TSW length does not enlarge the challenge space
   at all, and beyond L = 8 the additional characters are never requested by any
   challenge."

(a) trajectories: colour+marker = segment policy, thin line = the L = 6 -> 8 -> 10
    trajectory (so three same-coloured points read as ONE swept parameter), dashed
    ring = the as-shipped cell.  The PREFIX_SUFFIX trajectory is exactly VERTICAL:
    that is the "L buys no challenge space" finding, drawn rather than asserted.
    L = 8 and L = 10 coincide at (24, 8.99); both are plotted, the endpoint is
    labelled "L = 8, 10", and panel (b) explains why.
(b) support map: which TSW positions any challenge can ever ask for.  Explains the
    coincidence in (a) — at L = 10 the two MIDDLE characters are dead, because the
    prefix run covers 1..4 and the suffix run covers 7..10.

    THE DEAD-CHARACTER RULE IS POLICY-SPECIFIC AND THE PANEL NOW SAYS SO.  The footnote
    used to read, unqualified, "dead characters = max(0, L - 2*m_max)".  The contiguous
    L = 10 row drawn in the same panel falsifies that as a general rule: m_max = 4 gives
    2, while the row shows 0 and results/design_space.csv records 0.  The rule is a
    property of the PREFIX_SUFFIX selector, which returns range(0,k) or range(n-k,n) and
    can never reach the middle of the word; CONTIGUOUS and ARBITRARY reach every
    position, so their support is the whole word and nothing is dead at any L.  The
    footnote is now split into the two branches, and every row whose count is 0 says
    "support covers all L" beside it, so the panel can be read without the footnote.
    K4 must be stated the same way (results/deviations.md, reviewer final round item 6).

Policy is named ONCE, in a figure-level legend under both panels: the same three
names were previously repeated in each panel in two different roles.  Both axis
labels carry a direction cue, without which "worst on both axes" cannot be read.
Drawn policy text comes from fs.DISPLAY_NAME — CSV values keep the enum spelling.

Data: results/design_space.csv, m == 'agg' rows ONLY.  The per-position support is
derived from the policy definition and ASSERTED against the CSV's supportSize /
deadChars columns, so a drawing that disagrees with the measurements fails loudly.
"""
import csv, os
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import fig_style as fs
fs.apply()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
ROWS = list(csv.DictReader(open(os.path.join(ROOT, "results", "design_space.csv"))))

M_MAX = max(int(r["m"]) for r in ROWS if r["m"] != "agg")          # 4
AGG = [r for r in ROWS if r["m"] == "agg"]
CELL = {(r["policy"], int(r["tswLength"])): r for r in AGG}
assert len(CELL) == 9, len(CELL)

PK = {"PREFIX_SUFFIX": "prefix_suffix", "CONTIGUOUS": "contiguous", "ARBITRARY": "arbitrary"}
PM = {"PREFIX_SUFFIX": "o", "CONTIGUOUS": "s", "ARBITRARY": "^"}
LS = [6, 8, 10]

def col(p): return fs.COLOR_POLICY[PK[p]]
def omega(p, L): return int(CELL[(p, L)]["omega"])
def ek(p, L): return float(CELL[(p, L)]["ekFunctional"])

def support(p, L):
    """Positions of the TSW that some challenge can request."""
    if p == "PREFIX_SUFFIX":
        k = min(M_MAX, L)                                          # prefix OR suffix run
        return sorted(set(range(1, k + 1)) | set(range(L - k + 1, L + 1)))
    return list(range(1, L + 1))                                   # CONTIGUOUS / ARBITRARY

for (p, L), r in CELL.items():                                     # cross-check every cell
    s = support(p, L)
    assert len(s) == int(r["supportSize"]), (p, L, len(s), r["supportSize"])
    assert L - len(s) == int(r["deadChars"]), (p, L, r["deadChars"])

fig, (axa, axb) = plt.subplots(1, 2, figsize=(fs.mm2in(180), fs.mm2in(72)),
                               gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.14},
                               layout="constrained")
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, rect=(0, 0.05, 1, 0.90))

# ─────────────────────────── panel (a) ───────────────────────────
for p in PK:
    xs, ys = [omega(p, L) for L in LS], [ek(p, L) for L in LS]
    axa.plot(xs, ys, color=col(p), lw=0.9, alpha=0.55, zorder=2)   # the L trajectory
    axa.scatter(xs, ys, s=58, color=col(p), marker=PM[p], edgecolor="white",
                linewidth=0.9, zorder=5)
axa.scatter(omega("PREFIX_SUFFIX", 6), ek("PREFIX_SUFFIX", 6), s=250, facecolor="none",
            edgecolor="#999999", linewidth=1.0, linestyle=(0, (2, 1.5)), zorder=3)

# trajectory ends — policy identity is carried by the shared legend, not by in-panel text
ENDS = [("PREFIX_SUFFIX", 6,  "L = 6",     0,  -11, "center", "top"),
        ("PREFIX_SUFFIX", 10, "L = 8, 10", 8,    1, "left",   "center"),
        ("CONTIGUOUS",    6,  "L = 6",    -9,    0, "right",  "center"),
        ("CONTIGUOUS",    10, "L = 10",    9,    0, "left",   "center"),
        ("ARBITRARY",     6,  "L = 6",     0,  -10, "center", "top"),
        ("ARBITRARY",     10, "L = 10",    9,    0, "left",   "center")]
for p, L, txt, dx, dy, ha, va in ENDS:
    axa.annotate(txt, xy=(omega(p, L), ek(p, L)), xytext=(dx, dy),
                 textcoords="offset points", fontsize=6.0, color=fs.MUTED,
                 ha=ha, va=va, zorder=6)

# both annotations sit in the wedge left of the contiguous trajectory, each beside the
# marks it is about
axa.text(28, 11.5, "L = 10 lands on L = 8:\nextra characters are\nnever asked",
         fontsize=6.1, color=fs.MUTED, style="italic", ha="left", va="center",
         linespacing=1.4, zorder=6)
axa.text(33, 3.50, "smallest challenge space,\nshortest secret lifetime",
         fontsize=6.2, color=fs.MUTED, style="italic", ha="left", va="center",
         linespacing=1.35, zorder=6)

axa.set_xscale("log")
axa.set_xlabel("Challenge space |Ω|   (higher = more shopping resistance)", fontsize=8.2)
axa.set_ylabel("E[k] to support recovery, sessions\n(higher = longer secret lifetime)",
               fontsize=7.6)
axa.set_xlim(18, 26000); axa.set_ylim(0, 16)
axa.set_yticks([0, 5, 10, 15])
fs.finish_axes(axa, ygrid=True)
# unlabelled minor decade ticks: the leftmost cells sit at |Ω| = 24, far from any
# labelled decade, and without them the reader cannot place that point on the log axis
axa.tick_params(axis="x", which="minor", length=1.6, width=0.6, color=fs.MUTED)
fs.panel_label(axa, "a", x=-0.10, y=1.06)

# The legend belongs to panel (a) ONLY: it keys line+marker, which is (a)'s visual
# language.  Panel (b) encodes policy as a filled cell and carries its own row-group
# labels, so a shared legend would key one panel and merely decorate the other.
handles = [Line2D([0], [0], color=col(p), marker=PM[p], markersize=4.6,
                  markeredgecolor="white", markeredgewidth=0.7, lw=1.1,
                  label=fs.display_name(p, sentence_case=True)) for p in PK]
axa.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=3,
           frameon=False, fontsize=7.6, handlelength=1.9, handletextpad=0.55,
           columnspacing=3.0, borderpad=0.0)

# ─────────────────────────── panel (b) ───────────────────────────
GRID_ROWS = [("PREFIX_SUFFIX", 6, 3.3), ("PREFIX_SUFFIX", 8, 2.3),
             ("PREFIX_SUFFIX", 10, 1.3), ("CONTIGUOUS", 10, 0.0)]
# (b) names its own rows.  The CONTIGUOUS head also carries WHY its dead count is 0:
# that row is the one a reader checks the footnote formula against, and the formula is
# prefix/suffix-only.  Saying it on the group makes the panel self-consistent at a glance.
GROUP_HEAD = [("PREFIX_SUFFIX", 3.85, ""),
              ("CONTIGUOUS", 0.62, "— all positions reachable")]
CH = 0.62                                                          # cell height
for p, hy, why in GROUP_HEAD:
    axb.text(0.58, hy, fs.display_name(p), fontsize=6.6, color=col(p),
             ha="left", va="center", zorder=6)
    if why:
        axb.text(0.58 + 3.05, hy, why, fontsize=6.0, color=fs.MUTED, style="italic",
                 ha="left", va="center", zorder=6)
for p, L, y in GRID_ROWS:
    s = support(p, L)
    for pos in range(1, L + 1):                                    # positions > L: nothing
        live = pos in s
        axb.add_patch(Rectangle((pos - 0.42, y - CH / 2), 0.84, CH,
                                facecolor=col(p) if live else "white",
                                edgecolor="none" if live else "#C8C8C8",
                                linewidth=0.6, zorder=3))
    axb.text(-0.3, y, f"L = {L}", fontsize=6.6, color=fs.INK, ha="right", va="center")
    dead = L - len(s)
    axb.text(11.6, y, str(dead), fontsize=6.8, ha="center", va="center",
             color=fs.INK if dead else fs.MUTED)
axb.text(11.6, 4.35, "dead", fontsize=6.2, color=fs.MUTED, ha="center", va="center")
for pos in range(1, 11):
    axb.text(pos, -0.62, str(pos), fontsize=6.0, color=fs.MUTED, ha="center", va="center")
axb.text(5.5, -1.30, "TSW character position", fontsize=8.2, color=fs.INK,
         ha="center", va="center")
# Footnote to the "dead" column, hung under the axis and aligned to the grid's left edge.
# SCOPED TO THE POLICY.  It used to read, unqualified, "dead characters = max(0, L -
# 2*m_max)" -- which the contiguous row drawn immediately above it falsifies: that row is
# L = 10, m_max = 4, so the formula gives 2 and the panel (and design_space.csv) say 0.
# The rule is a property of the prefix/suffix SELECTOR, which can only return range(0,k)
# or range(n-k,n) and therefore never reaches the middle; contiguous and arbitrary reach
# every position, so nothing is dead at any L.  Both branches are now stated.
axb.text(0.58, -1.94, rf"prefix/suffix:   dead $= \max(0,\; L - 2m_{{\max}})$,"
                      rf"  $m_{{\max}} = {M_MAX}$",
         fontsize=6.2, color=fs.MUTED, style="italic", ha="left", va="center")
axb.text(0.58, -2.46, r"contiguous / arbitrary:   dead $= 0$ at every $L$",
         fontsize=6.2, color=fs.MUTED, style="italic", ha="left", va="center")

axb.set_xlim(-2.1, 12.7); axb.set_ylim(-2.85, 5.15)
axb.set_xticks([]); axb.set_yticks([])
for sp in axb.spines.values(): sp.set_visible(False)
fs.panel_label(axb, "b", x=-0.10, y=1.06)                          # same height as (a)

fig.savefig(os.path.join(FIG, "fig3_design_space.pdf"))
fig.savefig(os.path.join(FIG, "fig3_design_space.png"), dpi=600)

print("=== FIG 3 (a) — 9 agg cells ===")
for p in PK:
    print(f"  {p} (drawn as '{fs.display_name(p)}')")
    for L in LS:
        ring = "   <- as-shipped (dashed ring)" if (p, L) == ("PREFIX_SUFFIX", 6) else ""
        print(f"    L={L:<3} |O|={omega(p, L):<6} E[k]={ek(p, L):>7.4f}{ring}")
print("  PREFIX_SUFFIX |O| is constant at %d across L -> trajectory is vertical"
      % omega("PREFIX_SUFFIX", 6))
print("  L=8 and L=10 coincide at (%d, %.2f) -> both plotted, endpoint reads 'L = 8, 10'"
      % (omega("PREFIX_SUFFIX", 10), ek("PREFIX_SUFFIX", 10)))
print("=== FIG 3 (b) — support map (derived, asserted against CSV) ===")
for p, L, _y in GRID_ROWS:
    s = support(p, L)
    print(f"  {p:<14} L={L:<3} live={s} dead={[i for i in range(1, L+1) if i not in s]}"
          f"  (CSV support={CELL[(p, L)]['supportSize']}, dead={CELL[(p, L)]['deadChars']})")
print("legend entries:", [h.get_label() for h in handles])
print("saved: fig3_design_space.{pdf,png}")
