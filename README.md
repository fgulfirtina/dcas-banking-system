# DCAS Banking System — empirical MFA evaluation

DCAS combines a standard TOTP with a user-chosen static **Transaction Security
Word (TSW)**. Each session the server issues a random challenge (a *rule*: read
m characters of the TSW + 6−m TOTP digits, per a segment policy) and asks for the
6-character composite answer. This repository implements DCAS and an experiment
harness that **empirically measures** where the scheme breaks and quantifies the
effect of defenses. Negative results are expected and reported as-is.

## Security note — historical hardcoded key

An earlier commit (`b4de166`, "Initial project upload") contained a hardcoded AES
key used by `EncryptionService`. **That key had development value only, was never
used in any deployed system, and is considered invalid.** Current code removes it:
the encryption key is AES-256-GCM and is read from the `DCAS_ENCRYPTION_KEY`
environment variable (startup fails fast if unset). Git history is intentionally
**not** rewritten here; the publication artifact will be prepared separately as a
clean, squashed, history-free snapshot (Phase 6).

## Build & run (local)

Requires Java 21, a reachable PostgreSQL, and a Base64 AES key.

```bash
export DCAS_ENCRYPTION_KEY="$(openssl rand -base64 32)"   # 256-bit key, stable across boots
./mvnw -Dmaven.test.skip=true clean package
java -jar target/dcas_banking_system-0.0.1-SNAPSHOT.jar \
     --spring.datasource.url=jdbc:postgresql://localhost:5432/postgres \
     --spring.datasource.username=postgres --spring.datasource.password=password
```

- HTTPS on `:8443` (self-signed keystore — not committed; provide your own).
- Experiment parameters are runtime-overridable via `--dcas.experiment.*`
  (see `application.yml`): `m-values`, `segment-policy`, `tsw-length`,
  `defense-mode`, `challenge-budget`, `tsw-rotation-period`, `attacker-q-visibility`,
  `oracle-delay-ms`.
- The A3/ORACLE test endpoint (`/api/test/issued-rule`) exists **only** under
  `--spring.profiles.active=experiment`.

At startup the server logs (and writes `results/design_space.csv`) the computed
design-space table: |Ω|, TSW support set, deadChars, functional recovery
E[k]_functional, and per-session entropy H(m).

## Reproducing the analysis

```bash
python analysis/shopping_feasibility.py    # -> results/shopping_feasibility.csv
python analysis/make_predictions.py        # -> results/generated/predictions.csv
#   NOTE: this REGENERATES a comparison artefact. The pre-registration record is
#   preregistration/predictions.csv and is never rewritten (see preregistration/README.md).
```
Shopping success is geometric: `P = 1 − (1 − 1/|Ω|)^N`, `N = T_window / T_delivery`.

## Pre-registration (attack experiments)

`preregistration/predictions.csv` records the analytic prediction for every attack cell
(P_success, E[k], with the formula each came from). It is committed **as a
separate commit that precedes any harness result commit** — the git commit order
is the evidence that the predictions were fixed before the observations were
collected. Harness result CSVs carry `predicted` / `observed` / `delta` columns
against this file.

> **This README is a Phase-3 document and several statements below were true only of
> Phase 3.** The corrections are inline. The authoritative, current descriptions are
> `results/EVIDENCE_INDEX.md` (what is in the package), `results/deviations.md` (every
> departure from the record) and `results/model_corrections.md` (every model change).

A2/MAILBOX was **computed, not run, in Phase 3**: `P_A2 = 1 − (1 − p_A3)^N`, with `p_A3`
measured in the ORACLE arm and `N = T_window / T_delivery`. A single validation
cell was run with the real email delay to confirm the computation matched empirics.

> **No longer true, and the sentence must not be quoted as if it were.** Arm A2 has since
> been run **live, 2 750 trials across four observation files**: `local_relay.csv`
> (Experiment B, 2 300 trials), `rate_enforced_attack.csv` (Experiment C, 150),
> `injected_delay_attack.csv` (the D2 substitute, 150) and `r8_second_point_attack.csv`
> (R8 second operating point, 150). Every row of all four carries `arm = A2`. The
> computed A2 budget is moreover **falsified** — twice, in two different forms
> (`model_corrections.md` §9, `deviations.md` R8), which is most of what this package
> now reports.

## Reproducibility

```bash
cp .env.example .env            # then set DCAS_ENCRYPTION_KEY (openssl rand -base64 32)
make up                         # postgres + app (experiment profile) via docker compose
make experiments                # live attack harness (controls + as-shipped cells)
make figures                    # regenerate every figure from the committed results/*.csv
```

`make figures` is fully offline: it re-derives all analysis CSVs and **all six figures**
from the committed observations, so the figures are reproducible without a server.
*(This said "the four figures"; the `figures:` target runs six scripts and `figures/`
holds twelve files, six `.png` + six `.pdf`.)*

### What each experiment measures → which figure it feeds

| harness cell | measures | feeds |
|---|---|---|
| `control_positive/negative` | harness sanity (correct→1.0, garbage→0) | (gate) |
| `shopping_p_sample` | per-sample match rate p = 1/\|Ω\| (A3) | Fig 1, Fig 4 |
| `replay` | 1-shot blind replay success = 1/\|Ω\| | Fig 1 |
| `bruteforce` | 3-guess success under lockout (lower bound) | Fig 1 |
| `m1_budget` / `m1p_resend` | M1 budget cap = B; M1' resend → 1 rule | Fig 1, Fig 4 |
| `shopping_capped` / `shopping_m1p` | Shopping under BOTH (0.12) / M1' alone (1.0) | Fig 1, Fig 4 |
| `collector_off` | E[k] to full TSW recovery (live auth) | Table 2, Fig 5 |
| `collector_on` (r) | P(recover before rotation) vs r | Table 2, Fig 5 |

Calibration (predicted vs observed for all cells) is **Table 2**
(`results/table2_calibration.csv`), not a figure — 21 rows of numbers read better as a
table.

**The figure map, corrected.** Every entry of the previous map was wrong, because it was
written when there were four figures and never updated through two renumberings. The
current set, which is what `figures/` and the `figures:` target contain:

| figure | draws | script |
|---|---|---|
| **Fig 1** | protocol schematic | `fig1_protocol.py` |
| **Fig 2** | challenge-entropy budget | `fig2_entropy_budget.py` |
| **Fig 3** | design space, two panels | `fig3_design_space.py` |
| **Fig 4** | shopping feasibility vs measured round time | `fig4_shopping_feasibility.py` |
| **Fig 5** | rotation viability by segment policy *(was Fig 6)* | `fig5_rotation_viability.py` |
| **Fig 6** | defence effect vs observation capability *(was Fig 7)* | `fig6_defenses.py` |

Style contract in `attack-harness/analysis/fig_style.py`. `results/EVIDENCE_INDEX.md`
carries the authoritative per-figure source list.

### Pre-registration commit chain (predictions precede observations)

```
f27599e  Phase 3 pre-registration
9e46967  Phase 3 pre-registration CORRECTION v2
847da54  Phase 3 pre-registration (match criterion + controls)
133e695  Phase 3 OBSERVATIONS          <- first result commit
40ff0a3  Phase 4 pre-registration (corrected-M2 out-of-sample)
aaaebe6  Phase 4 OBSERVATIONS
```
Commit order is the evidence that every prediction was fixed before its observation.
The one post-hoc model change (M2, `P(K≤r)` → `P(K≤r−1)`) is documented in
`results/model_corrections.md` and re-validated out-of-sample at r∈{4,7}.

### coverage.csv

`results/coverage.csv` accounts for **all 178 pre-registered cells**: `status` ∈
{RUN, PARTIAL, DROPPED} with a reason for every DROPPED cell (no silent skips).
Summary: 18 RUN, 1 PARTIAL, 159 DROPPED (A2 arms computed analytically, A1 arms
derived from measured p, and other |Ω|/collector cells dropped for time — the model
was validated, so remaining cells are derived analytically rather than swept).

### Experiment protocol (full sweep)

The full sweep restarts the app once per `(segment-policy, tsw-length, defense-mode, r)`
cell (config via `--dcas.experiment.*`), because the server generates rules over the
**registered TSW length**, so the harness registers a TSW of length = the cell's L. The
A2 validation cell runs with `--dcas.experiment.mail-sink=false` (real SMTP delay); all
other cells use the no-op mail sink so the sampling rate is decoupled from delivery
latency. *(This clause used to end "A2 is computed, not run"; that was the Phase-3 sweep
protocol only — Experiments B and C and the D2/R8 runs all run arm A2 live. See the note
in the Threat model section above.)*

Live-auth cells (CollectorAttacker) use a **fresh user per trial** so the
lockout counter (`failedAttempts`, 3 → 5-min lock) never carries across trials;
counters are never silently reset.

### Match criterion (fixed before any run)

A cell is **MATCH** iff the pre-registered `predicted` value lies **inside the
observed 95% confidence interval** (binomial Wilson interval for probabilities, normal
interval for means). Otherwise it is a **MISMATCH**. There is no third category.

> **The rule as scored is `ci_low − ε ≤ predicted ≤ ci_high + ε` with ε = 1e−9, and ε was
> added *after* the pre-registration commit.** This paragraph used to state the rule
> without ε and to add "the criterion is not relaxed after seeing results". Both are
> contradicted by `deviations.md` **R1**, which records the edit (`9e2b5c4` → `fd7f3b6`),
> its stated reason (at `successes == n` the Wilson upper bound is exactly 1.0
> mathematically but evaluates to `1 − 1.1e−16` in float64 at n = 300 and n = 10000,
> though not at n = 1000), and its effect: **one row changes class**, `b_sweep.csv`
> B = UNLIMITED, from MISMATCH to the recorded MATCH. ε = 1e−9 is seven orders of
> magnitude below the reported precision and cannot mask a real gap, but the edit is a
> post-registration change to the scoring rule and this page may not say otherwise.
> `EVIDENCE_INDEX.md` states the ε rule as the package convention; `rederive_verdicts.py`
> implements it. Mismatching cells are reported separately — they are where the
analytic model is wrong.

### Controls (run before any real cell)

- `control_positive`: attacker submits the CORRECT answer → observed P must be 1.0.
- `control_negative`: attacker submits random garbage → observed P must be ≈0.

No real cell is run until both controls pass. Each result row records the full
boot configuration: `policy, L, mValues, defenseMode, B, r, rngMode, arm,
mailMode (NOOP|REAL), N, seed`. The A2 validation cell is run under `mailMode=REAL`
(real SMTP delay); no-op mail would falsely "validate" it at zero delay.
