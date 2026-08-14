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

**The `host_*` columns.** Every Experiment-C-family observation file now carries ten
host-state columns — `host_run_tag`, `host_cpu_load_pct`, `host_cpu_cores`,
`host_cpu_logical`, `host_cpu_mhz`, `host_cpu_max_mhz`, `host_mem_avail_mb`,
`host_mem_total_mb`, `host_procs`, `host_uptime_h`. They exist because `deviations.md` R8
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
| `attack_results.csv` | 21 Phase-3 harness cells: controls, per-sample match rate, replay, brute force, M1 budget, M1′ resend, collector E[k] and P(recover before rotation). Raw observed counts + Wilson CIs. **Scope limit (S6): all nine collector rows carry `defenseMode = NONE`**, so K1's E[k] is measured *in a live implementation with the defence mechanisms disabled* — **not** under live lockout. The only `defenseMode = BOTH` cells are `m1_budget_enforcement`, `m1p_resend_idempotent` and `shopping_capped`, none of which is a collector cell. | Phase 3, live harness (`attack-harness/harness.py`) | Table 2, Table A1, Fig 1, Fig 7 | `f27599e` → `9e46967` (`preregistration/predictions.csv`) |
| `comparison_phase4.csv` | 4 out-of-sample M2 cells (r ∈ {4,7}, E[K], E[k]) scored against the corrected collector model P(K ≤ r−1). All MATCH. | Phase 4 | Table 2, `model_corrections.md` §5 | `40ff0a3` (`predictions_phase4.csv`) |
| `b_sweep.csv` | Experiment A: M1 challenge-budget sweep, B ∈ {1,2,3,5,10,UNLIMITED}, N = 10 000 per cell. 6/6 MATCH — the UNLIMITED row only under the `1e−9` rule (R1). | Experiment A | Fig 7, `deviations.md` R1 | `9e2b5c4` (`predictions_bsweep.csv`) |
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
| `comparison.csv` | Phase-3 predicted vs observed, cell by cell, with `pred_source` naming the expression each prediction came from. 21 rows. | `analysis/compare.py` over `attack_results.csv` + the record | Table 2 | — (scoring of registered cells) |
| `table2_calibration.csv` | Table 2 as published: 21 calibration cells, predicted / observed / CI / MATCH, with notes. | `analysis/make_table2.py` | Table 2, Fig 6 | — |
| `table2_summary.csv` | Four-row summary of the above, with an explicit `independence` / `counts_as_a_test` column per row. **The "corrected model, same cells: 21/21" row is marked `NONE — by construction` and `counts_as_a_test = no`:** the correction was derived from those cells, so its fit to them is definitional and must never be quoted as a validation. The rows that carry information are the pre-registered 18/21 and the two out-of-sample rows (r = 4,7 — independent in both prediction and parameter; injected-delay ω = 24/140/1700 — independent in the trial data only). | same | Table 2 caption | — |
| `tableA1_calibration.csv` | Appendix A1: the same 21 cells with the post-hoc `corrected_prediction` column beside the registered one. | `analysis/make_calibration_tables.py` | Table A1 | — |
| `coverage.csv` | All 178 pre-registered Phase-3 cells with `status` ∈ {RUN, PARTIAL, DROPPED} and a reason for every drop: 18 RUN, 1 PARTIAL, 159 DROPPED. Does **not** cover Phase 4 / Exp A / Exp B (13 further run cells) — `deviations.md` S3. | `analysis/make_coverage.py` | coverage claim in the text, S3 | — |
| `design_space.csv` | Server-computed design space: 36 rows of (policy, L, m) → \|Ω\|, support size, dead chars, E[k]_functional, H(m). Emitted by the app at startup, not hand-written. | app startup | Fig 1, Fig 2, Fig 3, Fig 6, Fig 7 | — (derivation, not a cell) |
| `shopping_feasibility.csv` | Analytic grid P = 1 − (1 − 1/\|Ω\|)^floor(90/T) over 7 round times × 8 \|Ω\|. The drawn Fig 4 curves are asserted against every row of it. | `analysis/shopping_feasibility.py` | **Fig 4**, Fig 7 | — |
| `m2_corrected_curve.csv` | The corrected M2 rotation curve, P(K ≤ r−1) vs P(K ≤ r), r = 1..12. | `analysis/make_m2_curve.py` | Fig 6, Table 2 | — |
| `m2_viability.csv` | Monte-Carlo grid behind that curve: 60 rows over policy × L × r, 100 000 trials each, seeded. | same | Fig 6 | — |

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

| Figure | Draws | From |
|---|---|---|
| `fig1_protocol` | protocol schematic: the challenge leaves on e-mail and never returns in the HTTP response | `attack_results.csv`, `design_space.csv` |
| `fig2_entropy_budget` | challenge-entropy budget: claimed 140 (7.13 bits) vs implemented 92 vs as-shipped 24 (4.58 bits) | `design_space.csv` |
| `fig3_design_space` | design space, two panels: the as-shipped configuration is worst on both security axes | `design_space.csv` |
| **`fig4_shopping_feasibility`** | **P(shopping success in one 90 s TOTP window) vs measured per-issuance round time**, three \|Ω\|, with the six measured points and their 95 % intervals | `rate_enforced_windows.csv`, `rate_enforced_attack.csv`, `injected_delay_windows.csv`, `injected_delay_attack.csv`, asserted against `shopping_feasibility.csv` |
| `fig6_rotation_viability` | rotation viability by segment policy: M2 is not an independent defence | `m2_viability.csv`, `m2_corrected_curve.csv`, `table2_calibration.csv`, `design_space.csv` |
| `fig7_defenses` | defence effect across observation capability: 0.12 blind / 0.83 mailbox / 1.00 oracle, flat under M1 | `attack_results.csv`, `shopping_feasibility.csv`, `design_space.csv`, the record |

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
