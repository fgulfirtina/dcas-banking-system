# Model corrections and parameter reconciliations

1. §1–§5 — M2 (TSW rotation) collector: pre-registered P(K≤r) -> corrected P(K≤r−1).
2. §6 — the predictions generator was non-deterministic; committed values are authoritative.
3. §7 — `T_rtt` / `N_A3`: two undeclared measurements reconciled.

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

---

# 7. Parameter reconciliation — `T_rtt` and `N_A3` (declared, was silent)

Reviewer round-2 finding 5.6: the package carried **two** values of the HTTP
round-trip time and therefore two values of the A3 window budget `N_A3`, with no
statement anywhere that the parameter had changed.

## 7.1 Where each value appears

| value | `N_A3` | appears in | provenance |
|---|---|---|---|
| `T_rtt = 0.0137 s` | `floor(90/(2·0.0137)) = 3284` | `analysis/make_predictions.py` (constant + header), and therefore every `^3284` formula string in `preregistration/predictions.csv` (12 rows) | "MEASURED p50 fast HTTP round-trip; **GET /login**, N=100", Phase 3, 2026-07-31 |
| `T_rtt = 0.0130164 s` | `floor(90/(2·0.0130164)) = 3457` | `analysis/make_predictions_bsweep.py` (constant), `preregistration/predictions_bsweep.csv` (`T_rtt_s` column, all 6 rows; `N_A3` column, UNLIMITED row), `attack-harness/analysis/exp_a_bsweep.py` (`--n_a3` default) | "MEASURED single HTTP round-trip, **GET /api/account/balance**, N=100, taken just before this file was committed", 2026-08-11 |

A docstring in `attack-harness/analysis/fig7_defenses.py` also quoted `^3284`; it now
quotes both and says which is which. `results/coverage.csv` refers to `N_A3`
symbolically and needs no change.

## 7.2 Which is correct

**Neither is an error — they are two different measurements**, five and a half weeks
apart, against **two different endpoints**. The −5.0 % move
(`(0.0130164 − 0.0137)/0.0137`) is a re-measurement, not a correction, and it was never
declared. That is the actual defect.

**The current value is `T_rtt = 0.0130164 s`, `N_A3 = 3457`**, for two reasons:

1. it is the later measurement, taken on the same machine and build that ran the only
   live A3 sweep in the package (Experiment A, `results/b_sweep.csv`);
2. it times `GET /api/account/balance` — an authenticated JSON endpoint, which is what
   the A3 attacker's `issue` + `read-rule` round-trips actually are. `GET /login` is an
   unauthenticated HTML page and is the worse proxy.

Everything forward-looking now uses 3457. Exactly one file keeps 0.0137, deliberately:
`analysis/make_predictions.py`, because that script is the generator **of** the frozen
`preregistration/predictions.csv`. Rewriting its constant would make the script claim to
produce a record it did not produce. The constant now carries a comment saying so.

**Gap that remains, stated rather than hidden:** neither RTT measurement has a committed
raw artefact. Both exist only as a literal in a generator header — unlike the delivery
latency, which has `results/local_relay_latency.csv` (n, min, p50, p90, p95, max). Two
numbers that a window budget hangs on should be recorded the same way. Not fixed in this
round; listed in `results/deviations.md`.

## 7.3 What the difference changes — the whole of it, numerically

`N_A3` enters exactly 12 rows of `preregistration/predictions.csv`: `Shopping_new_txn`
and `ResendShopping` at arm A3 with `defense_mode` in {NONE, M1P_IDEMPOTENT}, i.e. the
cells where the M1 budget does not cap the attacker first.
`P = 1 − (1 − 1/ω)^N_A3`:

| ω | rows | P at N=3284 (recorded) | P at N=3457 (current) | Δ |
|---|---|---|---|---|
| 24 | 3 | 1.00000 | 1.00000 | 0.000000 |
| 92 | 3 | 1.00000 | 1.00000 | 0.000000 |
| 140 | 3 | 1.00000 | 1.00000 | 0.000000 |
| 1700 | 3 | 0.85519 | 0.86921 | **+0.014015** |

(The three ω ≤ 140 families are saturated: at ω = 140 the miss probability is
`(139/140)^3284 = 5.9 × 10⁻¹¹`, so the fifth decimal cannot move.)

`E_sessions_to_match = |Ω|` does not involve `N_A3` and is unchanged.

## 7.4 Which results this affects: **none**

Checked against every scored cell in the package:

- `results/tableA1_calibration.csv` — 21 cells. Predictions come from `1/|Ω|` (5 cells),
  the budget-capped form `1−(1−1/24)^3` (1 cell), Monte-Carlo `P(K≤r−1)` / `E[K]`
  (9 cells), controls and exact counts (6 cells). **Zero cells use an `N_A3`-derived
  prediction.**
- `results/table2_calibration.csv`, `results/comparison.csv`,
  `results/comparison_phase4.csv` — same set of cells; no `N_A3`-derived prediction is
  scored anywhere.
- `results/b_sweep.csv` UNLIMITED row already uses 3457, and its verdict is invariant:
  `1−(1−1/24)^3284` and `1−(1−1/24)^3457` are both `1.0` in float64, and the observed
  Wilson interval is [0.999616, 1.0].
- The ω = 1700 A3 row — the only one that moves — is marked `RUN` in
  `results/coverage.csv` with the note *"p_sample measured p = 1/|Omega|;
  P = 1−(1−p)^N_A3 derived"*. It is **derived, not scored**: what was measured is
  `p_per_sample` (0.0006 vs 1/1700 = 0.000588, MATCH), and that measurement contains no
  `N_A3`.
- `figures/fig7_defenses.png` draws the A3/NONE point at ω = 24, which is 1.0 under
  both. Figure unchanged (verified: byte-identical PNG after re-run).

So: 0 of 21 calibration verdicts, 0 of 6 B-sweep verdicts and 0 of 3 local-relay
verdicts change. The single moving number, 0.85519 → 0.86921, appears in no scored
comparison and in no figure.
