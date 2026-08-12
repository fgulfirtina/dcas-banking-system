#!/usr/bin/env python3
"""
PRE-REGISTRATION generator for EXPERIMENT C (rate-enforced A2 delivery latency).

Written and committed BEFORE Experiment C was run. Deterministic: every number below
is closed-form arithmetic on two already-published measured inputs, so re-running this
script reproduces the record exactly.

What Experiment C tests
-----------------------
Experiment B never applied delivery latency as an intervention: it computed a sample
budget and handed the attacker that many samples with no per-sample wait (reviewer
round-2 §3.2; `results/model_corrections.md` §8.5). The model's entire content is *how
many samples the attacker gets in the window*, and that number was never measured.
Experiment C measures it, in two environments, and then runs the attack at the
measured rate.

Model under test — the CORRECTED A2 budget (`model_corrections.md` §8.4):

    N_window  = floor(T_window / max(T_delivery, T_rtt))       T_window = 90 s
    P_success = 1 - (1 - 1/omega)^N_window

Measured inputs (both already committed; neither is produced by this script):

    T_delivery, local SMTP sink   = 0.006    s   results/local_relay_latency.csv (N=100)
    T_delivery, public SMTP       = 2.131    s   Phase-2 Gmail p50, same DCAS_EMAIL_SEND_MS
                                                 marker (model_corrections.md 8.1 / 3.1)
    T_rtt                         = 0.0130164 s  model_corrections.md 7 (N=100)

So the registered budgets are:

    local_sink   max(0.006, 0.0130164) = 0.0130164 -> floor(90/0.0130164) = 6914
    public_smtp  max(2.131, 0.0130164) = 2.131     -> floor(90/2.131)     =   42

Registered design
-----------------
STEP A  20 real 90 s windows per environment. Primary registered quantity: the number
        of issuances a single sequential A2 attacker COMPLETES in the window. The
        model predicts 6914 (local_sink) and 42 (public_smtp). Reported min/p50/p90/max.

STEP B  the end-to-end shopping attack at the measured rate, omega in {24, 140, 1700}
        x both environments, 50 trials per cell, each trial a real 90 s window, early
        success ends the window and scores the trial a success. omega is realised by
        the segment policy / TSW length the server is booted at, the same mapping
        Experiment B used: 24 = PREFIX_SUFFIX L=6, 140 = CONTIGUOUS L=8,
        1700 = ARBITRARY L=6.

Registered scoring rule: MATCH iff ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9,
Wilson 95 % (z = 1.959964) — the rule the rest of the package is scored with
(`results/deviations.md` R1). No other criterion will be introduced afterwards.

Registered stopping rule (declared in advance so that using it is not a silent
deviation): the public_smtp cells send real mail through a third-party provider with
a daily quota, and the run has a 4-hour budget. If either binds, N_trials for the
public_smtp cells of STEP B may be reduced. Any reduction, and the value used, will be
written to `results/deviations.md` and the observation file records the N actually run.
The local_sink cells and all of STEP A are not covered by this clause.

Registered direction of interest: the loop the attacker must run is
request -> wait for delivery -> read the rule -> compare. When T_delivery dominates
(public_smtp) the model's single-cost approximation should be close. When it does not
(local_sink, where T_rtt is 2.2x T_delivery) the per-sample cost is a sum of legs and
not a max, so the measured N may fall materially below 6914. That outcome is a
finding about the model and will be reported as one; the model will not be refitted
to the data.

Output policy: the committed record is preregistration/predictions_rate_enforced.csv
and is never written by this script (analysis/prereg_guard.py). Default output is
results/generated/predictions_rate_enforced.csv.
"""
import csv, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prereg_guard import resolve_out

T_WINDOW = 90.0
T_RTT = 0.0130164          # measured, model_corrections.md 7 (N=100)

ENVIRONMENTS = [
    ("local_sink", 0.006,
     "loopback SMTP sink (smtp_sink.py); results/local_relay_latency.csv, N=100"),
    ("public_smtp", 2.131,
     "smtp.gmail.com:587 submission as shipped in application.properties; Phase-2 p50"),
]
CELLS = [(24, "PREFIX_SUFFIX", 6), (140, "CONTIGUOUS", 8), (1700, "ARBITRARY", 6)]

N_TRIALS = 50              # STEP B, per cell
N_WINDOWS = 20             # STEP A, per environment


def n_window(t_delivery):
    return int(math.floor(T_WINDOW / max(t_delivery, T_RTT)))


def p_success(omega, n):
    return 1.0 - (1.0 - 1.0 / omega) ** n


here = os.path.dirname(os.path.abspath(__file__))
out = resolve_out(os.path.join(here, ".."), "predictions_rate_enforced.csv", __doc__)

rows = []
for env, t_del, src in ENVIRONMENTS:
    n = n_window(t_del)
    for omega, policy, L in CELLS:
        rows.append({
            "environment": env,
            "omega": omega,
            "segment_policy": policy,
            "tsw_length": L,
            "arm": "A2",
            "defense_mode": "NONE",
            "T_delivery_s": t_del,
            "T_rtt_s": T_RTT,
            "T_window_s": T_WINDOW,
            "N_window_predicted": n,
            "N_windows_step_a": N_WINDOWS,
            "N_trials": N_TRIALS,
            "P_predicted": round(p_success(omega, n), 6),
            "formula": f"1-(1-1/{omega})^floor(90/max({t_del},{T_RTT}))",
            "delivery_source": src,
        })

cols = ["environment", "omega", "segment_policy", "tsw_length", "arm", "defense_mode",
        "T_delivery_s", "T_rtt_s", "T_window_s", "N_window_predicted",
        "N_windows_step_a", "N_trials", "P_predicted", "formula", "delivery_source"]
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

print(f"wrote {out}")
for env, t_del, _ in ENVIRONMENTS:
    print(f"  {env:<12} T_delivery={t_del:<8} T_rtt={T_RTT}  "
          f"N_window=floor(90/max) = {n_window(t_del)}")
for r in rows:
    print(f"    {r['environment']:<12} omega={r['omega']:>5}  N={r['N_window_predicted']:>5}  "
          f"P_pred={r['P_predicted']:.6f}")
