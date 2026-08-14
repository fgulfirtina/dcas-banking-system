# PRE-REGISTRATION — R8 second operating point (loopback A2 attack)

Written and committed **after** this session's STEP A capacity measurement and **before
a single attack trial was run**. The commit order is the evidence; this file is never
regenerated.

## Why this run exists

`results/deviations.md` R8 records that the package's carrying quantity, `N_window`,
came out **1918** in the recorded Experiment-C session and **4327.5** in the R8
regression — same cell, same code, same machine, different session, **2.26x apart** —
and that **no run in the package recorded the host state** that would let the two be
reconciled. R8 stayed OPEN on two counts: the STEP B attack cells were never re-run, and
host state was never recorded.

This run re-runs all three loopback STEP B cells on the current machine state, with host
state recorded per row.

## The question, stated so it can fail

Not *"is N reproducible?"* — it is not, and `model_corrections.md` §9 reports that as a
finding. The question is:

> **Does `P = 1 - (1 - 1/omega)^N` hold in each session when `N` is that session's own
> measured capacity?**

If yes, R8's irreproducibility becomes a *validated property of the model* — the form is
right, the parameter is local, and it must be measured per run. If no, the model is
wrong at loopback latency and this package will report that instead.

## What is registered

Arm A2 / MAILBOX, `defense_mode = NONE`, `mail-send-delay-ms = 0`, loopback SMTP sink,
three cells, omega in {24, 140, 1700}, realised by the segment policy / TSW length the
server is booted at — the same mapping Experiments B and C used. **50 trials per
cell**, each a real 90 s wall-clock window; early success ends the window and
scores the trial a success.

## N is measured PER CELL, not computed and not shared

§9.4 gave up composing the budget from latency legs. §9.7 further measured the capacity
moving **1.37x across segment policies inside one session** (1918 at PREFIX_SUFFIX L=6
against 2623 at ARBITRARY L=6). At loopback latency the policy-dependent server-side
rule-generation cost is *not* negligible, so — unlike the injected-delay registration,
where delivery dominates and one N legitimately covers all three cells — STEP A was run
separately for each configuration and each cell is predicted from **its own** measured
capacity:

| omega | policy | L | STEP A windows | issuances per window | **N_cell** | T_round (s) | **P_predicted** |
|---|---|---|---|---|---|---|---|
| 24 | PREFIX_SUFFIX | 6 | 5 | 2358 2473 2544 2649 2662 | **2544** | 0.035388 | **1.000000** |
| 140 | CONTIGUOUS | 8 | 5 | 2047 2320 2324 2431 2442 | **2324** | 0.038744 | **1.000000** |
| 1700 | ARBITRARY | 6 | 5 | 2004 2306 2479 2582 2599 | **2479** | 0.036309 | **0.767453** |

## Host state of this session, recorded

The thing R8 says was missing. Medians over this session's STEP A windows:

| omega | CPU load % | cores / logical | clock MHz (max) | mem avail / total MB | procs | uptime h |
|---|---|---|---|---|---|---|
| 24 | 16.1 | 6 / 12 | 2011 (3301) | 3131 / 15710 | 352 | 14.7 |
| 140 | 35.8 | 6 / 12 | 2011 (3301) | 1721 / 15710 | 371 | 14.9 |
| 1700 | 17 | 6 / 12 | 2011 (3301) | 2691 / 15710 | 368 | 15.1 |

**Caveat registered up front:** on this platform the reported clock is the nominal base
clock and does not track boost or thermal throttling, so `host_cpu_mhz` bounds the
frequency question rather than answering it. The host is a laptop with a known thermal
problem, which is the mechanism `deviations.md` R8 already proposed for the 2.26x.

## The comparison this run is for

| operating point | N_window | T_round (s) |
|---|---|---|
| recorded Experiment C (2026-08-13) | 1918 | 0.046964 |
| R8 regression (2026-08-13, cold host) | 4327.5 | 0.020813 |
| **this run, omega = 24 (PREFIX_SUFFIX L=6)** | **2544** | 0.035388 |
| **this run, omega = 140 (CONTIGUOUS L=8)** | **2324** | 0.038744 |
| **this run, omega = 1700 (ARBITRARY L=6)** | **2479** | 0.036309 |

## Registered scoring rule

MATCH iff `ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9`, Wilson 95 % — the rule the
rest of the package is scored with (`results/deviations.md` R1). No other criterion will
be introduced afterwards.

## Registered power, stated before the run rather than after

At n = 50 the omega = 24 and omega = 140 cells are expected to saturate: any
budget of a few hundred predicts P = 1.000000 there, so **those two cells cannot
discriminate** and will not be reported as if they could. Only omega = 1700 sits where
candidate budgets separate, and even there n = 50 is a weak test — the
injected-delay run's omega = 1700 interval admitted budgets from 6 to 188. Whatever comes
out, the omega = 1700 cell will be reported as *consistent with* rather than *confirming*.

## Registered stopping rule

If the time budget binds, `N_trials` may be **reduced**; any reduction and the value
actually used will be written to `results/deviations.md` and to the observation file. No
cell will be re-run selectively to change a verdict: an aborted cell is re-run **in its
entirety** (`deviations.md` R7), and the runner's integrity gate (`errs > 0` -> no row
written) is left in force.

## Registered outcome interpretation, fixed in advance

- **All three MATCH** -> the model form holds at a third, independently measured
  operating point. R8 moves from "the numbers do not reproduce" to "the numbers do not
  reproduce and the model predicts each one from its own measured N", which is the
  substantive content of K3.
- **omega = 1700 MISMATCH** -> the model does not survive re-measurement. This will be
  reported as a falsification, and K3's positive side goes with it. It will not be
  rescued by re-deriving N after the fact.
