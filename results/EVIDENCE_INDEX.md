# Evidence index — what is in this package, where it came from, what it feeds

Closing document of the DCAS evidence package (branch `dcas/phase-7-evidence`). One row
per file under `results/`. Read it with three other files: `preregistration/README.md`
(the record and the commit order that dates it), `results/deviations.md` (every departure
from that record), `results/model_corrections.md` (every model change, with the
arithmetic).

**How to read the "pre-registered in" column.** A short commit id means the prediction for
those rows was committed *before* the observation existed, and the commit order is the
evidence. `—` means the file is not a scored observation: it is analysis, provenance, a
derived table, a literature artefact or a review. It does **not** mean the file was
unregistered where registration applied.

**Conventions used throughout.** Probabilities carry 95 % Wilson intervals. A cell is
`MATCH` iff `ci_low − 1e−9 ≤ P_predicted ≤ ci_high + 1e−9` (the `1e−9` is `deviations.md`
R1, a rule edited after registration and declared there). Round times, delivery latencies
and window capacities are medians over the observed windows unless the column says
otherwise.

**Which median — and the one place the package does not use the same one.** An issuance
count is an integer, so a median over an even number of windows has to choose. The
headline loopback capacity **`N_window` = 1918 is the *upper* median** of the 20
`local_sink` STEP A windows, **not their arithmetic median**, which is **1916.5**
(`median_low` is 1915). It is not a hand-picked figure: it is what the runner's own
quantile function returns — `attack-harness/analysis/exp_c_rate_enforced.py` prints
`p50 = q(0.5)` with

```python
s = sorted(counts)
q = lambda p: s[min(len(s) - 1, int(round(p * (len(s) - 1))))]
```

which for n = 20 is `s[round(9.5)] = s[10]` = the 11th of the twenty sorted counts =
**1918**, i.e. `statistics.median_high`. The convention is therefore: **a window capacity
is an order statistic of the observed windows — a budget some window actually delivered —
never an interpolated half-integer that no window produced.** The same function is why the
20-window `public_smtp` summary reads `p50 = 70` where `statistics.median` would give 56
(D3); that is the convention working, not an error.

That convention is **not applied uniformly, and the exception is stated rather than
quietly fixed.** The R8 regression figures **4327.5** and **4334.5** (`deviations.md` R8,
`r8_regression_windows.csv`, 4 windows each) are **arithmetic** medians; under the
upper-median convention they would be 4431 and 4394. They are left as recorded because
they are a *comparison of two binaries with each other*, where the same rule applied to
both is what matters, and because rewriting a recorded number to satisfy a convention
adopted afterwards is the move this package exists to avoid. Everywhere the two
conventions could disagree:

| quantity | windows | arithmetic median | upper median | quoted in the package |
|---|---|---|---|---|
| `local_sink` STEP A capacity | 20 | 1916.5 | **1918** | **1918** (upper) |
| `public_smtp` STEP A capacity, valid windows | 8 | 41 | 41 | 41 (they agree) |
| injected-delay STEP 1 capacity | 20 | 41 | 41 | 41 (they agree) |
| R8 regression, new binary | 4 | **4327.5** | 4431 | **4327.5** (arithmetic) |
| R8 regression, pre-knob control | 4 | **4334.5** | 4394 | **4334.5** (arithmetic) |
| R8 second point, all three configurations | 5 each | — | — | odd n, no choice to make |

**Nothing turns on the choice.** At ω = 1700 the model gives P = 0.675932 at N = 1915,
0.676123 at N = 1916 and 0.676504 at N = 1918 — a spread of 0.000572, three orders of
magnitude below any interval in the package. **Two summaries of the same 20 windows
therefore coexist in the package and both are correct**: 1918, the upper median of the
counted issuances, and 1916 = floor(90 / 0.046964), which is what Fig 4 prints because
its x is the median *round time* rather than the median count. They are the same
measurement summarised along two different axes, not a discrepancy.

**Two cell counts that must never be merged: 178/19 and 21.** They answer different
questions and the package quotes both.

| count | what it is | source |
|---|---|---|
| **178** | Phase-3 cells **pre-registered** in `preregistration/predictions.csv` | `coverage.csv`, row count |
| **18 RUN + 1 PARTIAL = 19** | of those 178, the ones that were **run** | `coverage.csv`, `status` column |
| **159** | of those 178, the ones **dropped**, each with a reason | `coverage.csv`, `status` column |
| **21** | rows of the **calibration table** — those same **19**, **plus the two Phase-4 out-of-sample cells r = 4 and r = 7**, which are registered in `predictions_phase4.csv` and are **not among the 178** | `table2_calibration.csv` / `tableA1_calibration.csv`, row count |
| **13** | further cells run but outside `coverage.csv` altogether: Phase 4 (4), Exp A (6), Exp B (3) | `deviations.md` S3 |

So **"21 of the 178 were run" is false**, and the package must not be read as saying it:
19 of the 178 were run, and the calibration table has 21 rows because it adds two cells
that were never part of the 178. 21 − 2 = 19 is the whole of the arithmetic and it is
checkable in one line against the two CSVs. **The same 19 + 2 split applies to
`attack_results.csv`**, which has 21 rows because the harness that ran the 19 Phase-3
cells also ran the two Phase-4 cells `collector_M2_ON_r4` and `collector_M2_ON_r7`; that
row used to call all 21 "Phase-3 cells" and no longer does.

**One Monte-Carlo quantity, one file to cite: `m2_viability.csv` is canonical.**
`P(recover before rotation) = P(K ≤ r−1)` for PREFIX_SUFFIX L = 6 sits in three files —
`m2_viability.csv` (`p_recover_before_rotation`), `m2_corrected_curve.csv`
(`p_corrected`), and `tableA1_calibration.csv` (`corrected_prediction`, which is the
second of those rounded to three decimals by `make_table2.py`). At r = 3 they read
0.33619 / 0.33376 / 0.334 and at r = 5 they read 0.78681 / 0.78592 / 0.786. **The
manuscript quotes `m2_viability.csv` everywhere** — §6.4 and Appendix B alike — because it
carries the same estimator, seed and 100 000 trials that produced the *registered*
Phase-4 predictions (its r = 4 / r = 7 values are identical to the registered ones). The
largest spread anywhere is **0.00243**, against a 95 % half-width of **0.04114** in the
same cell; **all six M2 cells score MATCH from any of the three files**, so nothing turns
on the choice. The other two files are untouched and their generators still read them.
Derivation and the per-cell verdict table: `model_corrections.md` §11.

**The `host_*` columns.** Every Experiment-C-family observation file now carries ten
host-state columns — `host_run_tag`, `host_cpu_load_pct`, `host_cpu_cores`,
`host_cpu_logical`, `host_cpu_mhz`, `host_cpu_max_mhz`, `host_mem_avail_mb`,
`host_mem_total_mb`, `host_procs`, `host_uptime_h` — and `r8_second_point_attack.csv`
carries an eleventh, `host_samples`, the number of samples those were summarised from.
Files from Phase 3/4, Experiment A and Experiment B carry **no** `host_*` columns at all,
rather than `unrecorded` values: the same absence, recorded differently, and not
retro-fitted for the reason S2 gives. They exist because `deviations.md` R8
found the same cell moving 2.26× between sessions with **nothing recorded that could
reconcile the two**. Read them with two rules:

- **`unrecorded` means unrecorded, not zero and not "normal".** Runs made before the
  columns existed carry `unrecorded` in every measured field. They were back-filled with
  the *only* thing the record itself establishes — a `host_run_tag` naming the session —
  and with nothing else. Filling in today's machine values for yesterday's runs would be
  asserting facts those runs did not record, which is the same objection S2 raises
  against retro-fitting `local_relay.csv`.
- **`host_cpu_mhz` is the nominal clock**, not the achieved one: on this platform it does
  not track boost or thermal throttling, so it bounds the frequency question rather than
  answering it.

## Observations — cells that were predicted, then run

| File | Contents | From | Feeds | Pre-registered in |
|---|---|---|---|---|
| `attack_results.csv` | 21 harness cells — **19 Phase-3 + 2 Phase-4, not 21 Phase-3.** The two Phase-4 rows are `collector_M2_ON_r4` and `collector_M2_ON_r7`, the out-of-sample cells, registered separately in `predictions_phase4.csv` and scored in `comparison_phase4.csv`; they are in this file because the same harness ran them, not because they belong to Phase 3. Contents: controls, per-sample match rate, replay, brute force, M1 budget, M1′ resend, collector E[k] and P(recover before rotation). Raw observed counts + Wilson CIs. **Scope limit (S6): all nine collector rows carry `defenseMode = NONE`**, so K1's E[k] is measured *in a live implementation with the defence mechanisms disabled* — **not** under live lockout. The only `defenseMode = BOTH` cells are `m1_budget_enforcement`, `m1p_resend_idempotent` and `shopping_capped`, none of which is a collector cell. | Phase 3 (19 rows) + Phase 4 (2 rows), live harness (`attack-harness/harness.py`) | Table 2, Table A1, Fig 1, Fig 6 | 19 rows: `f27599e` → `9e46967` (`preregistration/predictions.csv`); the r = 4 / r = 7 rows: `40ff0a3` (`preregistration/predictions_phase4.csv`) |
| `comparison_phase4.csv` | 4 out-of-sample M2 cells (r ∈ {4,7}, E[K], E[k]) scored against the corrected collector model P(K ≤ r−1). All MATCH. | Phase 4 | Table 2, `model_corrections.md` §5 | `40ff0a3` (`predictions_phase4.csv`) |
| `b_sweep.csv` | Experiment A: M1 challenge-budget sweep, B ∈ {1,2,3,5,10,UNLIMITED}, N = 10 000 per cell. 6/6 MATCH — the UNLIMITED row only under the `1e−9` rule (R1). | Experiment A | Fig 6, `deviations.md` R1 | `9e2b5c4` (`predictions_bsweep.csv`) |
| `local_relay.csv` | Experiment B: A2 win rate on the loopback sink at ω = 24 / 140 / 1700. Pre-registered columns kept; `N_window_corrected` / `P_predicted_corrected` added by §8. | Experiment B | `model_corrections.md` §8 | `fe0bdb9` (`predictions_localrelay.csv`) |
| `local_relay_latency.csv` | The delivery-latency measurement Experiment B's budget was computed from: n = 100, p50 = 6 ms, via the `DCAS_EMAIL_SEND_MS` marker. | Experiment B, instrument | §8, §9 inputs | — (instrument measurement) |
| `rate_enforced_windows.csv` | Experiment C STEP A — the window budget **counted** instead of computed. 40 rows: 20 `local_sink` windows (all valid, p50 = 1918 issuances, T_round p50 = 0.047 s) and 20 `public_smtp` windows (8 valid, p50 = 41, T_round p50 = 2.223 s). Contaminated public windows are kept with their `send_failures` (D3). | Experiment C | **Fig 4** (x position of the two loopback cells that measured no capacity of their own — see `rate_enforced_attack.csv`), `model_corrections.md` §9.2 | `07e975c` (+ pre-observation amendment `f737f81`) |
| `rate_enforced_attack.csv` | Experiment C STEP B — the A2 attack at the measured rate, 50 trials/cell, real 90 s windows. ω = 24 / 140 MATCH; **ω = 1700 MISMATCH** (0.760 observed vs 0.982893 registered). The `public_smtp` cells are absent (D2). | Experiment C | **Fig 4** (loopback points), §9.5–§9.6 | `07e975c` |
| `injected_delay_windows.csv` | D2 closure STEP 1, the validity check: 20 × 90 s windows with 2131 ms injected server-side. p50 = 41 issuances, T_round p50 = 2.239 s — medians identical to the real public relay's 41, per-round cost within 0.7 %. **Calibrated substitute** — see `injected_delay_PROVENANCE.md`. | D2 closure run | **Fig 4** (x position of the public-rate point), `deviations.md` D2 | run *before* its own pre-registration by design (N is measured, not computed): STEP 1 at `9ce71f8`, prediction at `740dd2d` |
| `injected_delay_attack.csv` | D2 closure STEP 3: 50 trials/cell under the injected delay. 0.800 / 0.200 / 0.020 against 0.825345 / 0.254655 / 0.023836 — 3/3 MATCH, all three below prediction. At n = 50 the ω = 1700 interval admits any budget from 6 to 188: *consistent with*, never *confirming*. | D2 closure run | **Fig 4** (public-rate points), §9.8, D2 | `740dd2d` (`predictions_injected_delay.csv`), committed before any trial existed |
| `r8_regression_windows.csv` | R8 regression: STEP A re-run on the **new** binary with `mail-send-delay-ms=0`, plus a same-hour control on the **pre-knob** binary. Both far exceed the recorded Experiment-C capacity and agree with each other, so the knob is exonerated and the gap is the host. See `deviations.md` R8. | earlier round | `deviations.md` R8 | — (regression control, nothing scored) |
| `r8_second_point_windows.csv` | R8 **second operating point**, STEP A: this session's capacity, measured separately for each of the three configurations, 5 × 90 s windows each, 15 windows all clean. p50 = 2544 (PS L=6) / 2324 (CONT L=8) / 2479 (ARB L=6). **The first observation file in the package that records host state as it runs.** | this round | `deviations.md` R8, `preregistration/predictions_r8_second_point.md` | — (capacity measurement; the prediction is derived *from* it) |
| `r8_second_point_attack.csv` | R8 second operating point, STEP B: the three loopback attack cells re-run at 50 trials each against predictions registered from this session's own measured N. ω = 24 and ω = 140 MATCH but are **saturated and carry no information** (registered as such in advance). **ω = 1700 MISMATCH: 32/50 = 0.640, CI [0.5014, 0.7586], against a registered 0.767453** — and it is not rescued by the in-cell N (0.7718) either. **The model that measures its own budget predicted session 1 and is rejected in session 2.** | this round | `deviations.md` R8, **Fig 4** (session-2 points, the rejected one named on the panel) | `32a2f37` (`predictions_r8_second_point.csv`), committed before any trial existed |

## Derived tables and analysis — computed from the observations above

| File | Contents | From | Feeds | Pre-registered in |
|---|---|---|---|---|
| `comparison.csv` | Phase-3 predicted vs observed, cell by cell, with `pred_source` naming the expression each prediction came from. 21 rows = the 19 run cells of the 178 (18 RUN + 1 PARTIAL) **plus** the two Phase-4 out-of-sample cells r = 4 / r = 7, which are not among the 178. | `analysis/compare.py` over `attack_results.csv` + the record | Table 2 | — (scoring of registered cells) |
| `table2_calibration.csv` | Table 2 as published: 21 calibration cells (19 of the 178 + the 2 Phase-4 out-of-sample cells — see the count table above), predicted / observed / CI / MATCH, with notes. | `analysis/make_table2.py` | Table 2, Fig 5 | — |
| `table2_summary.csv` | Four-row summary of the above, with an explicit `independence` / `counts_as_a_test` column per row. **The "corrected model, same cells: 21/21" row is marked `NONE — by construction` and `counts_as_a_test = no`:** the correction was derived from those cells, so its fit to them is definitional and must never be quoted as a validation. The rows that carry information are the pre-registered 18/21 — where the 21 is the calibration table's row count, **19 cells drawn from the 178 plus the 2 Phase-4 cells that are not**, never "21 of the 178" — and the two out-of-sample rows (r = 4,7 — independent in both prediction and parameter; injected-delay ω = 24/140/1700 — independent in the trial data only). | same | Table 2 caption | — |
| `tableA1_calibration.csv` | Appendix A1: the same 21 cells (19 + 2, not 21 of the 178) with the post-hoc `corrected_prediction` column beside the registered one. That column is **not a third estimate**: it is `m2_corrected_curve.csv` rounded to three decimals, round-tripped through the `note` field by `make_table2.py`. The manuscript's Table B.1 takes its corrected column from `m2_viability.csv` instead — canonical-file note above, `model_corrections.md` §11. | `analysis/make_calibration_tables.py` | Table A1 | — |
| `coverage.csv` | All 178 pre-registered Phase-3 cells with `status` ∈ {RUN, PARTIAL, DROPPED} and a reason for every drop: **18 RUN, 1 PARTIAL, 159 DROPPED — i.e. 19 of the 178 were run, not 21.** Does **not** cover Phase 4 / Exp A / Exp B (13 further run cells) — `deviations.md` S3. | `analysis/make_coverage.py` | coverage claim in the text, S3 | — |
| `design_space.csv` | Server-computed design space: 36 rows of (policy, L, m) → \|Ω\|, support size, dead chars, E[k]_functional, H(m). Emitted by the app at startup, not hand-written. | app startup | Fig 1, Fig 2, Fig 3, Fig 5, Fig 6 | — (derivation, not a cell) |
| `shopping_feasibility.csv` | Analytic grid P = 1 − (1 − 1/\|Ω\|)^floor(90/T) over 7 round times × 8 \|Ω\|. The drawn Fig 4 curves are asserted against every row of it. | `analysis/shopping_feasibility.py` | **Fig 4**, Fig 6 | — |
| `m2_corrected_curve.csv` | The corrected M2 rotation curve, P(K ≤ r−1) vs P(K ≤ r), r = 1..12, from its own 200 000-trial run. **Not quoted by the manuscript** — see the canonical-file note above; it stays because `make_table2.py` reads it and `fig5` asserts against it. | `analysis/make_m2_curve.py` | Fig 5, Table 2 | — |
| `m2_viability.csv` | **CANONICAL** for P(recover before rotation) — the file every number of that quantity in the manuscript is cited to. Monte-Carlo grid: 60 rows over policy × L × r, 100 000 trials each, seeded, from the `sim_K` that produced `predictions_phase4.csv`. | `attack-harness/analysis/fig5_rotation_viability.py` | Fig 5, §6.4, Table B.1 | — |

## Narrative records — the part a reviewer reads first

| File | Contents |
|---|---|
| `model_corrections.md` | Every model change, with arithmetic. §1–§5 M2 collector (post-hoc, **validated out-of-sample**); §6 the non-deterministic generator and why no verdict moves; §7 the two `T_rtt` values; §8 A2 budget `max(T_delivery, T_rtt)`; **§9 that budget measured — the per-sample cost is a sum of legs, the closed form overpredicts by 3.6× at loopback, and `N` must be measured *per run*, not merely per deployment (R8 raised the requirement from deployment to run; §9.7 measured 1.37× across configurations inside one session, R8 measured 2.26× across sessions).** §9 is what Fig 4 now draws. |
| `deviations.md` | Every departure from pre-registration: D1–D3 (registered values), R1–R9 (rules and instruments changed after registration, including **R8** the binary change, the host-state gap and the second operating point, and **R9** the CSV banner), S1–**S6** (scope gaps, S6 being K1's defences-off limit), plus the items checked and found clean and the statements this package had to **withdraw** as unverifiable. |
| `injected_delay_PROVENANCE.md` | Why the two `injected_delay_*` files are a **calibrated substitute** and not a public-SMTP measurement — the banner text that used to sit inside those CSVs, with its context (R9). |
| `discrepancy_note.md` | Two N = 10 000 measurements of the same per-sample probability disagree at z = 2.21; what was compared, and what is chance. |
| `reviewer_report.md` | Round-1 internal pre-review of the whole package (figures opened as images, CSVs, scripts, git history). |
| `reviewer_report_round2.md` | Round-2 note, scoped to Experiments A and B and §6. Most of `deviations.md` exists because of it. |
| `reviewer_report_final.md` | Independent third reading of the whole package (figures opened as images, CSVs, scripts, `git log`). Source of the final round: the false fig-4 statement in D2/§8.6, the circular `table2_summary.csv` row, the "conservative" inversion, K1's over-wide delta, the two fig-4 defects, fig 3(b)'s self-falsifying formula, and R8 as the single rejecting item. Its verdicts (K1–K6, and two simulated reviewer passes) are **not** edited by later rounds — like the other two reports it is a record of what a reader saw, not a document to be brought up to date. |
| `literature.csv` | 61 references in **12** families (`family` ∈ A–L), each with the claim (K1–K6) it bears on and whether it must be cited; 45 are marked `must_cite = yes` and `references.bib` carries exactly those 45. *(This row previously said "6 families"; the `family` column has twelve distinct values, not six — the six was K1–K6, a different axis of the same file.)* |
| `scoop_check.md` | Priority check on K1–K6: citation-graph sweep plus family keyword sweep, verdicts taken from full text. |
| `gaps.md` | The reference families the draft was missing, ordered by rejection risk. |

## Figures — 12 committed files, 6 figures × (`.png`, `.pdf`)

**Renumbered this round; there is no Figure 7 and there never was a Figure 5.** The set
had a hole at 5 because an earlier round deleted a figure and left the later numbers
where they were. The mapping applied, with `git mv` on both the scripts and the twelve
committed binaries:

| was | is now |
|---|---|
| `fig6_rotation_viability` | **`fig5_rotation_viability`** |
| `fig7_defenses` | **`fig6_defenses`** |

`fig1`–`fig4` are unchanged. **Two references are deliberately left pointing at the old
names.** (1) The three `reviewer_report*.md` files, which discuss "fig6" and "fig7" — they
are records of what a reader saw on a given day and this package does not edit them to
agree with later decisions (`model_corrections.md` §10.1 states that rule). (2) One comment
in `attack-harness/analysis/fig_style.py`, which is copied verbatim from the journal
template and is under a do-not-modify rule. Both are stale by design; nothing executable
depends on either.

| Figure | Draws | From |
|---|---|---|
| `fig1_protocol` | protocol schematic: the challenge leaves on e-mail and never returns in the HTTP response | `attack_results.csv`, `design_space.csv` |
| `fig2_entropy_budget` | challenge-entropy budget: claimed 140 (7.13 bits) vs implemented 92 vs as-shipped 24 (4.58 bits) | `design_space.csv` |
| `fig3_design_space` | design space, two panels: the as-shipped configuration is worst on both security axes | `design_space.csv` |
| **`fig4_shopping_feasibility`** | **P(shopping success in one 90 s TOTP window) vs measured per-issuance round time**, three \|Ω\|, with the six measured points and their 95 % intervals | `rate_enforced_windows.csv`, `rate_enforced_attack.csv`, `injected_delay_windows.csv`, `injected_delay_attack.csv`, asserted against `shopping_feasibility.csv` |
| `fig5_rotation_viability` | rotation viability by segment policy: M2 is not an independent defence | `m2_viability.csv`, `m2_corrected_curve.csv`, `table2_calibration.csv`, `design_space.csv` |
| `fig6_defenses` | defence effect across observation capability: 0.12 blind / a **measured 0.80-1.00 band** at mailbox / 1.00 oracle, flat under M1 | `attack_results.csv`, `shopping_feasibility.csv`, `design_space.csv`, the record |

`make figures` regenerates all of them offline from the committed CSVs; it invokes no
pre-registration generator (`preregistration/README.md`, reviewer finding 5.1).

## Not in this index, deliberately

- `preregistration/` — the record, not evidence *about* a run. Indexed in its own README,
  with blob ids proving the files were never rewritten. Nothing in this package may write
  there (`analysis/prereg_guard.py`).
- `results/generated/` — git-ignored output of the pre-registration generators. It exists
  so a reader can re-run a generator and *compare*, never so a re-run can overwrite the
  record.

## What an artefact evaluation should not miss

1. **Three headline results are negative and stay negative.** The pre-registered A2 budget
   is falsified at ω = 1700 and loopback latency (`rate_enforced_attack.csv`, §9.5). It
   was rescued by measuring `N` rather than computing it — a weaker claim than the one
   registered — and **that rescue has itself now failed**: at a second, independently
   measured operating point the measured-budget model is also rejected
   (`r8_second_point_attack.csv`, 0.640 observed against 0.767453 registered,
   `deviations.md` R8). Measuring `N` per run is necessary and **not sufficient**.

   **Four pre-registered models did not survive, but they did not die the same death,
   and merging them makes the fourth look stronger than it is.** Three were **refuted by
   an observation**; one was **found by reading the code**, against cells that had
   already come back MATCH:

   | # | registered model | how it failed | what the correction did to the verdicts |
   |---|---|---|---|
   | 1 | M2 collector, `P(K ≤ r)` | **observation** — r = 2/3/5 tracked `P(K ≤ r−1)` instead (`attack_results.csv`) | 3 MISMATCH → MATCH, and the corrected form was then validated **out-of-sample** at r = 4, 7 |
   | 2 | A2 budget `N = T_window / T_delivery` = 15000 | **code inspection** — no observation contradicted it. Experiment B's three cells had all come back **MATCH** against their registered values; the binding constraint was found by reading what a sample actually costs (`model_corrections.md` §8.3) | the correction turned ω = 1700 from **MATCH into MISMATCH** — it *created* the disagreement rather than explaining one |
   | 3 | A2 budget `N = max(T_delivery, T_rtt)` = 6914 | **observation** — measured capacity 1918, not 6914; 38/50 observed against a registered 0.982893 (`rate_enforced_attack.csv`) | pre-registered P rejected at p ≈ 4 × 10⁻¹¹ |
   | 4 | measured-budget model, N = 2479 from this session's own capacity | **observation** — 32/50 = 0.640 against a registered 0.767453 (`r8_second_point_attack.csv`) | MISMATCH; no correction offered, the claim is withdrawn |

   Rows 1, 3 and 4 are **falsifications**: the data came back and the model was wrong.
   Row 2 is **not** — nothing measured had disagreed with it, and its own cells were
   scored MATCH before and MISMATCH after. It belongs in the list, because a model the
   package no longer believes should be listed whatever exposed it, but it is the weakest
   of the four as *evidence*, and §8 in `model_corrections.md` says so at length: the
   Experiment-B cell that carries it *could not adjudicate the model at all*, because the
   runner never enforced a rate. Any sentence of the form "four of our predictions
   failed" must carry this split with it.
2. **`N_window` is not a constant of a deployment or even of a session.** 1918 in STEP A
   and 2623 in-cell in one environment (§9.7); 1918 / 2544 / 4327.5 across three sessions
   on one machine (R8). Any single quoted value needs its session attached, and even then
   it does not determine the win rate.
3. **The public-relay arm was never run** (D2). The three win rates at 2.24 s come from a
   substitute environment this package built; the provider quota still blocks the real one.
4. **Three of the MATCHes are weak by construction** — n = 50, and at ω = 1700 the
   interval admits budgets from 6 to 188 (D2).
5. **The scoring rule and the binary both changed after registration** (R1, R8), and both
   changes are declared with their effect.
6. **Every live collector measurement was taken with the defences OFF** (S6). K1's E[k] is
   *live*, not *under lockout*; nothing in the package measures the collector attacker
   against an engaged defence.
7. **Success rates are measurements; the models are upper bounds** — and the three model
   corrections all moved *against* this package's own claims, not for them
   (`model_corrections.md` §10). "Conservative" is the wrong word for an attack paper and
   is not used anywhere in the package's own prose.
8. **"Corrected model, same cells: 21/21" is not a result.** It is an in-sample fit to the
   data the correction was derived from, and `table2_summary.csv` now marks it
   `counts_as_a_test = no`.
