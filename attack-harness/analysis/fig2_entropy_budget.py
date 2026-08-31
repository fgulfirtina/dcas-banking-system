# -*- coding: utf-8 -*-
"""FIG 2 — challenge-entropy budget.  ONE sentence to prove:

  "The manuscript claimed a challenge space of 140 (7.13 bits).  The implemented
   design admits 92 (6.52 bits) at the shipped m-range.  The as-shipped
   configuration provides 24 (4.58 bits), of which the dynamic segment-selection
   mechanism -- the paper's central contribution -- contributes exactly 3.00 bits."

Editorial contract (Akademik/figures/fig5): NO legend, no rotated text, no in-panel
boxes, no multi-hue palette.  Three visual encodings only:
  (1) bar length      = entropy in bits
  (2) tone            = does this entropy actually ship?  pale = upper bound that the
                        shipped configuration does not realise; saturated = shipped
  (3) split of bar 3  = the two independent sources of the shipped entropy, the darker
                        one being the mechanism the paper is about
Every number is derived from results/design_space.csv at run time -- nothing hardcoded.
"""
import csv, math, os
import matplotlib.pyplot as plt
import fig_style as fs
fs.apply()

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
ROWS = list(csv.DictReader(open(os.path.join(ROOT, "results", "design_space.csv"))))

def omega(policy, L, m):
    r = [x for x in ROWS if x["policy"] == policy and x["tswLength"] == str(L) and x["m"] == m]
    assert len(r) == 1, (policy, L, m, len(r))
    return int(r[0]["omega"])

# --- the three configurations -------------------------------------------------
# The 140 is the original DCAS analysis's own figure (its Eq. 12 -- the number is NOT
# labelled with that equation number anywhere in this package, because this manuscript has
# an equation (12) of its own and a reader would conflate the two); design_space.csv shows
# the only cell
# that reaches it is CONTIGUOUS at L=8, i.e. the claim silently assumes an 8-character
# TSW with contiguous segments -- neither of which is what ships.
OM_CLAIM = omega("CONTIGUOUS", 8, "agg")        # 140
OM_DESIGN = omega("CONTIGUOUS", 6, "agg")       # 92   -- implemented design, L=6
OM_SHIP = omega("PREFIX_SUFFIX", 6, "agg")      # 24   -- as-shipped

# --- decomposition of the as-shipped 24 ---------------------------------------
# 24 = (number of m values the server randomises over) x (segment choices per m).
PER_M = [omega("PREFIX_SUFFIX", 6, str(m)) for m in (2, 3, 4)]
assert len(set(PER_M)) == 1, PER_M                 # segment count is m-independent here
N_M, SEG = len(PER_M), PER_M[0]                    # 3 and 8
assert N_M * SEG == OM_SHIP, (N_M, SEG, OM_SHIP)
B_M, B_SEG = math.log2(N_M), math.log2(SEG)        # 1.585 and 3.000
B_CLAIM, B_DESIGN, B_SHIP = (math.log2(v) for v in (OM_CLAIM, OM_DESIGN, OM_SHIP))
assert abs(B_M + B_SEG - B_SHIP) < 1e-9

PALE, MID, FULL = "#F5CDB0", "#E8814A", "#D55E00"  # tones of COLOR_POLICY["prefix_suffix"]
XMAX, H = 9.4, 0.40

fig, ax = plt.subplots(figsize=(fs.mm2in(88), fs.mm2in(55)), layout="constrained")
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01)

# rows, top to bottom
BARS = [(2, B_CLAIM, OM_CLAIM, "claimed (original analysis)"),
        (1, B_DESIGN, OM_DESIGN, "implemented design, " + r"$m \in \{2,3,4\}$"),
        (0, B_SHIP, OM_SHIP, "prefix/suffix, " + r"$L = 6$")]

for y, bits, om, head in BARS:
    if y:                                           # (2) pale = never realised as shipped
        ax.barh(y, bits, height=H, color=PALE, edgecolor="none", zorder=2)
    else:                                           # (3) the shipped bar, split in two
        ax.barh(y, B_M, height=H, color=MID, edgecolor="white", linewidth=0.8, zorder=2)
        ax.barh(y, B_SEG, height=H, left=B_M, color=FULL, edgecolor="white",
                linewidth=0.8, zorder=2)
    ax.text(0, y + H / 2 + 0.10, head, fontsize=6.9, color=fs.INK, ha="left", va="bottom")
    ax.text(bits + 0.13, y + 0.09, f"{bits:.2f}", fontsize=7.2, color=fs.INK,
            ha="left", va="bottom")
    ax.text(bits + 0.13, y - 0.07, f"|Ω| = {om}", fontsize=5.9, color=fs.MUTED,
            ha="left", va="top")

# what the shipped bar is made of -- named directly under each segment, no legend
for centre, name, bits in [(B_M / 2, "m-randomisation", B_M),
                           (B_M + B_SEG / 2, "segment selection", B_SEG)]:
    ax.text(centre, -H / 2 - 0.09, name, fontsize=6.2, color=fs.INK,
            ha="center", va="top")
    ax.text(centre, -H / 2 - 0.30, f"{bits:.2f} bits", fontsize=5.9, color=fs.MUTED,
            ha="center", va="top")

ax.text(XMAX - 0.1, 0.02, f"{OM_CLAIM / OM_SHIP:.1f}× fewer challenges\nthan the original analysis claims",
        fontsize=6.2, color=fs.MUTED, style="italic", ha="right", va="center",
        linespacing=1.35)

ax.set_xlabel("Challenge entropy (bits)")
ax.set_xlim(0, XMAX); ax.set_ylim(-0.88, 2.62)
ax.set_xticks([0, 2, 4, 6, 8])
ax.set_yticks([])
ax.spines["left"].set_visible(False)
# No grid: every bar is labelled at its end and all three share the x=0 baseline, so
# gridlines would only add rules that cut through the annotation and the segment names.
fs.finish_axes(ax, ygrid=False)
ax.tick_params(axis="y", length=0)

fig.savefig(os.path.join(FIG, "fig2_entropy_budget.pdf"))
fig.savefig(os.path.join(FIG, "fig2_entropy_budget.png"), dpi=600)

print("=== FIG 2 values (all read from results/design_space.csv) ===")
print(f"  claimed (orig. analysis) |O| = {OM_CLAIM:<4} -> {B_CLAIM:.4f} bits   [CONTIGUOUS, L=8]")
print(f"  implemented design    |O| = {OM_DESIGN:<4} -> {B_DESIGN:.4f} bits   [CONTIGUOUS, L=6, m in 2,3,4]")
print(f"  as-shipped            |O| = {OM_SHIP:<4} -> {B_SHIP:.4f} bits   [PREFIX_SUFFIX, L=6]")
print(f"    m-randomisation     {N_M} choices  -> {B_M:.4f} bits")
print(f"    segment selection   {SEG} choices  -> {B_SEG:.4f} bits")
print(f"    sum                 {B_M + B_SEG:.4f} bits (= as-shipped)")
print(f"  ratio |O| claimed/shipped = {OM_CLAIM / OM_SHIP:.3f}")
print("saved: fig2_entropy_budget.{pdf,png}")
