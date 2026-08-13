# PRE-REGISTRATION — D2 closure run (injected-delay A2 attack)

Written and committed **after** the STEP 1 validity check and **before** any attack
trial was run. The commit order is the evidence; this file is never regenerated.

## What is registered

Arm A2 / MAILBOX, `defense_mode = NONE`, three cells, omega in {24, 140, 1700},
realised by the segment policy / TSW length the server is booted at (24 =
PREFIX_SUFFIX L=6, 140 = CONTIGUOUS L=8, 1700 = ARBITRARY L=6) — the same mapping
Experiments B and C used. **50 trials per cell**, each trial a real
90 s wall-clock window, early success ends the window and scores the trial
a success.

## The environment is a CALIBRATED SUBSTITUTE, not a public relay

The app runs against the loopback SMTP sink with a **2131 ms artificial
delay injected server-side** at `javaMailSender.send()` in the request path
(`dcas.experiment.mail-send-delay-ms`). That is the same call site, the same
synchronous blocking mechanism and the same `DCAS_EMAIL_SEND_MS` marker on which the
real public-SMTP p50 = 2.131 s was measured; **only the source of the latency is
simulated**. There is no sleep on the attacker side. This substitutes for the
`public_smtp` STEP B cells that the provider's daily quota made unrunnable
(`results/deviations.md` D2), and it does **not** replace a measurement on a real
public relay.

## The prediction uses a MEASURED N, not a closed form

`results/model_corrections.md` §9 is explicit that the A2 sample budget must be
measured rather than composed from a closed form over latency legs — the closed form
was wrong twice, in the same direction. So N is **not** computed from
`floor(90 / max(T_delivery, T_rtt))`. It is the median issuances-per-window measured in
the STEP 1 validity run over 20 windows
(`results/injected_delay_windows.csv`):

    N_measured  = 41
    P_predicted = 1 - (1 - 1/omega)^41

| omega | segment policy | L | N_measured | P_predicted |
|---|---|---|---|---|
| 24 | PREFIX_SUFFIX | 6 | 41 | 0.825345 |
| 140 | CONTIGUOUS | 8 | 41 | 0.254655 |
| 1700 | ARBITRARY | 6 | 41 | 0.023836 |

The same measured N is applied to all three cells: at delivery-dominated latency
(~2.146 s per round) the per-round cost is set by the injected delay, and the
policy-dependent server-side rule-generation cost is negligible against it, so N is
effectively policy-independent here — unlike the loopback regime of §9.7, where it was
not. Measured alongside N in STEP 1: `T_delivery` median 2.146 s, `T_rtt` median
0.015118 s.

## Registered scoring rule

MATCH iff `ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9`, Wilson 95 % — the rule the
rest of the package is scored with (`results/deviations.md` R1). No other criterion
will be introduced afterwards.

## Registered stopping rule

Each cell costs roughly 50 x 90 s plus setup, and the omega = 140
and omega = 1700 cells mostly run the full window, so the three cells together are a
multi-hour run. If the time budget binds, `N_trials` may be **reduced**; any reduction
and the value actually used will be written to `results/deviations.md` and recorded in
the observation file. No cell will be re-run selectively to change a verdict: an
aborted cell is re-run **in its entirety** (`deviations.md` R7), and the runner's
integrity gate (`errs > 0` -> no row written) is left in force.

## Registered direction of interest

These three P values — 0.83 / 0.25 / 0.02 — are the
numbers `figures/fig4_shopping_feasibility.png` marks at T = 2.131 s and the manuscript
quotes as 0.83 / 0.26 / 0.02. Until now they were model output only. If the observed
win rates fall inside their Wilson intervals, the marked values are supported by
measurement **in a calibrated substitute environment**; that is a weaker claim than a
public-relay measurement and will be reported as such.
