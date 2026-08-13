#!/usr/bin/env python3
"""
PRE-REGISTRATION generator for the D2 CLOSURE run (injected-delay A2 attack).

Context
-------
`results/deviations.md` D2: the public_smtp arm of Experiment C STEP B was never run
because smtp.gmail.com enforces a daily quota that the attack exhausts after ~435
messages. The win rates the manuscript quotes for that arm -- 0.83 / 0.26 / 0.02 at
omega = 24 / 140 / 1700 -- therefore remained MODEL, not measurement.

This run closes D2 with a CALIBRATED SUBSTITUTE, not a real public-SMTP measurement:
the app runs against the LOCAL loopback SMTP sink, but a 2.131 s artificial delay is
injected SERVER-SIDE at the javaMailSender.send() call in the request path
(dcas.experiment.mail-send-delay-ms), the same call site and the same synchronous
mechanism -- timed by the same DCAS_EMAIL_SEND_MS marker -- on which the real
public-SMTP p50 = 2.131 s was measured. Only the SOURCE of the latency is simulated.
See `results/deviations.md` D2 and `results/model_corrections.md` for the full framing.

What this generator does -- and what it deliberately does NOT do
----------------------------------------------------------------
`model_corrections.md` §9 established the central Experiment-C finding: N_window must
be MEASURED, not composed from a closed form over latency legs (the closed form was
wrong twice, in the same direction). So this generator does NOT compute N from
floor(90 / max(T_delivery, T_rtt)). It reads the MEASURED per-window issuance count
from the STEP 1 validity run (`results/injected_delay_windows.csv`) and uses its
median N as the sample budget:

    N_measured = median(issuances_completed over the 20 injected-delay windows)
    P_predicted = 1 - (1 - 1/omega)^N_measured

The same measured N is applied to all three omega cells, exactly as the registered
public_smtp design applied a single STEP A capacity (PREFIX_SUFFIX, median 41) to all
three public cells: at delivery-dominated latency (~2.13 s) the per-round cost is set
by the injected delay, and the tens-of-milliseconds of policy-dependent server-side
rule-generation cost is negligible against it, so N is effectively policy-independent
here (unlike the loopback regime of §9.7).

Registered scoring rule (identical to the rest of the package, deviations.md R1):
MATCH iff ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9, Wilson 95%.

Output policy: default results/generated/; never writes into preregistration/
(analysis/prereg_guard.py). The committed record is moved into preregistration/ by
hand (git mv) and committed BEFORE the attack (STEP 3) is run.
"""
import csv, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prereg_guard import resolve_out

INJECTED_DELAY_MS = 2131          # emulates Phase-2 public-SMTP p50 = 2.131 s
T_WINDOW = 90.0
CELLS = [(24, "PREFIX_SUFFIX", 6), (140, "CONTIGUOUS", 8), (1700, "ARBITRARY", 6)]
N_TRIALS = 50
N_WINDOWS = 20

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, "..")
windows_csv = os.path.join(root, "results", "injected_delay_windows.csv")


def _rows(path):
    """Read an observation CSV, skipping the leading '#' provenance banner.

    The injected-delay observation files carry a '#' comment line declaring that they
    are a calibrated substitute rather than a public-SMTP measurement; a bare
    csv.DictReader would silently take that line as the header."""
    with open(path) as fh:
        lines = [ln for ln in fh if not ln.lstrip().startswith("#")]
    return list(csv.DictReader(lines))


def _median_col(path, col, cast):
    vals = []
    if True:
        for r in _rows(path):
            v = r.get(col, "")
            if v not in ("", None):
                vals.append(cast(v))
    if not vals:
        sys.exit(f"no usable values for column {col} in {path}")
    return statistics.median(vals)


def p_success(omega, n):
    return 1.0 - (1.0 - 1.0 / omega) ** n


if not os.path.exists(windows_csv):
    sys.exit(f"STEP 1 output not found: {windows_csv}\n"
             "Run the injected-delay validity windows first; the prediction is "
             "derived from the MEASURED per-window issuance count, never a closed form.")

n_measured = int(round(_median_col(windows_csv, "issuances_completed", float)))
t_del_med = round(_median_col(windows_csv, "T_delivery_median_s", float), 6)
t_rtt_med = round(_median_col(windows_csv, "T_rtt_s", float), 6)

out = resolve_out(root, "predictions_injected_delay.csv", __doc__)

rows = []
for omega, policy, L in CELLS:
    rows.append({
        "environment": "local_sink",          # physical env: loopback sink + injected delay
        "substitute_for": "public_smtp",       # what this calibrated run stands in for
        "omega": omega,
        "segment_policy": policy,
        "tsw_length": L,
        "arm": "A2",
        "defense_mode": "NONE",
        "injected_delay_ms": INJECTED_DELAY_MS,
        "T_delivery_measured_s": t_del_med,
        "T_rtt_measured_s": t_rtt_med,
        "T_window_s": T_WINDOW,
        "N_window_predicted": n_measured,      # MEASURED median (STEP 1), not a closed form
        "N_windows_step_a": N_WINDOWS,
        "N_trials": N_TRIALS,
        "P_predicted": round(p_success(omega, n_measured), 6),
        "formula": f"1-(1-1/{omega})^N_measured  (N_measured={n_measured}, "
                   f"median issuances/90s over {N_WINDOWS} injected-delay windows)",
        "basis": "CALIBRATED SUBSTITUTE for public_smtp: loopback sink + 2.131 s "
                 "server-side injected mail-send delay; NOT a real public-SMTP "
                 "measurement (deviations.md D2)",
    })

cols = ["environment", "substitute_for", "omega", "segment_policy", "tsw_length",
        "arm", "defense_mode", "injected_delay_ms", "T_delivery_measured_s",
        "T_rtt_measured_s", "T_window_s", "N_window_predicted", "N_windows_step_a",
        "N_trials", "P_predicted", "formula", "basis"]
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

# --- the design note, emitted beside the CSV so the rule is registered with the numbers
n_windows_seen = len(_rows(windows_csv))
md = out[:-4] + ".md" if out.endswith(".csv") else out + ".md"
with open(md, "w", encoding="utf-8") as f:
    f.write(f"""# PRE-REGISTRATION — D2 closure run (injected-delay A2 attack)

Written and committed **after** the STEP 1 validity check and **before** any attack
trial was run. The commit order is the evidence; this file is never regenerated.

## What is registered

Arm A2 / MAILBOX, `defense_mode = NONE`, three cells, omega in {{24, 140, 1700}},
realised by the segment policy / TSW length the server is booted at (24 =
PREFIX_SUFFIX L=6, 140 = CONTIGUOUS L=8, 1700 = ARBITRARY L=6) — the same mapping
Experiments B and C used. **{N_TRIALS} trials per cell**, each trial a real
{T_WINDOW:.0f} s wall-clock window, early success ends the window and scores the trial
a success.

## The environment is a CALIBRATED SUBSTITUTE, not a public relay

The app runs against the loopback SMTP sink with a **{INJECTED_DELAY_MS} ms artificial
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
the STEP 1 validity run over {n_windows_seen} windows
(`results/injected_delay_windows.csv`):

    N_measured  = {n_measured}
    P_predicted = 1 - (1 - 1/omega)^{n_measured}

| omega | segment policy | L | N_measured | P_predicted |
|---|---|---|---|---|
""")
    for r in rows:
        f.write(f"| {r['omega']} | {r['segment_policy']} | {r['tsw_length']} | "
                f"{r['N_window_predicted']} | {r['P_predicted']:.6f} |\n")
    f.write(f"""
The same measured N is applied to all three cells: at delivery-dominated latency
(~{t_del_med:.3f} s per round) the per-round cost is set by the injected delay, and the
policy-dependent server-side rule-generation cost is negligible against it, so N is
effectively policy-independent here — unlike the loopback regime of §9.7, where it was
not. Measured alongside N in STEP 1: `T_delivery` median {t_del_med} s, `T_rtt` median
{t_rtt_med} s.

## Registered scoring rule

MATCH iff `ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9`, Wilson 95 % — the rule the
rest of the package is scored with (`results/deviations.md` R1). No other criterion
will be introduced afterwards.

## Registered stopping rule

Each cell costs roughly {N_TRIALS} x {T_WINDOW:.0f} s plus setup, and the omega = 140
and omega = 1700 cells mostly run the full window, so the three cells together are a
multi-hour run. If the time budget binds, `N_trials` may be **reduced**; any reduction
and the value actually used will be written to `results/deviations.md` and recorded in
the observation file. No cell will be re-run selectively to change a verdict: an
aborted cell is re-run **in its entirety** (`deviations.md` R7), and the runner's
integrity gate (`errs > 0` -> no row written) is left in force.

## Registered direction of interest

These three P values — {' / '.join(f"{r['P_predicted']:.2f}" for r in rows)} — are the
numbers `figures/fig4_shopping_feasibility.png` marks at T = 2.131 s and the manuscript
quotes as 0.83 / 0.26 / 0.02. Until now they were model output only. If the observed
win rates fall inside their Wilson intervals, the marked values are supported by
measurement **in a calibrated substitute environment**; that is a weaker claim than a
public-relay measurement and will be reported as such.
""")

print(f"wrote {out}")
print(f"wrote {md}")
print(f"  N_measured (median issuances/90s, STEP 1) = {n_measured}")
print(f"  T_delivery_measured median = {t_del_med} s   T_rtt median = {t_rtt_med} s")
for r in rows:
    print(f"    local_sink(inj) omega={r['omega']:>5}  N={r['N_window_predicted']:>4}  "
          f"P_pred={r['P_predicted']:.6f}")
