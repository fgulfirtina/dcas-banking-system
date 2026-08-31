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
table does not distinguish them.

**How many cells rest on those two tiny observations — recounted, because the number
given here was wrong.** This paragraph used to end *"Three of the 18 `RUN` cells rest on
a single N = 1 or N = 11 observation."* Counted from `coverage.csv` it is **six RUN cells
plus the one PARTIAL cell**, not three:

| resting on | n | coverage cells |
|---|---|---|
| `distinct_rules_from_resend` | 11 | **4 RUN** — `ResendShopping` A1/M1P_IDEMPOTENT, A3/M1P_IDEMPOTENT, A1/BOTH, A3/BOTH (all predicted 0.0) |
| `issuances_before_429` | 1 | **2 RUN** — `Shopping_new_txn` A3/M1_BUDGET and A3/BOTH — **and the single `PARTIAL` cell** |

Counted the other way — as *observations* rather than as coverage cells — the answer is
**two**, the two rows of `attack_results.csv` themselves. No reading of the record gives
three, and the direction of the error was self-flattering: it understated how much of the
coverage table stands on n = 1 and n = 11.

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

## S6 — K1's live measurement was taken with every defence OFF

Not a departure from anything registered — the collector cells were registered and run at
`defense_mode = NONE`, exactly as recorded. It is a **scope limit on the sentence K1 is
allowed to make**, and it is entered here because the claim as previously written outran
the data.

| | |
|---|---|
| **Claimed** | `scoop_check.md` K1 delta: E[k] measured *"in a running implementation, **under live lockout**"* |
| **Recorded** | **every** `CollectorAttacker` row of `results/attack_results.csv` carries `defenseMode = NONE` — `collector_M2_OFF` (PS L=6, CONT L=10, ARB L=10) and `collector_M2_ON_r2/r3/r4/r5/r7/r10`, nine rows, no exceptions |
| **Declared** | Here, and the sentence is narrowed in `scoop_check.md` |

The cells in this package that *did* run with a defence engaged are, in
`attack_results.csv`, **four**: `m1_budget_enforcement`, `m1p_resend_idempotent` and
`shopping_capped` (all three `defenseMode = BOTH`, B = 3, the last observed 0.114), plus
`shopping_m1p` (`defenseMode = M1P_IDEMPOTENT`, N = 300, observed 1.0). Outside that file
there are **five more** in `b_sweep.csv` (B ∈ {1,2,3,5,10}, `defenseMode = M1_BUDGET`),
so **nine in the package**. **None of the nine is a collector cell**, so none of them
measures E[k] or `obs_to_first_live_auth` — which is the whole of what S6 needs.

> **Corrected — same class as the R8 sentence below.** This paragraph used to begin *"The
> three cells in this package that did run with a defence engaged are …"* and then list
> the three `defenseMode = BOTH` cells. The count was produced by dropping the `= BOTH`
> qualifier from a true sentence: `EVIDENCE_INDEX.md` states it correctly ("The **only**
> `defenseMode = BOTH` cells are …") and so does `scoop_check.md`. As written here it
> asserted that only three cells in the whole package ran against any defence, which
> `attack_results.csv` and `b_sweep.csv` both contradict. **S6's conclusion is untouched**
> — it turns on none of them being a collector cell, and none of them is.

**Corrected wording, which the data does support:** the E[k] values 3.44 / 11.963 / 9.163
were *"measured in a live implementation with the defence mechanisms disabled"*. Live is
correct; under-lockout is not. Two of the three cells (CONT L=10, ARB L=10) are still
pre-registered in `predictions_phase4.csv`, and all three still MATCH their analytic E[k]
(3.50 / 12.582 / 8.9432) — the narrowing costs the claim nothing except the word that was
not earned.

**What is therefore untested:** whether attempt-lockout changes the observation cost of
the collector attacker at all. K2 shows issuance accounting and attempt lockout are
separable controls; nothing in the package measures the collector under either one.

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
5. **No committed artefact for `appC_pub_ps6.log`** (D2's quota evidence) or for the boot
   procedure D2/R8 call `restart_env.sh`. Neither has ever been in this repository — `git
   log --all --diff-filter=A` shows no `.log` and no `.sh` file has ever been added — and
   the app writes to stdout with no logging destination configured, so no copy survived.
   Both are now labelled in place as testimony rather than artefact. *(Found in the final
   review round, by checking the package's own prose against git.)*
6. **`send_failures` is not recorded for any STEP B attack cell.** The runner prints the
   count and does not write it; only the window files carry the column. The claim that it
   was zero in the D2 closure cells has been withdrawn (D2 STEP 3).
7. Host state is recorded from the R8 second-operating-point run onward
   (`host_*` columns). Every earlier run carries `unrecorded` in those columns and cannot
   be reconciled with a later one except through the columns that *were* written.

---

# Experiment C (rate-enforced A2 delivery latency)

Registered in `preregistration/predictions_rate_enforced.csv`, commit `07e975c`
(2026-08-13 00:39:03), with the runner committed in the same commit and one amendment at
`f737f81` before any observation existed. Observations: `results/rate_enforced_windows.csv`
(STEP A) and `results/rate_enforced_attack.csv` (STEP B).

A later run, registered separately in `preregistration/predictions_injected_delay.csv`
(`740dd2d`), substitutes for the `public_smtp` STEP B cells that were never run;
observations in `results/injected_delay_windows.csv` and
`results/injected_delay_attack.csv`. It is a **calibrated substitute, not a public-relay
measurement** — see D2 below, and R8/R9 for the instrument and file-format changes it
brought.

## D2 — `public_smtp` STEP B: 50 trials/cell registered, **0 run** (all three cells)

| | |
|---|---|
| **Cells** | Experiment C STEP B, `public_smtp`, ω = 24 / 140 / 1700 |
| **Registered** | `N_trials = 50` per cell (`predictions_rate_enforced.csv`) |
| **Run** | **none of the three**. `results/rate_enforced_attack.csv` contains the three `local_sink` cells only. |
| **Declared** | Here, and in `model_corrections.md` §9.5 and §9.8. |

**Cause.** The `public_smtp` environment sends real mail through smtp.gmail.com:587 with
the credentials shipped in `application.properties`. `JavaMailSenderImpl` opens a new
connection and re-authenticates for **every message**. The provider enforces a daily cap;
this session hit it twice, and the second time was read off the app log at the time
(`appC_pub_ps6.log`):

> **NOT VERIFIABLE FROM THE RECORD — corrected in the final review round.** This block
> was, and is, a transcription made while the run was live. **`appC_pub_ps6.log` was
> never committed**: `git log --all --diff-filter=A` shows no `.log` file has ever
> entered this repository, and the file is not on disk. The app writes to stdout and no
> logging destination is configured, so the only copy was the operator's console
> redirect. The reviewer independently reported being unable to find it. The quota bind
> itself is corroborated by evidence that **is** in the record —
> `rate_enforced_windows.csv` windows 10–19 carry non-zero `send_failures` and the
> summary jumps from p50 = 41 to p50 = 70 once they are admitted (D3) — but the
> per-minute figures below are **testimony, not artefact**, and must be read as such.

```
11:14 – 11:29   ~27 messages/min delivered, 435 delivered in total, 2 failures
11:30           17 delivered, 16 failed
11:31 – 11:45   0 delivered, ~72 failed per minute, MailAuthenticationException
```

A probe at 11:48 (3 issuances) produced 5 further failures, so the block was still in
force when the session ended. The first attempt the previous night had failed the same
way after ~114 messages, at a moment when two attacker processes briefly overlapped and
doubled the connection rate (see R6).

**Why the cells were not run anyway.** STEP B in this environment costs roughly
18 + 42 + 42 ≈ 102 messages per trial across the three cells (ω = 24 exits early at the
first match; ω = 140 and ω = 1700 mostly run the full 42-issuance window). Against a cap
of ~500/day, even `N_trials = 4` would consume the entire daily budget and produce a
Wilson interval far too wide to separate 0.83 from 0.26. The registered stopping rule
anticipated a quota bind and permitted a **reduction**; the bind turned out to be total
rather than partial, which the rule did not anticipate, so it is recorded as a departure
rather than as an exercise of the rule.

**Why no data was recorded instead of degraded data.** When a send fails, the challenge is
still minted and stored, and the attacker still reads the rule — but no e-mail was
delivered, so the round is not an A2 round at all, and it completes in ~0.8 s instead of
~2.2 s. Contaminated trials therefore over-count samples and bias **towards** success,
which is the direction that would manufacture a positive result. Recording them would have
been worse than recording nothing.

**Effect.** The P side of the A2 model is validated only in `local_sink`, where the budget
is so large that two of three cells cannot discriminate. In `public_smtp` only the budget
was measured (STEP A: 42 registered, 41 observed); the predicted win rates 0.83 / 0.26 /
0.02 — the numbers the manuscript quotes — remain **unmeasured** on a real public relay.
This was the largest open item Experiment C left; what follows narrows it without
removing it.

### D2 status: **partially closed** by a calibrated substitute — read the limitation first

The three win rates have now been measured, but **not** in `public_smtp`. They were
measured on the loopback sink with the delivery latency **injected artificially**, and
that is a weaker thing. What the substitution does and does not buy is set out below;
the one-line version is that the *mechanism* is real and the *latency source* is
simulated, so this is evidence about the model at 2.131 s, not evidence about Gmail.

**The instrument.** A new knob, `dcas.experiment.mail-send-delay-ms`, blocks
**synchronously inside `javaMailSender.send()`**, in the request path, at
`EmailService.sendEmail` — the same call site whose wall time
`TransferRestController` already logs as `DCAS_EMAIL_SEND_MS`, and the same marker the
public p50 = 2.131 s was measured with. The message is still handed to the loopback sink
afterwards, so the round remains a genuine A2 round: challenge minted, mail delivered,
rule read out of band, compared. There is **no sleep on the attacker side** — a fake
delay there would have reproduced Experiment B's defect (§8.5) in a new place. Default is
0, so every earlier environment and production are behaviourally unaffected; the delay
applies to all mail the app sends (including the registration welcome mail), exactly as
the real Gmail path did, and that traffic is outside the timed window either way.

**Why this is a simulation and not a measurement.** The delay is a `Thread.sleep`. It
reproduces the *duration* and the *position* of the blocking leg, not its cause: no TCP
connect, no STARTTLS handshake, no AUTH, no provider-side queueing, and none of the
variance those contribute. Any effect of the real relay that is not "the request path
blocks for ~2.1 s" is absent by construction.

**STEP 1, the validity check — run before anything was predicted or attacked.** If the
injected path did not reproduce the real path's *capacity*, the experiment would have had
no standing and the attack would not have been run. 20 real 90 s windows,
`results/injected_delay_windows.csv`:

| | windows | min | **p50** | p90 | max | send failures | T_round median |
|---|---|---|---|---|---|---|---|
| injected delay (this run) | 20 (all valid) | 40 | **41** | 41 | 41 | 0 | 2.239 s |
| real `public_smtp` (D3) | 8 valid of 20 | 39 | **41** | 42 | 42 | 0 | 2.223 s |

The medians are **identical** (41), the injected band lies inside the measured one, and
the per-round cost agrees to 0.7 %. The injected spread is *tighter* (40–41 vs 39–42)
because a `Thread.sleep` has none of Gmail's variance — the one visible signature of the
simulation, and it is in the direction of understating variability, not of inflating the
attacker. Measured delivery median is 2.146 s against the injected 2.131 s (the ~15 ms
residue is the real sink dialogue) and against the real path's 2.023 s. **Check passed.**

**STEP 2, pre-registration.** `preregistration/predictions_injected_delay.csv` and
`.md`, committed at `740dd2d` — after STEP 1, and **before a single attack trial
existed**. N is the **measured** median 41, not a closed form: §9.4 gave up composing the
budget from legs, and re-deriving it here would have repeated the error the experiment
exists to report. Registered P = 0.825345 / 0.254655 / 0.023836.

**STEP 3, the attack.** `results/injected_delay_attack.csv`, 50 trials per cell as
registered, real 90 s windows, early success ends the window, scored by the package's own
rule (Wilson 95 %, ε = 1e−9):

| ω | trials | succ | P_observed | 95 % CI | P_predicted | Δ | verdict |
|---|---|---|---|---|---|---|---|
| 24 | 50 | 40 | 0.800000 | [0.669626, 0.887564] | 0.825345 | −0.025345 | MATCH |
| 140 | 50 | 10 | 0.200000 | [0.112436, 0.330374] | 0.254655 | −0.054655 | MATCH |
| 1700 | 50 | 1 | 0.020000 | [0.003539, 0.104957] | 0.023836 | −0.003836 | MATCH |

`errs = 0` in all three cells; each ran on its **first** attempt, so no cell was
discarded and the integrity gate never fired. (This sentence used to add
"`send_failures = 0` in all three cells". **Not verifiable from the record and therefore
withdrawn:** `injected_delay_attack.csv` has no `send_failures` column — the STEP B runner
prints the count to the console but does not write it, and the console output was not
committed. `send_failures = 0` *is* recorded, per row, for all 20 STEP 1 windows in
`injected_delay_windows.csv`; for the attack cells it is **unrecorded**.) All three observed rates sit
**below** their predictions, i.e. the model continues to over-credit the attacker, the
same direction as §9 and S4. `N_issuances_median_unsuccessful = 41` in all three cells —
the in-cell capacity reproduces STEP 1's 41 exactly, which is the internal consistency
§9.7 could **not** obtain in the loopback regime (1918 vs 2623 there).

**How much these three MATCHes are worth — stated because 50 trials is not many.** A
MATCH at n = 50 is a weak test, and the package has already been criticised for reporting
one without saying so (round-2 §2.3, `deviations.md` R1). Inverting each interval back
to a sample budget:

| ω | CI on P | budgets N consistent with that CI | measured N |
|---|---|---|---|
| 24 | [0.669626, 0.887564] | 26 – 51 | 41 |
| 140 | [0.112436, 0.330374] | 17 – 56 | 41 |
| 1700 | [0.003539, 0.104957] | **6 – 188** | 41 |

So ω = 24 constrains the budget to roughly −37 % / +24 % of the measured 41 (26–51) and
ω = 140 to −59 % / +37 % (17–56) — *the text here previously compressed both to "within
roughly ±30 %", which is true of neither and nearly twice too tight for ω = 140* — while
**ω = 1700 constrains almost nothing** — at one success in fifty, any
model predicting between 0.004 and 0.105 earns MATCH there. The 0.02 cell should be
reported as *consistent with*, never as *confirming*. Separating 0.024 from, say, 0.10
needs on the order of several hundred trials at ~93 s each, which is a run of days, not
hours.

**What this changes for the manuscript.** The three values the figure carried at
T = 2.131 s when this section was written — 0.83 / 0.26 / 0.02, whose exact model values
are 0.834279 / 0.261218 / 0.024544 — **all three fall inside the measured Wilson
intervals**, as do the originally registered `public_smtp` predictions computed from
N = 42 (0.832623 / 0.259979 / 0.024410). They may therefore be described as *supported by
measurement in a calibrated substitute environment*. They may **not** be described as
measured on a public relay.

**Figure status — corrected statement.** This paragraph originally read *"the figure is
not regenerated here pending a decision (§8.6 keeps the same stance), and nothing in
`attack-harness/analysis/fig4_shopping_feasibility.py` was touched."* That was true when
it was written (`2a162c6`, 2026-08-13) and it stopped being true the next day. **The
decision it was pending went the other way in a later round.** Fig 4 was rebuilt at
commit **`967a78b`** (2026-08-14 00:18:49, *"Fig 4 REBUILT on the measured budget: x is
now the per-issuance round time"*), which changed
`attack-harness/analysis/fig4_shopping_feasibility.py` (+163 / −78 lines) and rewrote
both `figures/fig4_shopping_feasibility.png` and `.pdf`. What changed in that commit:

| | before `967a78b` | after `967a78b` |
|---|---|---|
| x axis | challenge **delivery** latency `T_delivery` | **measured per-issuance round time** `T_round` (§9.4) |
| model drawn | `P = 1−(1−1/ω)^(90/max(T, T_rtt))`, the §8.4 max | `P = 1−(1−1/ω)^floor(90/T_round)`, drawn as the step function `floor()` makes it |
| observations drawn | **none**; three *model* values marked at T = 2.131 s (0.83 / 0.26 / 0.02) | **six measured points** with 95 % Wilson intervals, every value read from the observation CSVs at run time |
| files read | `shopping_feasibility.csv` only | + `rate_enforced_windows.csv`, `rate_enforced_attack.csv`, `injected_delay_windows.csv`, `injected_delay_attack.csv` |
| reference lines | "production relay" band + "measured (public SMTP)" at 2.131 s | the two **measured** round times: loopback 0.046964 s and the substitute's 2.238853 s |
| `#`-banner filter (R9) | absent | added here (see the correction inside R9 below) |

So the honest statement is: **the figure was not regenerated in the round that took the
D2 decision, and it was regenerated in the following round on the corrected, measured
model.** The numbers above are the numbers it now draws; the three win rates it marks on
the right-hand line are the *observed* 0.800 / 0.200 / 0.020 of STEP 3, not model values.

**And it was changed once more, in the final review round, on two defects the rebuild did
not fix.** (a) The right-hand line still said "public SMTP rate" over three points that
come from an injected `Thread.sleep`; the word *simulated* appeared nowhere on the panel,
only in the script's docstring, and a reviewer does not read docstrings. It is now dashed,
says "simulated public SMTP rate (2.24 s/round) — injected delay, not a public relay
(D2)", and its markers are drawn hollow against the filled real-latency markers.
(b) All three loopback markers shared one x — the STEP A median — although the three cells
are three different segment policies and §9.7 measured capacity moving 1.37× across
exactly that axis. Each point now sits at its own cell's measured round time, and the
ω = 1700 marker moves from 0.046964 s to 90/2623 = 0.034312 s. Its residual goes from
**+0.083877 (above the curve)** to **−0.026346**, so every residual that can carry a sign
is now negative — the direction S4 predicts. *(Precisely: the four unsaturated points are
−0.026346, −0.017749, −0.049266 and −0.003261; the two saturated loopback cells observed
50/50 against a model of 1.000000 and 0.999999, i.e. residuals of 0.000000 and +0.000001.
"Every residual is negative" was written over those two; they are not negative, they are
saturated, and a saturated cell cannot exhibit the direction S4 predicts either way.)* Nothing about the data changed; the marker had been
in the wrong place. The substitution qualification is unchanged by either round of edits.

**What remains open.** A real `public_smtp` STEP B is still unrun and still blocked by the
same quota; nothing here tests the provider's own behaviour under sustained attack load
(queueing, throttling, latency drift under contention, or the block itself, which is a
defence the substitute cannot exhibit). D2 is therefore recorded as **partially closed**:
the win rates are no longer model-only, but the environment that produced them is one
this package built, not one it found.

## D3 — `public_smtp` STEP A: 20 windows registered, 20 run, **8 valid**

| | |
|---|---|
| **Registered** | 20 windows of 90 s (`N_windows_step_a = 20`) |
| **Run** | 20 windows, all written to `results/rate_enforced_windows.csv` |
| **Usable** | **8** (windows 0–6 and 8, `send_failures = 0`) |
| **Declared** | Here. |

Windows 0–9 ran before the provider cut off; windows 10–19 ran entirely inside the block.
The contaminated windows are **kept in the file, not deleted**, with their
`send_failures` counts, because that column is exactly the audit device reviewer round-2
§5.11 asked for and the failure is a property of the environment rather than an operator
error.

**Validity rule, fixed after the failure and before the summary was computed:** a window
counts iff `send_failures == 0`. This rule was not pre-registered — nothing anticipated
that the relay would stop relaying — so it is declared here as a post-hoc rule.

**The rule changes nothing.** Windows 7 and 9 have exactly one failed send each out of
~42, and the block is otherwise all-or-nothing:

| subset | n | min | p50 | p90 | max |
|---|---|---|---|---|---|
| `send_failures == 0` (8 windows) | 8 | 39 | **41** | 42 | 42 |
| windows 0–9, i.e. everything before the cutoff | 10 | 39 | **41** | 42 | 42 |
| all 20 windows (includes the block) | 20 | 39 | 70 | 110 | 110 |

The first two rows are identical; only admitting windows that delivered nothing moves the
summary, and it moves it to a number (110) that measures the provider's rejection latency
rather than its delivery latency. `local_sink` needed no such rule: 20 of 20 windows have
`send_failures = 0`.

## R5 — STEP A runner changed after the pre-registration commit, before any observation

| | |
|---|---|
| **Registered** | `attack-harness/analysis/exp_c_rate_enforced.py` at `07e975c` |
| **Changed** | at `f737f81`, still before any observation existed |
| **Declared** | in the commit message at the time, and here |

`run_window()` ended the window at the first rule match. That is correct for STEP B — the
attacker has won — but it would have destroyed STEP A, which measures the window's
*capacity*: at ω = 24 the first match arrives after ~24 samples, so STEP A would have
reported ~24 issuances per window in both environments, a draw from a geometric
distribution presented as a rate, and close enough to the `public_smtp` prediction of 42 to
look like a confirmation. The fix adds `stop_on_hit`; STEP A passes `False` and still
computes the match, because the comparison is part of the round being timed.

No registered value, cell, trial count, scoring rule or stopping rule changed. Recorded
because reviewer round-2 §5.4 caught Experiment B's runner being modified after its
pre-registration commit, and the remedy for that is disclosure, not silence.

## R6 — the first `public_smtp` attempt was discarded in full

The first STEP A attempt on `public_smtp` (2026-08-13 00:41–00:45) produced four window
rows that are **not** in the observation file. Cause: the run was started with `nohup` in a
shell that then exited, the process survived, and a second run was started against the same
server. Two attacker processes then contended for one app **and** doubled the SMTP
connection rate, after which the provider refused AUTH for the rest of that attempt. The
rows are contaminated twice over — by server contention and by non-delivery — and one of
them (`window 0`, 91 issuances, 153 send failures) would have overstated the measured
budget by more than 2×.

All four rows were deleted before the environment was re-run from scratch, and the deleted
values are listed here so the deletion is auditable rather than invisible:

| window | issuances | send_failures | err |
|---|---|---|---|
| 0 | 91 | 153 | — |
| 1 | 111 | 223 | — |
| 2 | 5 | 11 | `issue:ConnectionResetError` |
| 3 | 67 | 132 | `issue:ConnectionResetError` |

One earlier window (42 issuances, 0 send failures, delivery median 1.874 s) was also
discarded although it was clean and was taken after the R5 fix. It was the only window the
orphaned process completed before its shell exited, and the file was deleted so that the
environment could be re-run as one uninterrupted 20-window process rather than stitched
together from two. Its value — 42 — is the pre-registered prediction exactly, and agrees
with the re-run's p50 of 41; discarding it cost the record nothing and is disclosed here
rather than left as a gap in the window indices.

The re-run used a single attacker process throughout, which is now written into the run
scripts as a constraint.

## R7 — one `local_sink` cell was aborted by the integrity gate and re-run whole

The ω = 140 cell did not complete on its first attempt. One trial raised `JSONDecodeError`
because the app had exhausted its Hikari connection pool shortly after a restart
(`Connection is not available, request timed out after 100160ms`), which sets `errs = 1`
and would have made the integrity gate refuse to write a row (`errs > 0` → `sys.exit(2)`).
To be exact about what actually ended it: the attempt was **terminated by the operating
environment** — the session running it was suspended — before it reached that gate. Either
way no row was written and none could have been.

The cell was re-run **in its entirety** on a healthy server and completed 50/50 with
`errs = 0`. Whole-cell re-runs cannot bias which trials survive, unlike the per-trial retry
of Experiment B (R2), which restarted individual failed trials and correlated with the long
— i.e. unsuccessful — ones. No per-trial retry exists in the Experiment C runner.

Attempt counts, in answer to reviewer round-2 §5.11 (*"a policy of recording only clean
runs cannot be audited without saying how many dirty runs there were"*):

| cell | attempts | discarded | recorded |
|---|---|---|---|
| `local_sink` ω = 24 | 1 | 0 | 1 |
| `local_sink` ω = 140 | 2 | 1 (trial error + terminated) | 1 |
| `local_sink` ω = 1700 | 1 | 0 | 1 |
| `public_smtp` ×3 | 0 | — | 0 (D2) |
| injected delay ω = 24 / 140 / 1700 | 1 each | 0 | 1 each (D2 closure) |
| injected delay STEP 1 (20 windows) | 1 | 0 | 1 |

STEP A was run once per environment; no STEP A window was re-run, and the only STEP A rows
ever discarded are the **five** of R6 — the four contaminated rows of the orphaned-process
attempt **and** the one clean 42-issuance window discarded with them so the environment
could be re-run as a single uninterrupted process. *(This sentence said "the four of R6"
until this round; R6, forty lines above it, discards five and says so explicitly. The
fifth is the one whose discarding cost the record nothing and is the more interesting of
the two facts, so dropping it from the count was the wrong direction to round in.)*

## R8 — the system under test was modified for the D2 closure run

| | |
|---|---|
| **Changed** | `EmailService.sendEmail` now calls `injectMailSendDelay()` immediately before `javaMailSender.send()`; `DcasExperimentProperties` gains `mailSendDelayMs` (`dcas.experiment.mail-send-delay-ms`) |
| **Commit** | `9ce71f8`, together with the STEP 1 validity observations |
| **Declared** | Here, and in D2 above |

Every earlier Experiment-C number was produced by a **different binary**. The change is
additive and defaults to `0`, so no earlier environment changes behaviour, but the jar
that ran the injected-delay cells is not the jar that ran `results/rate_enforced_*.csv`
and the two were not run against each other. The honest statement is that the default
path is unchanged *by construction and by inspection*, not that it was re-measured: no
regression run of the `local_sink` or `public_smtp` cells was made on the new build.

The knob is an **experiment instrument, not a defence and not a finding**. It exists to
substitute for an environment the provider's quota made unrunnable, and any result taken
with it non-zero must carry that qualification (D2).

### R8 status: the regression was run. **The binary is exonerated; R8 stays OPEN.**

Observations: `results/r8_regression_windows.csv` (8 rows, both binaries, `binary` and
`jar_sha256` columns identify which produced which). The cheapest Experiment-C cell was
chosen: STEP A `local_sink`, PREFIX_SUFFIX L=6, ω = 24, 4 × 90 s windows, run with the
committed runner unmodified (`exp_c_rate_enforced.py windows`), the same boot procedure,
the same loopback sink, the same DB container, `mail-send-delay-ms=0`.

> **Corrected in the final review round.** This sentence used to say "the same
> `restart_env.sh` boot". **That script was never committed** — `git log --all
> --diff-filter=A` shows no `.sh` file has ever entered this repository, and none is on
> disk. The boot was an operator procedure, not a versioned artefact, so "the same boot"
> is a claim about what the operator did and **cannot be verified from the record**. The
> parts of the boot that *are* verifiable are the ones the observation files carry:
> identical `policy` / `L` / `omega` / `arm` / `defense_mode` columns, `mail_send_delay_ms
> = 0`, and the `jar_sha256` that identifies each binary. Everything else about the boot
> is undocumented, and that is itself part of what R8 is about.

Because the first result did not reproduce the recorded numbers, a **control** was added
that the task did not ask for and the finding needs: the pre-knob binary was rebuilt from
commit `f106ef1` (the commit before `9ce71f8`; verified by inspection of the jar —
`injectMailSendDelay` absent from `EmailService.class`, `mailSendDelayMs` absent from
`DcasExperimentProperties.class`) and run through the **same four windows on the same
host within the same hour**.

| run | binary | issuances per 90 s window (4 windows) | p50 | `T_round` p50 | `T_delivery` p50 | `T_rtt` p50 |
|---|---|---|---|---|---|---|
| recorded Experiment C | pre-knob, 2026-08-13 ~00:45 | 1585 · 1825 … 1996 (20 windows) | **1918** | **0.046964 s** | 0.007 s | 0.0164 s |
| R8 regression | **new**, `mail-send-delay-ms=0` | 3770 · 4224 · 4431 · 4460 | **4327.5** | **0.020813 s** | 0.003 s | 0.0075 s |
| R8 control | **old**, pre-knob, same hour | 3686 · 4275 · 4416 · 4394 | **4334.5** | **0.020772 s** | 0.003 s | 0.0075 s |

**What matches.** New binary vs old binary, same host, same hour: p50 4327.5 vs 4334.5, a
difference of **7 issuances = 0.16 %**, against a window-to-window spread of 690 in the
same four windows. `T_round` differs by 41 µs (0.2 %). The two are indistinguishable, so
the knob **does not affect the default path** — that is now measured, not merely inspected,
and it is the specific question R8 was raised to answer.

**What does not match, and it is not small.** Neither binary reproduces the recorded
Experiment-C capacity: today's windows carry **2.26× more issuances** (4327.5 vs 1918) at
**0.44× the round time** (0.0208 s vs 0.046964 s). The comparison against the committed
numbers therefore **fails**, and R8 cannot be closed on the strength of a regression run.

**The difference is the host, not the software, and the evidence for that is in the legs.**
`T_rtt` — the attacker's HTTP round-trip, which never touches the mail path, the sink or
the knob — fell from 0.0164 s to 0.0075 s, by the same factor as delivery (0.007 → 0.003 s).
A change confined to `EmailService` cannot speed up an HTTP GET. Both legs moving together
is a machine-state difference: the recorded run was made at the end of a ~12 h continuous
experiment session on a laptop with a known thermal problem, after hours of sustained
90 s-window load; these windows were run on a cold machine. Two further uncontrolled
differences, stated rather than argued away: the SMTP sink ran with per-message logging
(`--log smtp_sink_msgs.log`, a 42 MB file by the end) during Experiment C and without it
here, and the Postgres container had been stopped and restarted between the two runs.
Neither explains a fall in `T_rtt`.

**Consequence, which is larger than the regression itself.** This is §9.7 again, with a
bigger coefficient: the same cell, the same code, the same machine, **2.26× apart across
sessions**, where §9.7 measured 1.37× across configurations within one session. The
package's rule that `N_window` must be measured *per deployment* is not strong enough —
it must be measured *per run*, and any quoted capacity needs its session attached, not
just its configuration. The Experiment-C conclusions are unaffected in direction: every
one of them compares a measured budget against a computed one **within** a single session
— and that "within a single session" is doing all the work, because the closed form has to
be recomputed per session too. On the cold host `T_rtt` falls to 0.0075 s, so the closed
form there predicts `floor(90/0.0075)` = **12000** against a measured 4327.5: the gap
**widens**, 3.60× → 2.77×. *(This sentence used to say a faster host "only widens the gap
between the measured budget and **the 6914** the closed form predicts". Against that fixed
constant it is the opposite of true and the table four paragraphs above says so: 1918 vs
6914 is a gap of 4996, while 4327.5 vs 6914 is 2586.5 — the faster host **halves** it.
6914 is session 1's closed form and does not travel to session 3; the comparison only
means anything recomputed.)*

**Why R8 stayed open at that point.** Two things it asks for were still missing. (1) The
`local_sink` STEP B cells and the `public_smtp` cells were **not** re-run on the new
binary — only STEP A, ω = 24, 4 windows. (2) No run in this package recorded the host
state (clock speed, thermal state, uptime, concurrent load) that the table above shows can
move a result by more than a factor of two, so the two runs cannot be reconciled after the
fact, only observed to differ.

### R8, second operating point: both gaps closed — and **the model is rejected**

Registered at `32a2f37` (`preregistration/predictions_r8_second_point.csv` and `.md`),
after this session's capacity run (`453dbab`) and **before a single attack trial existed**.
Observations: `results/r8_second_point_windows.csv` (15 windows) and
`results/r8_second_point_attack.csv` (3 cells × 50 trials). The comparison below is
reproduced by `analysis/r8_operating_points.py` from the committed files.

**Gap (1) is closed:** all three `local_sink` STEP B cells were re-run, 50 trials each,
`errs = 0` throughout, every cell completing on its first attempt.
**Gap (2) is closed going forward:** every row of both files carries the ten `host_*`
columns sampled outside the timed window — `r8_second_point_attack.csv` carries an
eleventh, `host_samples`, the number of samples the ten were summarised from. Earlier
**Experiment-C-family** runs are back-filled with `unrecorded`, because their machine state
is genuinely not in the record and inventing it would be worse than admitting it. The
Phase-3/4, Exp-A and Exp-B files (`attack_results.csv`, `b_sweep.csv`, `local_relay.csv`,
`comparison*.csv`) have **no `host_*` columns at all** rather than `unrecorded` values —
the same absence, recorded differently, and not retro-fitted for the same reason S2 gives.

**STEP A — a third operating point, and it is a third distinct value.**

| session | configuration | windows | N_window | `T_round` | host load |
|---|---|---|---|---|---|
| recorded Experiment C | PS L=6 | 20 | **1918** | 0.046964 s | unrecorded |
| R8 regression (cold host) | PS L=6 | 4 | **4327.5** | 0.020813 s | unrecorded |
| **second point, this session** | PS L=6 | 5 | **2544** | 0.035388 s | 16.1 % median |
| **second point, this session** | CONT L=8 | 5 | **2324** | 0.038744 s | 35.8 % median |
| **second point, this session** | ARB L=6 | 5 | **2479** | 0.036309 s | 17.0 % median |

Three sessions, the same cell, the same code, the same machine: **1918 / 2544 / 4327.5**,
still a 2.26× spread, and the new point sits between the two old ones rather than
reproducing either. Capacity per run is confirmed, not resolved.

**STEP B — the test, and it fails.** Each cell scored against a prediction computed from
**that cell's own measured capacity**, with the package's own rule unmodified:

| ω | policy | N registered | P_predicted | observed | 95 % CI | verdict |
|---|---|---|---|---|---|---|
| 24 | PS L=6 | 2544 | 1.000000 | 50/50 = 1.000 | [0.928650, 1.0] | MATCH |
| 140 | CONT L=8 | 2324 | 1.000000 | 50/50 = 1.000 | [0.928650, 1.0] | MATCH |
| **1700** | **ARB L=6** | **2479** | **0.767453** | **32/50 = 0.640** | **[0.501408, 0.758614]** | **MISMATCH** |

The two MATCHes carry **no information**, and the pre-registration said so before the run:
at ω = 24 the observed interval admits budgets 63–200000 and at ω = 140 it admits
369–200000. Only ω = 1700 discriminates, and that is the cell that fails.

**It is not rescued, and the pre-registration forbade rescuing it.**

Inverting the observed interval [0.501408, 0.758614] through
`P = 1 − (1 − 1/1700)^N` gives the budgets consistent with it: **1183 – 2415**
issuances. Every capacity this cell's own configuration (ARBITRARY L=6) produced is
listed below — all five STEP A windows, not a selection of them, plus the in-cell
figure — with the exact binomial probability of the observed 32/50 under each.

| candidate N | source | P | inside the CI? | Pr(X ≤ 32 \| n = 50) |
|---|---|---|---|---|
| 2479 | STEP A median — **the registered value** | 0.767453 | **no — above** | 0.0287 |
| 2511 | this cell's own in-cell capacity | 0.771791 | **no — above** | 0.0240 |
| 2582 | 4th STEP A window | 0.781128 | **no — above** | 0.0160 |
| 2599 | the largest STEP A window | 0.783307 | **no — above** | 0.0144 |
| 2004 | the smallest STEP A window | 0.692466 | yes — see below | 0.2541 |
| 2306 | the second-smallest STEP A window | 0.742535 | yes — see below | 0.0707 |

**Four of the six lie above the band: 2479, 2511, 2582 and 2599.** Those are the
registered value, the cell's own in-cell capacity, and the two largest of its five
capacity windows. Under every one of them the observed 32/50 is a tail event
(Pr ≤ 0.0287), and the registered value is rejected at 0.0287.

**Two lie inside it, and they are named here rather than left out: 2004 and 2306**, the
two smallest of the five STEP A windows. They are *arithmetically* compatible with the
observation — at N = 2004 the outcome is an ordinary draw (0.2541). **They do not rescue
the model, and the pre-registration forbade using them to try.** The registered budget
for this cell is the STEP A **median**, fixed at `32a2f37` before any attack trial
existed; picking a different window out of the same five *after* seeing that the median
failed is exactly the post-hoc selection the registration ruled out. They are recorded
because they exist, and they are not used.

The same is true one level up: of the 15 STEP A windows this session measured across all
three configurations, 6 fall inside the band and 9 above it. That number bounds nothing
about this cell — the other two configurations are different cells at different ω — and
it is stated only so that no reader has to take "the capacities are above the band" on
trust.

> **Correction — this passage previously overstated the case.** It read: *"Every capacity
> this session measured lies **above** that band."* That was false against the table
> printed directly beneath it, which already marked 2004 (P = 0.692466) as inside the
> interval, and it was false a second time for 2306, a STEP A window the table did not
> list at all. The verdict does not change — the registered N = 2479 is outside the band
> and MISMATCH either way — but the sentence claimed the rejection was airtight against
> every measurement when two of this cell's own six candidate budgets are not excluded by
> the data. **This is the second false statement this package's own honesty documents have
> had to correct** (the first was the fig-4 "not regenerated" statement in D2 and §8.6).
> Both were universal claims written in a hurry over tables that already said otherwise;
> both were caught by re-reading the prose against the table beside it.

### R8 verdict: **CLOSED as to the instrument and the host record; the model claim it was protecting is FALSIFIED. R8 stays OPEN.**

The question this run was registered to ask was *"does `P = 1 − (1 − 1/ω)^N` hold in each
session against that session's own measured N?"* — because a yes would have converted R8
from an unexplained irreproducibility into a validated model property. **The answer is no.**

| session | ω = 1700, measured N | P_model | observed | verdict |
|---|---|---|---|---|
| 1 (recorded Experiment C) | 2623 in-cell | 0.786346 | 0.760 [0.6259, 0.8570] | MATCH |
| 2 (this run) | 2511 in-cell / 2479 STEP A | 0.771791 / 0.767453 | 0.640 [0.5014, 0.7586] | **MISMATCH** |

**Measuring `N` per run is necessary but not sufficient.** The model with a measured
budget predicted session 1 and is rejected in session 2, in the same environment, with the
budget measured the same way. What survives is K3's **negative** half — `N` is not a
derivable constant, now demonstrated at three independent operating points. What does not
survive is K3's **positive** half: the package can no longer claim that the win rate
follows from a locally measured budget. §9.6's "the model with a measured budget predicts
the data" was true of the data it was written about and is **not** a general property.

**Candidate causes, none of which this run separates — listed rather than chosen.** The
capacity was measured in 5 consecutive windows over ~8 minutes and the attack cell then
ran for 48 minutes, over which host load and free memory both moved; STEP A runs one
long-lived attacker per window while STEP B creates a fresh attacker per trial; and S4's
bound predicts observed rates *below* a measured-budget model as a matter of course, since
the oracle read leg makes every measured budget an upper bound. A consistent negative
direction across both sessions (−0.026, then −0.132) is compatible with all three and
distinguishes none. Deciding between them needs capacity measured **concurrently with**
the attack rather than before it, and more than 50 trials.

**What would close R8 properly, stated so it is not mistaken for done:** per-trial capacity
recorded inside the attack cell, several hundred trials at ω = 1700, and at least a third
independent session. That is a run of days. Until then the honest statement is the one
this table makes: *the instrument is cleared, the host record now exists, the capacity
still does not reproduce, and the model that was supposed to survive the irreproducibility
does not.*

## R9 — the two injected-delay observation files carried a leading `#` banner line — **CLOSED**

`results/injected_delay_windows.csv` and `results/injected_delay_attack.csv` began with a
`#` comment line declaring that they are a calibrated substitute rather than a
public-SMTP measurement. **No other observation file in this package does this**, and a
bare `csv.DictReader` will silently take that line as the header — it did, the first time
the pre-registration generator read the file, which is why
`analysis/make_predictions_injected_delay.py` filters `#` lines explicitly.

**Closed.** The banner line is removed from both files; they are now in exactly the
package format — one header row, then data — and parse with a bare `csv.DictReader`
(verified: 20 and 3 rows, first field `window_index` / `omega`, no `None` key). **No data
row, field or value changed**; the diff of each file is the deletion of line 1.

The provenance statement is not lost, and it is not weakened: it moved verbatim, with its
full context, to **`results/injected_delay_PROVENANCE.md`**, and it remains carried *per
row* in three columns of both files — `environment = local_sink_injected_delay`,
`substitute_for = public_smtp`, `injected_delay_ms = 2131` — so a reader who parses only
the data still cannot mistake these rows for a public-relay measurement. D2 above,
`model_corrections.md` §9.8 and the new provenance file all state the substitution.

Readers no longer need to skip `#` lines. Two readers filter them anyway, deliberately, so
that either form parses:

- `analysis/make_predictions_injected_delay.py` — the filter **already existed** when this
  item was written; it was added at `740dd2d`, because that generator is what tripped over
  the banner in the first place;
- `attack-harness/analysis/fig4_shopping_feasibility.py` — **corrected statement.** This
  item originally listed the figure script among "the filters that already existed … which
  reads both files for its measured points". That was **not true when it was written**: at
  `08f182c` and at `c52cbd7` the figure script read only `results/shopping_feasibility.csv`
  and had no `#` filter at all. It reads both injected-delay files, and filters `#` lines,
  only from `967a78b` onward — the Fig 4 rebuild (D2 above). The sentence describes the
  package as it is now; it described the future when it was committed.

## S4 — the mailbox READ leg is still the oracle endpoint, not IMAP

Registered up front in `predictions_rate_enforced.csv` and in the runner's docstring, so
this is a scope statement rather than a departure, but it bounds every number Experiment C
produces.

Only the **delivery** leg is real. The attacker's *read* is `GET /api/test/issued-rule`,
the same experiment oracle Experiment B used, not an IMAP fetch of a real inbox. A real A2
attacker's read is at least as expensive as this HTTPS GET — an IMAP poll has an interval,
a connection and a fetch — so the measured issuance counts (1918 local, 41 public) are an
**upper bound** on a real A2 attacker's budget, and the true budget is smaller still. This
cuts in the same direction as §9: the model over-credits the attacker, and correcting the
read leg would widen the gap rather than close it.

The bound applies unchanged to the D2 closure run. Injecting latency into the *delivery*
leg does nothing to the *read* leg, so the injected-delay budget of 41 is an upper bound
for the same reason — and all three of its observed win rates falling **below** their
predictions is what that bound predicts.

## S5 — `P_from_measured_N` in `rate_enforced_attack.csv` is not the model check

The column is computed from `N_issuances_median`, the median over **all** trials. In cells
where the attacker frequently wins, that median is truncated by early exit and measures ω
rather than the window: the ω = 1700 cell records `N_issuances_median = 837.5` and
`P_from_measured_N = 0.389082`, neither of which is a prediction of anything. The
capacity-based check uses `N_issuances_median_unsuccessful = 2623` (median over the 12
trials that ran the full window) and is carried out in `model_corrections.md` §9.6, not in
the CSV. The column is left as the runner wrote it, because the runner was pre-registered;
this note exists so the number is not read as a verdict.

## Checked and clean — Experiment C

- **STEP A `local_sink`**: 20 of 20 windows have `send_failures = 0` and an empty `err`.
  The measured `T_rtt` (median 0.0164 s across windows) agrees with the independently
  measured 0.0130164 s of §7 to within the resolution of either.
- **STEP A `public_smtp`**, windows 0–9: measured delivery median 2.023 s against the
  Phase-2 p50 of 2.131 s used to register the cell — 5 % apart, same marker, same code
  path, no override of the shipped SMTP timeouts.
- **STEP B**: all three recorded cells ran the registered `N_trials = 50`, at the
  registered ω / segment policy / TSW length, arm A2, `defense_mode = NONE`, with
  `errs = 0` and the registered scoring rule applied unmodified.
- **The observation files declare their configuration.** Both carry `policy`, `L`, `omega`,
  `arm` and `defense_mode` columns, closing reviewer round-2 §5.10 / S2 for these files
  (`local_relay.csv` still does not, and is not retro-fitted).
- **Error and retry counts are recorded.** `rate_enforced_windows.csv` carries
  `send_failures` and `err`; `rate_enforced_attack.csv` carries `errs`. Aborted-and-re-run
  cells are tabulated in R7. This closes reviewer round-2 §5.11 for Experiment C only.

### Checked and clean — the D2 closure run (injected delay)

- **The pre-registration precedes the observations, and the gap is a commit boundary.**
  STEP 1 observations at `9ce71f8`; pre-registration at `740dd2d`; the attack was started
  only afterwards and its observations are committed after that. The pre-registration
  depends on STEP 1 by design — N is measured, not computed (§9.4) — so it *must* come
  second and *must* come before the attack; that is the order on the branch.
- **Nothing under `preregistration/` was modified.** Two files were added
  (`predictions_injected_delay.csv`, `.md`); the five existing records are untouched, and
  `analysis/prereg_guard.py` still refuses to write into that directory, which is why the
  generator emits to `results/generated/` and the files were moved with `git mv`.
- **The registered trial count was run in full.** 50 trials in each of the three cells, no
  exercise of the stopping rule, no reduction to declare.
- **Clean instrumentation throughout.** `send_failures = 0` across all 20 STEP 1 windows;
  `err` empty in every window; `errs = 0` in every attack cell; every cell completed on its
  first attempt, so no run was discarded and nothing was selected for by re-running.
  **Corrected:** this line previously extended `send_failures = 0` to "all three attack
  cells". `injected_delay_attack.csv` carries no such column, so for the attack cells that
  quantity is **unrecorded, not zero** — see the STEP 3 note in D2.
- **The observation files declare their configuration**, as the Experiment-C files do:
  `policy`, `L`, `omega`, `arm`, `defense_mode`, plus `injected_delay_ms`, `environment`
  and `substitute_for` to mark the substitution on every row (see R9 for the `#` banner).
- **The two capacity measurements agree.** STEP 1 measured p50 = 41 issuances per window;
  the attack cells independently measured `N_issuances_median_unsuccessful` = 41 in all
  three. Experiment C could not obtain this agreement in the loopback regime (1918 vs
  2623, §9.7); at delivery-dominated latency the budget *is* stable across segment
  policies, which is what the pre-registration predicted it would be.
- **The verdicts do not depend on which prediction is used.** All three cells MATCH
  against the measured-N predictions (0.825345 / 0.254655 / 0.023836) and also against the
  registered `public_smtp` predictions computed from N = 42 (0.832623 / 0.259979 /
  0.024410); every one of those six values lies inside the corresponding interval.
