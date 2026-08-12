# Model corrections and parameter reconciliations

1. §1–§5 — M2 (TSW rotation) collector: pre-registered P(K≤r) -> corrected P(K≤r−1).
2. §6 — the predictions generator was non-deterministic; committed values are authoritative.

---

# Post-hoc model correction — M2 (TSW rotation) collector

**This correction was made AFTER observing Phase-3 data (post-hoc).** It is
documented here in full, and its corrected prediction is re-validated on
*out-of-sample* points (r ∈ {4,7}) that were pre-registered in a separate commit
*before* those points were run.

## 1. Pre-registered prediction (before any observation)

Commits `f27599e` / `9e46967` (now `preregistration/predictions.csv`):

> CollectorAttacker, M2_ON, metric = P_recover_before_rotation
> **Predicted = P(K ≤ r)**, where K = number of observed sessions until the
> attacker has seen every TSW support position (seeded Monte-Carlo of the
> support-recovery coupon-collector).

Predicted: r=2 → 0.335, r=3 → 0.614, r=5 → 0.888, r=10 → 0.996.

## 2. Observation (Phase 3, `results/attack_results.csv`)

| r | observed P (95% CI) | pre-registered P(K≤r) | MATCH? |
|---|---|---|---|
| 2 | 0.000 [0.000, 0.008] | 0.335 | MISMATCH |
| 3 | 0.332 [0.292, 0.374] | 0.614 | MISMATCH |
| 5 | 0.790 [0.752, 0.823] | 0.888 | MISMATCH |
| 10 | 0.996 [0.986, 0.999] | 0.996 | match (CDF saturated) |

Observed(r) tracks **P(K ≤ r−1)**, not P(K ≤ r): 0.000 = P(K≤1), 0.332 ≈ P(K≤2)=0.335,
0.790 ≈ P(K≤4).

## 3. Detected mechanism

`TswRotationService.recordSuccessfulUse` increments `User.tswUseCount` on **every**
successful DCAS completion, and rotation is forced once `tswUseCount ≥ r`. The
attacker's own successful live authentication is itself a successful DCAS
completion, so **it consumes one rotation slot**. Therefore the attacker's
effective observation budget before rotation is **r − 1**, not r: the attacker
must recover the support within r−1 observed sessions and spend the r-th slot on
the fraudulent auth.

## 4. Corrected formula

> **P(recover before rotation) = P(K ≤ r − 1).**

(At large r the correction is invisible because the recovery CDF is saturated,
which is why r=10 matched the uncorrected prediction.)

## 5. Out-of-sample validation (pre-registered separately, then run)

`preregistration/predictions_phase4.csv`, committed **before** running r ∈ {4,7} — points
NOT used to derive the correction:

| r | corrected predicted = P(K≤r−1) |
|---|---|
| 4 | 0.610 |
| 7 | 0.941 |

Observed values and MATCH/MISMATCH are recorded in `results/comparison_phase4.csv`.

## 6. The predictions generator was non-deterministic — committed values are authoritative

*(Arithmetic of this section re-verified end to end after reviewer round-2 finding 5.8
reported an error in it. One number was wrong and is corrected below; two ratios were
rounded up and are now given exactly. Every figure carries the expression it comes
from so it can be checked in one line.)*

`analysis/make_predictions.py` seeded its Monte-Carlo `sim_K` from Python's
built-in `hash((policy, L, tuple(ms)))`, which is randomized per process
(`PYTHONHASHSEED`). The script was therefore **not reproducible**: re-running it
produced a slightly different `P(K≤r)` each time (reviewer finding N2). The bug is
now fixed — the seed is a SHA-256 digest of the config, so the script is
byte-identical across independent processes (verified: three separate processes,
`P(K≤3) = 0.61079 / 0.61079 / 0.61079`) — but the **committed** pre-registration
values in `preregistration/predictions.csv` and `preregistration/predictions_phase4.csv`
are the **authoritative** record and are **not** regenerated.

That stance is only defensible if nothing can overwrite the record. Until reviewer
round-2 finding 5.1, something could: the `figures:` target of the `Makefile` invoked
`make_predictions.py`, which wrote `results/predictions.csv` in place, so the documented
reproduction command replaced the pre-registration (0.61357 → 0.61079). Closed by:
the record moved to `preregistration/` (byte-identical, blob ids in
`preregistration/README.md`); the generators default to `results/generated/`, refuse to
clobber an existing file without `--force`, and refuse to write under `preregistration/`
under any flag (`analysis/prereg_guard.py`); the `figures:` target no longer calls them.

The practical worry is whether this non-determinism could have flipped any
calibration verdict. It cannot. The Monte-Carlo spread is an order of magnitude
smaller than the binomial CI half-widths that the MATCH criterion uses.

**Spread of the generator (P(K≤3), the M2 curve's most-loaded quantity).** The same
`seed=0, 100 000-trial` P(K≤3) is recorded three times across the package:

| source | P(K≤3) |
|---|---|
| `preregistration/predictions.csv` (`M2_ON_r3`) | 0.61357 |
| `preregistration/predictions_phase4.csv` (`M2_ON_r4`, corrected = P(K≤3)) | 0.60979 |
| `m2_corrected_curve.csv` (r=4, `p_corrected`) | 0.60975 |

Total spread = 0.61357 − 0.60975 = **0.00382** (the fixed deterministic generator
now returns 0.61079, inside this band). MC standard error at n = 100 000 is
√(0.61·0.39/100 000) = **0.001542**, so the spread is 0.00382/0.001542 = **2.48σ**
of sampling noise — real, but tiny relative to the test.

**r = 4 cell (out-of-sample).** Observed 0.648 (324/500), 95% Wilson CI
**[0.605153, 0.688590]** → CI half-width (0.688590 − 0.605153)/2 = **0.0417185**. The
corrected prediction P(K≤3) is 0.60979. Sweeping the prediction across the *entire*
generator spread [0.60975, 0.61357], every value lies inside the CI:

- low end 0.60975 clears the CI floor 0.605153 by **0.004597**
  — *this figure was previously printed as `0.0006`; it was wrong by a factor of 7.7
  and is corrected here (reviewer finding 5.8). The direction of the error was
  conservative — it understated the margin — but it was still wrong;*
- high end 0.61357 sits 0.688590 − 0.61357 = **0.075020** below the ceiling;
- the deterministic re-run 0.61079 clears the floor by **0.005637**.

The MC spread 0.00382 is 0.0417185/0.00382 = **10.92× smaller** than the half-width
(previously stated as "11×"). Verdict = **MATCH** for any point in the band.

**r = 7 cell (out-of-sample).** Observed 0.934 (467/500), 95% Wilson CI
**[0.908760, 0.952622]** → CI half-width (0.952622 − 0.908760)/2 = **0.021931**. The
corrected prediction P(K≤6) is 0.94144. Perturbing it by the same ±0.00382 generator
spread gives [0.937620, 0.945260]; the whole interval sits inside the CI, clearing the
floor by 0.028860 and the ceiling by 0.007362. The MC spread is
0.021931/0.00382 = **5.74× smaller** than the half-width (previously stated as "5.8×").
Verdict = **MATCH** for any point in the band.

Both out-of-sample decisions are invariant to the generator non-determinism; no
MATCH/MISMATCH verdict anywhere in the package changes.

**Full audit of §6 after the recheck** (every number in this section, recomputed):

| quantity | expression | value | status |
|---|---|---|---|
| generator spread | 0.61357 − 0.60975 | 0.00382 | was "0.0038" (rounded) — OK |
| MC standard error | √(0.61·0.39/100 000) | 0.001542 | was "≈0.0015" — OK |
| spread in σ | 0.00382 / 0.001542 | 2.48 | was "~2.5σ" — OK |
| r=4 CI half-width | (0.688590 − 0.605153)/2 | 0.0417185 | was "0.0417" — OK |
| r=4 floor margin | 0.60975 − 0.605153 | **0.004597** | was "0.0006" — **CORRECTED** |
| r=4 ceiling margin | 0.688590 − 0.61357 | 0.075020 | was "far below" — now numeric |
| r=4 ratio | 0.0417185 / 0.00382 | 10.92 | was "11×" — tightened |
| r=7 CI half-width | (0.952622 − 0.908760)/2 | 0.021931 | was "0.0219" — OK |
| r=7 perturbed band | 0.94144 ± 0.00382 | [0.937620, 0.945260] | was [0.93764, 0.94524] — tightened |
| r=7 ratio | 0.021931 / 0.00382 | 5.74 | was "5.8×" — **corrected** (5.8 was rounded from a coarser spread) |
| deterministic re-run | SHA-256-seeded `sim_K` | 0.61079 (3/3 processes) | verified |
