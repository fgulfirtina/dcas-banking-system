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
python analysis/make_predictions.py        # -> results/predictions.csv
```
Shopping success is geometric: `P = 1 − (1 − 1/|Ω|)^N`, `N = T_window / T_delivery`.

## Pre-registration (attack experiments)

`results/predictions.csv` records the analytic prediction for every attack cell
(P_success, E[k], with the formula each came from). It is committed **as a
separate commit that precedes any harness result commit** — the git commit order
is the evidence that the predictions were fixed before the observations were
collected. Harness result CSVs carry `predicted` / `observed` / `delta` columns
against this file.

A2/MAILBOX is **computed, not run**: `P_A2 = 1 − (1 − p_A3)^N`, with `p_A3`
measured in the ORACLE arm and `N = T_window / T_delivery`. A single validation
cell is run with the real email delay to confirm the computation matches empirics.

Live-auth cells (CollectorAttacker) use a **fresh user per trial** so the
lockout counter (`failedAttempts`, 3 → 5-min lock) never carries across trials;
counters are never silently reset.

### Match criterion (fixed before any run)

A cell is **MATCH** iff the pre-registered `predicted` value lies **inside the
observed 95% confidence interval** (`ci_low ≤ predicted ≤ ci_high`; binomial
Wilson interval for probabilities, normal interval for means). Otherwise it is a
**MISMATCH**. There is no third category, and the criterion is not relaxed after
seeing results. Mismatching cells are reported separately — they are where the
analytic model is wrong.

### Controls (run before any real cell)

- `control_positive`: attacker submits the CORRECT answer → observed P must be 1.0.
- `control_negative`: attacker submits random garbage → observed P must be ≈0.

No real cell is run until both controls pass. Each result row records the full
boot configuration: `policy, L, mValues, defenseMode, B, r, rngMode, arm,
mailMode (NOOP|REAL), N, seed`. The A2 validation cell is run under `mailMode=REAL`
(real SMTP delay); no-op mail would falsely "validate" it at zero delay.
