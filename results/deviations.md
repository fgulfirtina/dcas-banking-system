# Deviations from pre-registration

Every place where what was run differs from what is recorded in `preregistration/`.
Created in response to reviewer round-2 finding 5.7 ("undeclared deviation"); the
package claims pre-registration discipline as a contribution, so an undeclared deviation
costs more than the deviation itself.

**Method.** Every observation CSV in `results/` was compared field by field against its
pre-registration file: `b_sweep.csv` vs `predictions_bsweep.csv` (keyed on `B`),
`local_relay.csv` vs `predictions_localrelay.csv` (keyed on `omega`),
`comparison_phase4.csv` vs `predictions_phase4.csv` (keyed on cell), and
`attack_results.csv` vs `predictions.csv` (via `coverage.csv`, all 178 cells). The
scoring code, the runner scripts and the generators were compared against their state at
the pre-registration commit. Everything found is below, including the items that turned
out **not** to be deviations — those are listed too, because "we checked and it was
clean" is only worth something if the check is visible.

Severity: **D** = departure from a registered value; **R** = rule or instrument changed
after registration; **S** = scope/reporting gap (nothing registered was violated, but the
record is thinner than it looks).

---

## D1 — `local_relay.csv`, ω = 1700: N_trials 1000 → 300

| | |
|---|---|
| **Cell** | Experiment B, arm A2, ARBITRARY L=6, ω = 1700 |
| **Registered** | `preregistration/predictions_localrelay.csv`, `N_trials = 1000` (all three cells; `analysis/make_predictions_localrelay.py:41`) |
| **Run** | 300 trials (`results/local_relay.csv`) |
| **Declared before now** | **No.** No note column in the observation file, no entry in `model_corrections.md`. This is the deviation the reviewer found. |

**Rationale.** The ω = 1700 cell costs roughly ω issuances per trial against a store
(`RestChallengeStore`) that never evicts pending challenges, so the cell is ~70× more
expensive per trial than ω = 24 and drives the JVM heap. It was cut to 300 to fit the
run window. This rationale is reconstructed after the fact — it was not written down at
the time, which is precisely the problem.

**Effect on the result: none, and the power is sufficient.**

| | N = 1000 (registered) | N = 300 (run) |
|---|---|---|
| observed | — | 300/300 |
| 95 % Wilson CI at k = n | [0.996173, 1.0] | [0.987357, 1.0] |
| power to reject a true P ≤ 0.99 | 0.99996 | **0.951** |
| verdict vs pre-registered P = 0.999853 | would be MATCH | MATCH |
| verdict vs corrected P = 0.982893 (§8) | would be MISMATCH | MISMATCH |

Both verdicts are the same at N = 300 and N = 1000, so the deviation changes no
conclusion in either direction. It does cost interval width: the CI floor moves from
0.996173 to 0.987357, i.e. the cell can no longer separate P = 0.99 from P = 1.0 as
sharply as registered.

---

## R1 — MATCH rule changed after pre-registration (EPS = 1e-9)

| | |
|---|---|
| **Registered** | `attack-harness/analysis/exp_a_bsweep.py` at commit `9e2b5c4` (Exp A pre-registration): `verdict = MATCH iff lo <= P_pred <= hi` |
| **Run / scored** | at commit `fd7f3b6` (Exp A observations) the rule became `lo - EPS <= P_pred <= hi + EPS`, `EPS = 1e-9`. The same EPS is in `exp_b_localrelay.py` and `rederive_verdicts.py`. |
| **Declared before now** | **No.** The reason is in a code comment; the fact that the scoring rule moved after registration is nowhere in the results. |

**Rationale given in the code.** At `successes == n` the Wilson upper bound is
mathematically exactly 1.0 but evaluates to `1 − 1.1e−16` in float64, which would flip a
genuine MATCH to MISMATCH on a rounding artefact. Verified here:

```
harness.wilson(  300,   300).hi = 0.9999999999999999   (< 1.0)
harness.wilson( 1000,  1000).hi = 1.0                  (exactly 1.0)
harness.wilson(10000, 10000).hi = 0.9999999999999999   (< 1.0)
```

The reviewer could not reproduce it (round-2 §1.3); the float path is n-dependent, which
is why it appears at n = 300 and n = 10000 but not at n = 1000.

**Effect: exactly one row changes class, and it is the headline row.**

| file | cell | verdict without EPS | verdict with EPS | recorded |
|---|---|---|---|---|
| `b_sweep.csv` | B = 1, 2, 3, 5, 10 | MATCH | MATCH | MATCH |
| `b_sweep.csv` | **B = UNLIMITED** | **MISMATCH** | **MATCH** | MATCH |
| `local_relay.csv` | ω = 24, 140, 1700 | MATCH | MATCH | MATCH |

So the "6/6 MATCH" headline of Experiment A depends on a rule edited after the
predictions were committed. The edit is defensible on its merits — 1e-9 is seven orders
of magnitude below the 6-dp reported precision and cannot mask a real gap — but it must
be stated in the paper, and the affected row is exactly the one the reviewer already
flagged as carrying no discriminating power (round-2 §2.3: any model predicting
≥ 0.9997 earns MATCH there).

---

## R2 — Experiment B runner modified after its pre-registration commit

| | |
|---|---|
| **Registered** | `attack-harness/analysis/exp_b_localrelay.py` as of commit `fe0bdb9` (Exp B pre-registration, 2026-08-11 21:59:19) |
| **Run** | a modified version: `one_trial_retry()` added (re-runs a trial up to 4 times on transport failure, with backoff), and `--restart-cmd` renamed `--restart-script` |
| **Declared before now** | **No**, and the modification was still uncommitted when the reviewer looked (round-2 §5.4). It is committed on this branch. |

**Rationale.** A transport failure (socket reset, restart window) is not evidence about
the attacker, so scoring it as a miss would bias downward. Re-running the trial is the
right handling in principle.

**Effect: unquantifiable from the record, and the direction of the risk is known.** A
retry restarts the trial from zero. Retries correlate with long trials; long trials at
ω = 1700 are the ones that consume many issuances, i.e. disproportionately the
*unsuccessful* ones. So the retry logic can bias toward success, and the cell in question
came out 300/300. **The number of retries is not recorded** — `local_relay.csv` has no
`retries` column — so this cannot be bounded from the data now in the package. Adding
`retries` / `errs` / `aborted_runs` columns to both observation files is an open item
(reviewer round-2 §5.11); it is not fixed in this round because it would require re-running.

---

## R3 — the Phase-3 pre-registration is not reproducible by its own generator

| | |
|---|---|
| **Registered** | `preregistration/predictions.csv` (commits `f27599e` → `9e46967`) |
| **Issue** | the generator seeded `sim_K` from Python's per-process-randomised `hash()`, so the committed Monte-Carlo values cannot be regenerated (reviewer N2) |
| **Declared** | Yes — `model_corrections.md` §6, with the full arithmetic showing no verdict depends on it |

Listed here for completeness because it is a defect *of the record itself*, not of a run.
Fixed generator (SHA-256 seed) is deterministic (3/3 processes → 0.61079); the drift
between recorded and deterministic values is tabulated in `preregistration/README.md`.
The committed values remain authoritative.

---

## R4 — `T_rtt` re-measured between phases without declaration

Registered value 0.0137 s (`N_A3 = 3284`) in `preregistration/predictions.csv`;
0.0130164 s (`N_A3 = 3457`) used from Experiment A onward. Full treatment, provenance and
impact analysis in `model_corrections.md` §7. Affects **zero** scored verdicts (0/21
calibration, 0/6 B-sweep, 0/3 local-relay). Declared now.

---

## S1 — the measured quantity is not the registered quantity in three cell families

`preregistration/predictions.csv` registers five metrics: `P_success`,
`E_sessions_to_match`, `P_success_CONTRAST`, `obs_to_first_live_auth`,
`P_recover_before_rotation`. `results/attack_results.csv` reports three metrics that are
**not** among them:

| observed metric | cells | what it does |
|---|---|---|
| `p_per_sample` | 4 rows (PS L=6 A3, ARB L=6, CONT L=8, PS L=6 A2/REAL) | measures the per-sample match probability; the registered `P_success` is then *derived* as `1−(1−p)^N` |
| `issuances_before_429` | 1 row, N = 1 | measures budget enforcement; the registered `P_success` under M1 is derived from B |
| `distinct_rules_from_resend` | 1 row, N = 11 | measures M1' idempotence; the registered `P_success` = 0 is derived from it |

This is not a violation — `coverage.csv` marks these cells `RUN` and its `reason` column
says the registered value was *derived* from the diagnostic. But "RUN" and "derived from
a measurement of something else" are different epistemic states, and the calibration
table does not distinguish them. Three of the 18 `RUN` cells rest on a single N = 1 or
N = 11 observation.

---

## S2 — `local_relay.csv` does not record the arm, defence mode or segment policy

Registered in `preregistration/predictions_localrelay.csv`: `arm = A2`,
`defense_mode = NONE`, and per cell `PREFIX_SUFFIX L=6` / `CONTIGUOUS L=8` /
`ARBITRARY L=6`. **None of these four fields exist as columns in the observation file**,
so it cannot be verified from the record that the runs were made in the registered
configuration — only that `omega` matched. `b_sweep.csv` does carry `arm` and
`defenseMode` and is clean on this point. Reviewer round-2 §5.10. Not fixed here
(adding the columns retroactively would be asserting facts the run did not record);
the runner should emit them next time.

---

## S3 — coverage accounting stops at Phase 3

`results/coverage.csv` has exactly 178 rows, one per row of
`preregistration/predictions.csv`: 18 `RUN`, 1 `PARTIAL`, 159 `DROPPED` (74 of them with
the bare reason `"(time)"`). It does **not** cover the Phase-4 cells
(`predictions_phase4.csv`, 4 cells, all run), Experiment A (`predictions_bsweep.csv`,
6 cells, all run) or Experiment B (`predictions_localrelay.csv`, 3 cells, all run).
Reading `coverage.csv` as the coverage of the whole package understates it by 13 run
cells; reading "178 cells were pre-registered" as the size of the study overstates it by
159. Both numbers belong in the text together.

The single `PARTIAL` cell is `Shopping_new_txn / A3 / PREFIX_SUFFIX L=6 / M1_BUDGET /
P_success_CONTRAST`, reason *"5a: m1_budget enforcement measured at |Omega|=24"*.

---

## Checked and clean — no deviation found

- **Experiment A** (`b_sweep.csv` vs `predictions_bsweep.csv`): all six `B` values
  present; `lockout`, `arm`, `defenseMode`, `omega`, `N` and `P_predicted` reproduce the
  registered values exactly, field by field, on all six rows. The only issue is R1
  above, which is about the scoring rule, not about what was run.
- **Phase 4** (`comparison_phase4.csv` vs `predictions_phase4.csv`): all four registered
  cells run, `predicted` identical to the registered values (0.60979 / 0.94144 / 12.582 /
  8.9432), all four MATCH.
- **Experiment B**, ω = 24 and ω = 140: registered N_trials = 1000, run at 1000.
  T_delivery_median, N_window and P_predicted reproduce exactly on all three rows.
- **Phase 3** (`attack_results.csv` vs `predictions.csv` via `coverage.csv`): the
  collector cells were registered at r ∈ {2, 3, 5, 10} and run at exactly those; no
  observed cell lacks a registered counterpart. `predictions.csv` does not register trial
  counts, so no per-cell N can deviate — which is itself a weakness of the registration,
  not a clean bill of health.

---

## Open items this round did not fix

1. No `retries` / `errs` / `aborted_runs` column in `b_sweep.csv` or `local_relay.csv`
   (R2 cannot be bounded without them).
2. No committed raw artefact for either `T_rtt` measurement — both exist only as a
   literal in a generator header (`model_corrections.md` §7.2).
3. `local_relay.csv` still does not declare arm / defence / policy (S2).
4. Trial counts (`N`) are not part of the Phase-3 registration, so the strongest form of
   this check is unavailable for the 18 Phase-3 cells.
