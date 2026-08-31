# Model corrections and parameter reconciliations

1. §1–§5 — M2 (TSW rotation) collector: pre-registered P(K≤r) -> corrected P(K≤r−1).
2. §6 — the predictions generator was non-deterministic; committed values are authoritative.
3. §7 — `T_rtt` / `N_A3`: two undeclared measurements reconciled.
4. §8 — A2 window budget: `N_window = T_window / max(T_delivery, T_rtt)`.
5. §9 — that budget MEASURED (Experiment C): the per-sample cost is a sum of legs, not a
   max. Measured 1918 vs computed 6914 on the local relay; measured 41 vs computed 42 on
   the public one. The ω = 1700 local cell falsifies the pre-registered P.

---

## How each of these models died — read this before quoting a count of them

Four pre-registered models in this package did not survive. **They did not fail in the
same way, and reporting them as one list of four overstates the second one.** Three were
contradicted by an observation. One was found by reading the code, while every cell that
bore on it was scoring MATCH.

| # | registered model | how it failed | effect of the correction |
|---|---|---|---|
| 1 | M2 collector `P(K ≤ r)` (§1–§5) | **refuted by observation**: r = 2/3/5 followed `P(K ≤ r−1)` | 3 MISMATCH → MATCH; **the only correction with out-of-sample validation** (r = 4, 7) |
| 2 | A2 budget `N = T_window / T_delivery` = 15000 (§8) | **found by code inspection, not by an observation.** All three Experiment-B cells had come back **MATCH** against their registered values. The error — that a sample also costs an HTTP round-trip, which binds once delivery is the faster leg — was found by reading the runner and the model, not by a disagreement in the data | it **turned ω = 1700 from MATCH into MISMATCH** (§8.5). The correction *created* the disagreement; it did not resolve one |
| 3 | A2 budget `N = max(T_delivery, T_rtt)` = 6914 (§9) | **refuted by observation**: capacity measured at 1918, and 38/50 observed against a registered 0.982893 | pre-registered P rejected at p ≈ 4 × 10⁻¹¹ (§9.6) |
| 4 | measured-budget model at N = 2479 (`deviations.md` R8, second operating point) | **refuted by observation**: 32/50 = 0.640 against a registered 0.767453 | MISMATCH; no replacement model is offered and the positive half of the claim is withdrawn |

**Why the distinction is load-bearing.** A model refuted by an observation has been
*tested*. A model retired after a code review has been *re-derived*, and the data that
bore on it was, at the time, agreeing with it. Model 2 is in the second category, and
§8.5 already says the cell in question **could not adjudicate the model at all** — the
Experiment-B runner never enforced a rate, so it measured "does an attacker with 15000
samples win" (yes, trivially) rather than how many samples the attacker gets. Merging
model 2 with models 1, 3 and 4 under one count of "four failed predictions" reads as four
independent empirical defeats. It is three, plus one self-audit — and the self-audit is a
point in the package's favour as *practice* while being the weakest of the four as
*evidence*.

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
  self-penalising — it understated our own margin — but it was still wrong. (The word
  "conservative" was removed from this line deliberately; see §10 for why that word is
  not available to this package.);*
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

A docstring in `attack-harness/analysis/fig6_defenses.py` also quoted `^3284`; it now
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

- `results/tableA1_calibration.csv` — 21 cells (**19 of the 178 pre-registered Phase-3
  cells — 18 RUN + 1 PARTIAL — plus the 2 Phase-4 out-of-sample cells r = 4, 7, which are
  registered in `predictions_phase4.csv` and are not among the 178**; "21 of the 178 were
  run" would be wrong by two). Predictions come from `1/|Ω|` (5 cells),
  the budget-capped form `1−(1−1/24)^3` (1 cell), Monte-Carlo `P(K≤r−1)` / `E[K]`
  (9 cells), controls and exact counts (5 cells), and **one cell whose registered
  prediction *is* `N_A3`-derived**: `shopping_m1p` (`Shopping_new_txn` / A3 /
  PREFIX_SUFFIX L=6 / ω = 24 / M1P_IDEMPOTENT), predicted **1.0** with the recorded
  formula `1−(1−1/24)^3284`, observed 1.0 at N = 300, MATCH — `comparison.csv` names its
  source as that row of `predictions.csv`.

  > **Corrected.** This line read **"Zero cells use an `N_A3`-derived prediction."** That
  > is false: the `shopping_m1p` cell above is scored against a `^3284` prediction, and
  > §7.3 on the page before already says `N_A3` enters 12 rows of `predictions.csv`, one
  > of which is exactly this cell. The error was in the taxonomy, not the arithmetic —
  > the cell had been swept into "controls and exact counts". **The conclusion of §7.4
  > survives unchanged and is now checkable rather than asserted:** at ω = 24,
  > `1−(1−1/24)^3284` and `1−(1−1/24)^3457` are **both exactly 1.0 in float64**, so this
  > one cell's verdict is invariant to which `T_rtt` is used, and 0 of 21 calibration
  > verdicts still change. The right sentence is *"exactly one cell uses an
  > `N_A3`-derived prediction and it is saturated"*, not *"zero do"*.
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
- `figures/fig6_defenses.png` draws the A3/NONE point at ω = 24, which is 1.0 under
  both. Figure unchanged (verified: byte-identical PNG after re-run).

So: 0 of 21 calibration verdicts (the 19 run cells of the 178, plus r = 4 and r = 7),
0 of 6 B-sweep verdicts and 0 of 3 local-relay verdicts change. The single moving number, 0.85519 → 0.86921, appears in no scored
comparison and in no figure.

---

# 8. Post-hoc model correction — A2 window budget (local relay)

**This correction was made AFTER observing the Experiment-B data (post-hoc), and after
the reviewer's round-2 report.** It is not pre-registered, it was not derived blind, and
there is no out-of-sample validation of it. Stated plainly so that the M2 correction in
§1–§5 — which *does* have out-of-sample points — is not confused with this one.

## 8.1 Pre-registered model (before any observation)

Commit `fe0bdb9`, 2026-08-11 21:59:19 (`preregistration/predictions_localrelay.csv`,
generated by `analysis/make_predictions_localrelay.py`):

> Arm A2 / MAILBOX. The attacker samples fresh rules for as long as the TOTP window
> lasts, one sample per challenge delivery:
> **N_window = T_window / T_delivery**, `P_success = 1 − (1 − 1/|Ω|)^N_window`.

With the measured local-relay median `T_delivery = 0.006 s`:
`N_window = 90 / 0.006 = 15000`, giving P = 1.000000 / 1.000000 / 0.999853 for
ω = 24 / 140 / 1700.

## 8.2 Observation (`results/local_relay.csv`)

| ω | trials | successes | P_observed | 95% Wilson CI | pre-registered P | verdict |
|---|---|---|---|---|---|---|
| 24 | 1000 | 1000 | 1.000000 | [0.996173, 1.0] | 1.000000 | MATCH |
| 140 | 1000 | 1000 | 1.000000 | [0.996173, 1.0] | 1.000000 | MATCH |
| 1700 | 300 | 300 | 1.000000 | [0.987357, 1.0] | 0.999853 | MATCH |

## 8.3 Detected error in the model

`N_window = T_window / T_delivery` assumes delivery latency is the only thing that paces
the attacker. It is not. Each sample also costs the attacker one HTTP round-trip to
request the challenge. Once the delivery channel gets faster than the request channel,
**the request channel is the binding constraint** and the formula divides by the wrong
quantity.

That is exactly the regime Experiment B was run in: measured delivery
`T_delivery = 0.006 s`, measured round-trip `T_rtt = 0.0130164 s` (§7). Delivery is
**2.2× faster** than the request it answers, so the pre-registered model credited the
attacker with samples the transport cannot carry.

## 8.4 Corrected model

> **N_window = T_window / max(T_delivery, T_rtt)**

In arm A2 the cost of a sample is one issue round-trip: the rule arrives out of band, by
e-mail, so there is no second oracle read — which is why this is `T_rtt` and not the
`2·T_rtt` used for the A3 oracle attacker.

`N_window = floor(90 / max(0.006, 0.0130164)) = floor(6914.96) =` **6914**, not 15000.

| ω | N=15000 (pre-registered) | N=6914 (corrected) | Δ |
|---|---|---|---|
| 24 | 1.000000 | 1.000000 | 0.000000 |
| 140 | 1.000000 | 1.000000 | 0.000000 |
| 1700 | 0.999853 | **0.982893** | −0.016960 |

Recorded as new columns `N_window_corrected` and `P_predicted_corrected` in
`results/local_relay.csv`. The pre-registered columns are kept unchanged beside them,
and `preregistration/predictions_localrelay.csv` is untouched.

## 8.5 Effect on the verdicts — one flips, and that is the interesting part

Applying the package's own MATCH rule (`ci_low − ε ≤ P_predicted ≤ ci_high + ε`,
ε = 1e−9) to the corrected predictions:

| ω | observed | 95% CI | P corrected | verdict pre-reg → corrected |
|---|---|---|---|---|
| 24 | 1000/1000 | [0.996173, 1.0] | 1.000000 | MATCH → **MATCH** |
| 140 | 1000/1000 | [0.996173, 1.0] | 1.000000 | MATCH → **MATCH** |
| 1700 | 300/300 | [0.987357, 1.0] | 0.982893 | MATCH → **MISMATCH** |

The ω = 1700 cell fails by **0.004464** (0.987357 − 0.982893): the corrected model
predicts fewer wins than were observed. Restoring the cell to its pre-registered
N = 1000 trials would not rescue it — at 1000/1000 the Wilson floor is 0.996173 and the
corrected prediction then misses by 0.013280. Nor is it sensitive to which RTT figure is
used: with the superseded `T_rtt = 0.0137 s`, N = 6569 and P = 0.979042, missing by
0.008315.

The CI rule is not the only way to see it. Exact one-sided binomial probability of the
observed outcome under each model:

| model | P | Pr(300 successes in 300 trials) |
|---|---|---|
| pre-registered, N_window = 15000 | 0.999853 | 0.9569 — unremarkable |
| corrected, N_window = 6914 | 0.982893 | **0.00565** |

So the corrected model is rejected at p ≈ 0.006, not marginally. Had the cell been run at
its pre-registered N = 1000, the same probability would be 3.2 × 10⁻⁸.

**Read this as a result about the experiment, not about the model.** The corrected model
is the one that is right about the deployment; the observation exceeds it because
`attack-harness/analysis/exp_b_localrelay.py` never *enforced* a rate. Its `one_trial`
loop issues `n_window` challenges as fast as 16 worker threads allow, with no per-sample
wait (reviewer round-2, §3.2: *"delay was not applied as an intervention"*). The attacker
in the run was handed 15000 samples by fiat; a real A2 attacker on this transport gets
6914. So the cell measures "does an attacker with 15000 samples win" — answer: yes,
trivially, since 15000 is 8.8× the largest ω tested — and **cannot** adjudicate a model
whose entire content is *how many samples the attacker gets*.

The honest summary sentence: the corrected A2 budget is 6914; the substantive conclusion
at every tested ω is unchanged (P ≥ 0.98, the attacker wins nearly always, and the
protection attributed to challenge-space size does disappear at local-relay latency);
but the MATCH label on the ω = 1700 cell does not survive the correction, because the
experiment never implemented the constraint the model is about.

## 8.6 What is NOT changed by this correction

- `preregistration/predictions_localrelay.csv` — the record. Untouched.
- `results/local_relay.csv` — original columns untouched; corrected columns added.
- `figures/fig4_shopping_feasibility.png` — **at the time of this section** (`d17af73`)
  the model function in `attack-harness/analysis/fig4_shopping_feasibility.py` was
  corrected in code while the figure was **not regenerated**, pending a decision. The only
  visible change would have been the leftmost 0.11 decade of the ω = 1700 curve, which
  flattens instead of rising: at the axis minimum T = 0.01 s, P goes 0.994987 → 0.982896
  (−0.012090). The ω = 24 and ω = 140 curves do not move anywhere on the axis; the marked
  model values at T = 2.131 s do not move (0.83 / 0.26 / 0.02); the annotation's T = 0.05 s
  comparison does not move (0.6532 vs 0.2600); and every assertion against
  `results/shopping_feasibility.csv` still holds, because the smallest tabulated
  T = 0.05 s is above `T_rtt`.

  **Corrected statement — this is no longer the state of the package.** The pending
  decision was taken in a later round and it went the other way. Fig 4 **was regenerated**,
  at commit **`967a78b`** (2026-08-14 00:18:49, *"Fig 4 REBUILT on the measured budget: x
  is now the per-issuance round time"*), and
  `attack-harness/analysis/fig4_shopping_feasibility.py` **was changed** in that commit
  (+163 / −78 lines), together with `figures/fig4_shopping_feasibility.png` and `.pdf`.
  What it draws now is not the §8 model at all: the rebuild moved x from delivery latency
  to the **measured per-issuance round time** of §9, so the figure no longer contains the
  `max(T_delivery, T_rtt)` form this section is about, and the "leftmost 0.11 decade"
  difference described above is moot. It also stopped marking model values and started
  drawing the six *observed* win rates with their 95 % Wilson intervals. Full before/after
  table in `deviations.md` D2, under **Figure status — corrected statement**.

  The claim that survives from this section is the narrow one: **the §8 correction by
  itself never reached a committed figure.** What reached the committed figure is §9.

---

# 9. Post-hoc model correction — the A2 sample budget is a SUM of legs, not a max

**Pre-registered, then measured.** Unlike §8, this section is not a re-reading of an old
run: `preregistration/predictions_rate_enforced.csv` was committed (`07e975c`,
2026-08-13 00:39:03) before Experiment C existed as data, and the correction below is
forced by observations taken afterwards. The correction itself is still post-hoc — it was
derived from these observations and has no out-of-sample validation. Stated plainly so it
is not confused with the M2 correction of §1–§5, which does have one.

## 9.1 Pre-registered model (before any observation)

The corrected A2 budget of §8.4, carried forward unchanged:

> **N_window = floor(T_window / max(T_delivery, T_rtt))**, `P = 1 − (1 − 1/|Ω|)^N_window`

on two already-published measured inputs:

| environment | T_delivery | T_rtt | registered N_window |
|---|---|---|---|
| `local_sink` (loopback SMTP sink) | 0.006 s | 0.0130164 s | floor(90/0.0130164) = **6914** |
| `public_smtp` (smtp.gmail.com:587) | 2.131 s | 0.0130164 s | floor(90/2.131) = **42** |

Registered P: 1.000000 / 1.000000 / 0.982893 (local) and 0.832623 / 0.259979 / 0.024410
(public) for ω = 24 / 140 / 1700.

## 9.2 Observation — STEP A, the budget MEASURED (`results/rate_enforced_windows.csv`)

Experiment B computed this number; Experiment C counts it. One sequential attacker, real
90 s wall-clock windows, the round being `request → wait for delivery → read the rule →
compare`. The wait is imposed by the server, which calls `javaMailSender.send()`
synchronously in the request path; there is no injected sleep anywhere in the runner.

| environment | windows | min | **p50** | p90 | max | registered | p50 / registered |
|---|---|---|---|---|---|---|---|
| `local_sink` | 20 (all valid) | 1585 | **1918** | 1943 | 1996 | 6914 | **0.28** |
| `public_smtp` | 8 valid of 20 | 39 | **41** | 42 | 42 | 42 | **0.98** |

Measured per-round costs, medians across windows:

| environment | T_delivery | T_rtt | T_round (measured) | 90 / T_round |
|---|---|---|---|---|
| `local_sink` | 0.007 s | 0.0164 s | **0.0470 s** | 1916 |
| `public_smtp` | 2.023 s | 0.0169 s | **2.223 s** | 40.5 |

**The model is right in one environment and wrong by 3.6× in the other, and the pattern
says why.**

## 9.3 Detected error in the model

`max(T_delivery, T_rtt)` treats delivery and transport as alternatives, so that whichever
is slower sets the pace. They are not alternatives. The attacker pays, per sample:

1. the issue round-trip — and because `send()` is synchronous in the request path, this
   leg *contains* the delivery latency rather than running beside it;
2. the mailbox read, a second round-trip, which §8.4 explicitly assumed away:
   *"there is no second oracle read"*. There is. The attacker cannot compare a rule it has
   not fetched, and the fetch is not free.

So the per-sample cost is a **sum**, not a max:

| environment | max(T_del, T_rtt) | T_del + T_rtt(issue) + T_rtt(read) | measured T_round |
|---|---|---|---|
| `local_sink` | 0.0130 s | 0.0398 s | **0.0470 s** |
| `public_smtp` | 2.131 s | 2.164 s | **2.223 s** |

When delivery dominates, the sum and the max agree to within a few per cent, because the
two round-trips are noise next to 2.1 s — which is why `public_smtp` matched. When
delivery does *not* dominate, the max keeps only the largest of three comparable terms and
overstates the budget by a factor that is neither small nor constant. The residual between
the three-leg sum and the measured round (0.0398 → 0.0470 s locally) is server-side work
on the issue path that no leg accounts for: rule generation, the DB write and the
challenge-store insert.

**This is the same class of error §8 corrected, one level down.** §8 found that the
pre-registered model divided by `T_delivery` when the transport was slower, and replaced
it with a max. The max was still a lower bound on the true per-sample cost.

## 9.4 Corrected model

> **N_window = floor(T_window / T_sample)**, with `T_sample` **measured end to end**, not
> composed from separately measured legs.

The honest form of this correction is a refusal to compose. A closed form over legs is
what failed twice; a third attempt would fail for the same reason, since the measured
round exceeds even the three-leg sum by 18 % locally. `T_sample` is a property of a
deployment and has to be measured in it. Experiment C measures it: **0.0470 s**
(`local_sink`) and **2.223 s** (`public_smtp`).

| ω | registered N=6914 | measured N=1918 (STEP A) | measured N=2623 (in-cell, §9.6) |
|---|---|---|---|
| 24 | 1.000000 | 1.000000 | 1.000000 |
| 140 | 1.000000 | 0.999999 | 1.000000 |
| 1700 | **0.982893** | **0.676504** | **0.786346** |

## 9.5 Observation — STEP B, the attack AT the measured rate (`results/rate_enforced_attack.csv`)

50 trials per cell, each a real 90 s window, early success ends the window. Scored by the
registered rule (`ci_low − 1e−9 ≤ P_predicted ≤ ci_high + 1e−9`, Wilson 95 %).

| environment | ω | trials | succ | P_observed | 95 % CI | registered P | Δ | verdict |
|---|---|---|---|---|---|---|---|---|
| `local_sink` | 24 | 50 | 50 | 1.000000 | [0.928650, 1.0] | 1.000000 | 0.000000 | MATCH |
| `local_sink` | 140 | 50 | 50 | 1.000000 | [0.928650, 1.0] | 1.000000 | 0.000000 | MATCH |
| `local_sink` | **1700** | 50 | 38 | **0.760000** | [0.625871, 0.857027] | 0.982893 | **−0.222893** | **MISMATCH** |
| `public_smtp` | 24 / 140 / 1700 | — | — | — | — | — | — | **NOT RUN** (`deviations.md` D2) |

The two MATCHes carry no information: at N = 1918 the corrected model *also* predicts
1.000000 and 0.999999, so ω = 24 and ω = 140 cannot separate a budget of 6914 from one of
1918. Only ω = 1700 sits where the two models disagree, and it is the cell that fails.

## 9.6 The failure is not marginal, and the measured budget explains the data

Exact binomial probability of the observed 38/50 under each candidate budget:

| budget | source | P | Pr(X ≤ 38 given n = 50) |
|---|---|---|---|
| N = 6914 | registered, `max(T_delivery, T_rtt)` | 0.982893 | **4.2 × 10⁻¹¹** |
| N = 2623 | measured in-cell (median of trials that ran the full window) | 0.786346 | 0.3775 |
| N = 1918 | measured in STEP A | 0.676504 | 0.1321 (upper tail, Pr(X ≥ 38)) |

The registered model is rejected at p ≈ 4 × 10⁻¹¹. Both measured budgets are ordinary
draws. **The model with a measured budget predicts the data; the model with a computed
budget does not.** That is the result of Experiment C.

> **This sentence does not generalise, and a later run showed that it does not.** It is
> true of *this* cell in *this* session and must be read that way. `deviations.md` R8 re-ran
> the same three loopback cells in a second session against predictions computed from that
> session's **own measured** capacity, and the ω = 1700 cell came out **32/50 = 0.640**
> against a registered **0.767453**, CI [0.501408, 0.758614] — a **MISMATCH**, not rescued
> by the in-cell capacity either (2511 → 0.771791, also outside). So measuring the budget
> instead of computing it is **necessary but not sufficient**: it fixed the model here and
> failed to fix it one session later. Anywhere this section's sentence is quoted, the R8
> second operating point has to be quoted with it.

`N = 2623` is the median issuance count over the 12 trials that ran the full 90 s without
matching, recorded as `N_issuances_median_unsuccessful`. It, not `N_issuances_median`, is
the in-cell capacity: successful trials stop at the first match, so their issuance counts
are draws from a truncated geometric and their median (837.5) measures ω, not the window.
The `P_from_measured_N` column is computed from that truncated median and is therefore
**not** the quantity compared above; the three P values in this table are computed here and
can each be checked in one line.

## 9.7 The measured budget is not one number, and that is itself a finding

STEP A measured 1918 (PREFIX_SUFFIX L=6); the ω = 1700 cell of STEP B measured 2623
(ARBITRARY L=6) in the same environment on the same machine — a factor of 1.37 apart, and
both far below 6914. Candidate causes, none of which this package separates: the segment
policy changes the server-side rule-generation cost; STEP A ran 20 consecutive windows on
one app instance while the ω = 1700 cell restarted the app every 20 trials, so the
never-evicting `RestChallengeStore` was at different depths; and JIT warm-up is visible
inside STEP A itself (window 0 = 1585, thereafter 1825–1996).

The consequence for the manuscript is larger than the discrepancy: `N_window` cannot be
reported as a derived constant of a deployment. Both measured values are consistent with
the observed 38/50 while the computed value is rejected at 4 × 10⁻¹¹, so the conclusion
survives the ambiguity — but any single number quoted for `N_window` needs the
configuration it was measured in attached to it.

**Strengthened since, and the requirement is now stricter than "configuration".**
`deviations.md` R8 found the same cell moving **2.26× across sessions**, which is larger
than this section's 1.37× across configurations, so a quoted `N_window` needs its
**session** attached and not merely its configuration. §10 of this file states the
resulting rule; `deviations.md` R8 carries the measurements and the second operating
point that tests whether the model form survives it.

## 9.8 What this does and does not change in the claims

> **Read §9.8 against `deviations.md` R8 before quoting any of it.** The "Strengthened"
> paragraph below was written when the measured-budget model had been tested in one
> session. It has since been tested in a second, against that session's own measured
> budget, and **rejected** at ω = 1700 (0.640 observed, 0.767453 registered). The
> *deployment-fragility* finding — two and a half orders of magnitude between environments
> — is untouched and rests on measured budgets. The claim that a locally measured budget
> *predicts the win rate* does not survive.

**Strengthened.** K3's substantive claim is now measured rather than computed, in the
regime it was always about. At loopback latency the attacker completes ~1900 samples per
90 s window and wins 50/50 at ω = 24 and ω = 140; on the public relay it completes ~41.
The two-and-a-half orders of magnitude between deployments (§3.4's "deployment fragility"
framing) is intact and now rests on two measured budgets rather than on one measured
latency and an arithmetic step.

**Weakened.** Three things:

1. The A2 budget formula has now been wrong twice, in the same direction, for the same
   reason: it keeps being written as a closed form over legs. §9.4 gives that up.
2. `P = 1 − (1 − 1/ω)^N` at ω = 1700 and local-relay latency is **falsified as
   pre-registered**: 0.982893 predicted, 0.760000 observed, and the model is not rescued
   by the interval. It is rescued by measuring N instead of computing it, which is a
   different and weaker claim.
3. The `public_smtp` arm of STEP B was not run (`deviations.md` D2), so the P side of the
   model is validated only in the environment where the budget is large. In the
   environment where the model's *predictions* are most interesting — 0.83 / 0.26 / 0.02,
   the numbers the manuscript quotes — only the budget (42 predicted, 41 measured) has
   been checked, not the win rate.

   **Amended after the D2 closure run.** The win rates have since been measured — but on
   the loopback sink with the 2.131 s delivery latency *injected server-side* at the same
   `javaMailSender.send()` call site, not on the public relay, which the provider's quota
   still blocks. Observed 0.800 / 0.200 / 0.020 against predictions 0.825 / 0.255 / 0.024
   from a **measured** budget of 41; all three MATCH, and all three of the figure's marked
   values fall inside the intervals. Two qualifications survive and belong with the
   result: the environment is a calibrated substitute of this package's own construction,
   and at n = 50 the ω = 1700 interval admits any budget between 6 and 188, so its 0.02 is
   *consistent with* the model rather than a confirmation of it. Full statement, including
   the validity check the substitution had to pass first, in `deviations.md` D2.
   Sentence (2) above is unaffected: it is about the loopback regime, where the budget is
   large and the pre-registered P was falsified.

**Unchanged.** `preregistration/predictions_rate_enforced.csv` and every other file in
`preregistration/`. The §8 correction stands as written: it was right that the max is
closer than the pre-registered `T_delivery` alone, and right that Experiment B could not
adjudicate the model. It was wrong that the max is the answer.

---

# 10. Which reported values are MEASUREMENTS and which are MODEL-DERIVED

This section exists because the obvious defence of §1–§9 — *"our three model errors were
conservative"* — **is not available to this package, and using it would invert the
argument.** It is written out so that no later draft reaches for it.

## 10.1 Why "conservative" is the wrong word here

"Conservative" means *erring in the direction that weakens our own claim*. Which direction
that is depends on what the claim is:

| a paper that … | a model over-crediting the attacker is … |
|---|---|
| evaluates a **defence** | conservative — the defence is credited with beating a stronger attacker than it faces |
| **reports an attack** — this paper | **inflationary** — the attack is reported as more capable than it is |

This package reports an attack. All three corrections in §1–§9 removed credit the model had
given the attacker, so all three **weakened the package's own claims**:

| # | correction | direction | effect on our claim |
|---|---|---|---|
| M2 (§1–§5) | P(K ≤ r) → P(K ≤ r−1) | attacker had been over-credited | rotation became **more** viable, weakening K5's "rotation is not enough" side |
| §8 | N = T/T_delivery → T/max(T_delivery, T_rtt); 15000 → 6914 | over-credited | P(ω=1700) 0.999853 → 0.982893 |
| §9 | computed budget → **measured** budget; 6914 → 1918 | over-credited | P(ω=1700) 0.982893 → **0.676504** |

So the correct sentence, and the one the manuscript must use, is:

> **The reported success rates are measurements. The corrected models weakened our own
> predictions, they did not strengthen them. The values that remain model-derived are
> upper bounds.**

**Where the word still appears, and why it is left there.** A sweep of the package found
"conservative" in exactly one place in its own prose — §6 of this file, describing an
arithmetic slip that understated *our own* CI margin. That is not the attacker-credit
sense, but the word was replaced anyway ("self-penalising"), so the package's prose no
longer **uses** it. *(It is still **mentioned**, once, in §10.1's own table above, where
the whole point is to name the word and refuse it. The previous wording — "the package's
prose no longer contains it at all" — is contradicted by a `grep -i conservativ` that hits
this very section, so the claim is narrowed from "contains" to "uses".)* It does still appear in `reviewer_report.md` and
`reviewer_report_round2.md`. **Those are deliberately not edited.** A reviewer report is a
record of what a reader said at a point in time; rewriting one to agree with a later
conclusion would be the same category of error as the false fig-4 statement this round had
to correct — and a worse one, because it would be editing someone else's testimony rather
than our own.

Three independent reasons the *remaining* model-derived values are upper bounds and not
point estimates: the read leg is an HTTP oracle rather than a real IMAP poll, so every
measured budget bounds a real A2 attacker's from above (`deviations.md` S4); the injected
delay has none of a real relay's variance and none of its throttling, which is itself a
defence (D2); and every observed win rate in the D2 closure run came in **below** its
prediction (0.800/0.200/0.020 against 0.825/0.255/0.024), which is the direction those two
bounds predict.

## 10.2 The split, file by file

**MEASURED** — a count of events that happened, with its interval. No model stands between
the observation and the number.

| quantity | where | note |
|---|---|---|
| 21 harness cells (**19 Phase-3 + 2 Phase-4**, the r = 4 / r = 7 out-of-sample rows — *this row previously said "21 Phase-3 cells", which is two too many*): **16 rates with Wilson CIs**, **3 means with normal CIs**, **2 exact counts** | `attack_results.csv` | the three means are `obs_to_first_live_auth` (3.44 / 11.963 / 9.163), whose intervals are normal and not Wilson; the two exact counts are `issuances_before_429` (n = 1) and `distinct_rules_from_resend` (n = 11), whose "interval" is the value itself. *(This row previously read "21 … win rates / match rates, with Wilson CIs", which is 5 rows too many; `README.md` and `EVIDENCE_INDEX.md` both state the split correctly.)* |
| B-sweep win rates, B ∈ {1,2,3,5,10,UNLIMITED}, n = 10 000 per cell | `b_sweep.csv` | the package's largest samples |
| Experiment-B win rates, ω = 24/140/1700 | `local_relay.csv` | but see §8.5 — the cell could not adjudicate the model |
| Experiment-C win rates, ω = 24/140/1700, n = 50 | `rate_enforced_attack.csv` | ω = 1700: **0.760**, the falsifying cell |
| the same three cells re-run in a second session, n = 50 | `r8_second_point_attack.csv` | scored against predictions registered from *that session's* own measured N. ω = 1700: **0.640 observed against 0.767453 registered — MISMATCH.** The measured-budget model is rejected at the second operating point (`deviations.md` R8) |
| D2-substitute win rates, ω = 24/140/1700, n = 50 | `injected_delay_attack.csv` | 0.800 / 0.200 / 0.020 |
| window capacity `N_window` (issuances counted in a real 90 s window) | `rate_enforced_windows.csv`, `injected_delay_windows.csv`, `r8_regression_windows.csv`, `r8_second_point_windows.csv` | 1918 / 41 / 4327.5 / 2544 — **and the three loopback values disagree across sessions; that is R8** |
| per-round costs `T_round`, `T_delivery`, `T_rtt` | the same window files | medians over windows |
| `issuances_before_429` (n = 1), `distinct_rules_from_resend` (n = 11) | `attack_results.csv` | measured, but on very small n — `deviations.md` S1 |

**MODEL-DERIVED — upper bounds, not measurements.** Every one of these is a number the
package computed; none is a count of anything.

| quantity | where | status |
|---|---|---|
| every `P_predicted` / `P_predicted_corrected` column | all prediction and observation CSVs | the object under test, never evidence |
| `N_A3 = floor(90/(2·T_rtt)) = 3457` | `predictions_bsweep.csv`, §7 | derived from a measured `T_rtt` whose **raw artefact was never committed** (§7.2) |
| `N_window = 15000` and `N_window = 6914` | §8, `predictions_localrelay.csv`, `predictions_rate_enforced.csv` | both superseded; 6914 is **falsified** at ω = 1700, p ≈ 4 × 10⁻¹¹ (§9.6) |
| the three curves of `fig4` | `fig4_shopping_feasibility.py` | model; only the six drawn points are measured |
| all three curves of `fig5` | `fig5_rotation_viability.py` | **all model as drawn**, and only the PREFIX_SUFFIX L=6 curve has observations *of the drawn quantity* — the six `P(recover before rotation)` points now on the panel. **Corrected:** this cell used to add "and the other two policies were never run at all", which is false. CONTIGUOUS L=10 and ARBITRARY L=10 **were** run, as `collector_M2_OFF` cells: observed E[k] = 11.963 (n = 300, CI [11.190, 12.736], MATCH vs 12.582) and 9.163 (n = 300, CI [8.770, 9.556], MATCH vs 8.9432) — `comparison_phase4.csv`, and `deviations.md` S6 says so in as many words. What was never run at those two policies is the **rotation** quantity `P(K ≤ r−1)` at any r; their E[K] anchor is measured, and the script asserts its own E[K] against `design_space.csv` for exactly those two configurations |
| 4 of the 6 points in `fig6` | `fig6_defenses.py` | the caption says `filled = measured, open = derived`; the A3 point rests on `N_A3` above |
| \|Ω\|, support size, dead characters, H(m) | `design_space.csv` | *neither* — exact arithmetic over the running implementation, emitted by the app at startup. Not a measurement of attacker behaviour and not a model of it |

## 10.3 The one number most often quoted, and what it actually is

The headline triple **0.83 / 0.26 / 0.02** began life model-derived (P at the public-SMTP
round time, from a computed budget). It is now **measured** — 0.800 / 0.200 / 0.020 with
n = 50 each — but measured in a **calibrated substitute environment this package built**,
never on a public relay (D2). Both halves of that sentence have to travel with the number.


---

# 11. One Monte-Carlo quantity, three files - and the one the paper cites

`P(recover before rotation) = P(K <= r-1)` for PREFIX_SUFFIX, L = 6 appears in **three**
files in this package, and the three do not agree to the last digit:

| r | `m2_viability.csv` (`p_recover_before_rotation`) | `m2_corrected_curve.csv` (`p_corrected`) | `tableA1_calibration.csv` (`corrected_prediction`) | spread (max - min) |
|---|---|---|---|---|
| 2 | 0.00000 | 0.00000 | 0.000 | 0.00000 |
| 3 | **0.33619** | 0.33376 | 0.334 | **0.00243** |
| 4 | 0.60979 | 0.60975 | - (its `predicted` is already the corrected model, 0.60979) | 0.00004 |
| 5 | **0.78681** | 0.78592 | 0.786 | 0.00089 |
| 7 | 0.94144 | 0.94081 | - (same, 0.94144) | 0.00063 |
| 10 | 0.99253 | 0.99223 | - | 0.00030 |

**Where the three come from — there are two estimates here, not three.**
`m2_viability.csv` is written by `attack-harness/analysis/fig5_rotation_viability.py`,
which does not restate the model: it imports `sim_K` / `support_size` from
`analysis/make_predictions_phase4.py` and re-runs them at the same seed and the same
**100 000 trials** that produced `preregistration/predictions_phase4.csv`.
`m2_corrected_curve.csv` is `analysis/make_m2_curve.py`'s own separate implementation of
the same simulation, **200 000 trials**, seed 0. The third column is not an independent
estimate at all: `analysis/make_table2.py` reads `m2_corrected_curve.csv` and writes it
into the `note` at three decimals, which
`attack-harness/analysis/make_calibration_tables.py` then parses back out into
`corrected_prediction`. So 0.334 **is** 0.33376 rounded, and 0.786 **is** 0.78592 rounded.
Two Monte-Carlo runs of the same random variable, differing in the third decimal, plus a
rounding of one of them.

**Which is why the canonical file is the one it is.** `m2_viability.csv` carries the
estimator that generated the pre-registered Phase-4 predictions, and it shows: its r = 4
and r = 7 values (0.60979, 0.94144) are **identical** to the registered `predicted` values
of the two out-of-sample cells in `tableA1_calibration.csv`. Quoting it keeps the
manuscript's model numbers and the record's model numbers on one estimator. The two files
are also already tied together in code — `fig5_rotation_viability.py` asserts
`|P_viability(r) − p_corrected(r)| < 0.005` for every r before it writes anything, so the
0.00243 measured here sits inside a bound the pipeline has been enforcing all along.

**The canonical file is `results/m2_viability.csv`.** Every quotation of this quantity in
the manuscript - section 6.4 and Appendix B alike - is taken from it and cited to it. The
other two files stay in the package and are **not** edited: they are what their generators
wrote, and `make_table2.py` / `make_calibration_tables.py` still read them. This section
fixes **which file the prose quotes**, not what any file contains.

**Why the choice cannot move a verdict.** The largest disagreement anywhere in the table
is **0.00243**, at r = 3. The scoring rule is interval containment
(`ci_low - 1e-9 <= P <= ci_high + 1e-9`), and the 95 % Wilson half-width of that same cell
is **0.04114** - the disagreement is **16.9x smaller** than the tolerance it would have to
cross. Cell by cell, with the verdict recomputed from each column independently:

| r | 95 % CI of the observation | half-width | from `m2_viability` | from `m2_corrected_curve` | from `tableA1` |
|---|---|---|---|---|---|
| 2 | [0.000000, 0.007625] | 0.00381 | MATCH | MATCH | MATCH |
| 3 | [0.292140, 0.374422] | 0.04114 | MATCH | MATCH | MATCH |
| 4 | [0.605153, 0.688590] | 0.04172 | MATCH | MATCH | - |
| 5 | [0.752154, 0.823423] | 0.03563 | MATCH | MATCH | MATCH |
| 7 | [0.908760, 0.952622] | 0.02193 | MATCH | MATCH | - |
| 10 | [0.985534, 0.998902] | 0.00668 | MATCH | MATCH | - |

**Six cells, three columns, no disagreement.** The narrowest interval in the set (r = 2,
half-width 0.00381) is also the cell where all three agree exactly, so the tightest
tolerance is never the one under pressure. These are the verdicts of the **corrected,
post-hoc** model against the cells it was derived from; section 5 and `table2_summary.csv`
both mark that fit `counts_as_a_test = no`, and picking a canonical file does not turn it
into a test.

**What this is not.** It is not evidence that either Monte Carlo is converged, and it is
not a claim that 0.33619 is more accurate than 0.33376. The only defect being fixed is
that the manuscript quoted a different one of them in different places, which lets a
reviewer who recomputes one number find a mismatch that means nothing.
