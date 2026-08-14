#!/usr/bin/env python3
"""
PRE-REGISTRATION generator for the R8 SECOND OPERATING POINT (loopback A2 attack).

Why this run exists
-------------------
`results/deviations.md` R8 is the single item the final reviewer called a
"lone rejecter". The package's carrying quantity, the per-window issuance budget
N_window, was measured at **1918** in the recorded Experiment-C session and at
**4327.5** in the R8 regression run -- the same cell, the same code, the same
machine, a different session, **2.26x apart** -- and NO run in the package recorded the
host state that would let the two be reconciled. They could only be observed to differ.

R8 therefore stayed OPEN with two named gaps:
  (1) only STEP A, only omega = 24, only 4 windows had been re-run; the STEP B attack
      cells were never re-run on the new binary;
  (2) no run recorded host state.

This run closes both. It re-runs all three loopback attack cells (omega = 24, 140, 1700)
rate-enforced, 50 trials each, on the CURRENT machine state, with host state recorded on
every row (`exp_c_rate_enforced.py`, columns `host_*`).

The question it asks -- and it is falsifiable
---------------------------------------------
Not "is N reproducible?" -- it demonstrably is not, and that is `model_corrections.md`
sec. 9's finding, not a defect of this run. The question is the one that decides whether
irreproducibility is a *chaotic* number or a *validated model property*:

    Does P = 1 - (1 - 1/omega)^N hold in EACH session when N is that session's OWN
    measured capacity?

If it does, R8's 2.26x stops being an unexplained failure and becomes exactly what
sec. 9.4 claims: the model FORM is right and its parameter is local, so the parameter
must be measured per run. If it does not, the model is wrong and this file will say so.

What this generator does -- and what it deliberately does NOT do
----------------------------------------------------------------
It does NOT compute N from a closed form over latency legs. That form was wrong twice in
the same direction (sec. 8, sec. 9) and sec. 9.4 gave it up. N is read from the STEP A
windows of THIS session.

It also does NOT apply one N to all three cells. That is what
`make_predictions_injected_delay.py` legitimately does, because at ~2.13 s per round the
delivery delay dominates and the policy-dependent server-side cost is negligible beside
it. At loopback latency it is NOT negligible: sec. 9.7 measured 1918 (PREFIX_SUFFIX L=6)
against 2623 (ARBITRARY L=6) in one session, a 1.37x spread across exactly this axis.
So STEP A is run separately for each of the three configurations and each cell is
predicted from ITS OWN measured capacity:

    N_cell      = median(issuances_completed) over this session's STEP A windows
                  for that (policy, L)
    P_predicted = 1 - (1 - 1/omega)^N_cell

Registered scoring rule (identical to the rest of the package, deviations.md R1):
MATCH iff ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9, Wilson 95%.

Output policy: default results/generated/; never writes into preregistration/
(analysis/prereg_guard.py). The record is moved into preregistration/ by hand (git mv)
and committed BEFORE any attack trial is run.

Usage
-----
  python analysis/make_predictions_r8_second_point.py --step-a <step_a.csv>
"""
import argparse, csv, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prereg_guard import resolve_out

T_WINDOW = 90.0
CELLS = [(24, "PREFIX_SUFFIX", 6), (140, "CONTIGUOUS", 8), (1700, "ARBITRARY", 6)]
N_TRIALS = 50

# The two operating points already in the package, for the comparison this run exists to
# make.  Both are recorded observations, not estimates:
#   deviations.md R8 table / results/rate_enforced_windows.csv  -> 1918, T_round 0.046964
#   results/r8_regression_windows.csv                           -> 4327.5, T_round 0.020813
PRIOR_POINTS = [("recorded Experiment C (2026-08-13)", 1918, 0.046964),
                ("R8 regression (2026-08-13, cold host)", 4327.5, 0.020813)]

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, "..")

# prereg_guard.resolve_out() runs its own argparse over --out / --force, so this
# generator's own flag is taken with parse_known_args and the rest is handed through
# unchanged. The guard still owns the output policy.
ap = argparse.ArgumentParser(add_help=False)
ap.add_argument("--step-a", required=True,
                help="STEP A windows CSV produced by this session's capacity run")
args, REST = ap.parse_known_args()

if not os.path.exists(args.step_a):
    sys.exit(f"STEP A output not found: {args.step_a}\n"
             "Measure this session's capacity first; the prediction is derived from the "
             "MEASURED per-window issuance count, never a closed form.")


def rows_of(path):
    with open(path) as fh:
        lines = [ln for ln in fh if not ln.lstrip().startswith("#")]
    return list(csv.DictReader(lines))


def p_success(omega, n):
    return 1.0 - (1.0 - 1.0 / omega) ** n


STEP_A = rows_of(args.step_a)
out = resolve_out(root, "predictions_r8_second_point.csv", __doc__, argv=REST)


def cell_windows(policy, L):
    return [r for r in STEP_A
            if r["policy"] == policy and int(r["L"]) == L
            and (r.get("err") or "") == "" and int(r.get("send_failures") or 0) == 0]


def host_of(ws, col):
    """Host state as recorded on this session's windows.  Anything the runner could not
    sample is written through as `unrecorded` rather than guessed."""
    vals = []
    for r in ws:
        v = (r.get(col) or "").strip()
        if v and v != "unrecorded":
            try:
                vals.append(float(v))
            except ValueError:
                pass
    if not vals:
        return "unrecorded"
    m = statistics.median(vals)
    return int(m) if float(m).is_integer() else round(m, 1)


rows = []
for omega, policy, L in CELLS:
    ws = cell_windows(policy, L)
    if not ws:
        sys.exit(f"no clean STEP A windows for {policy} L={L} in {args.step_a}")
    ns = [int(r["issuances_completed"]) for r in ws]
    trs = [float(r["T_round_median_s"]) for r in ws if r["T_round_median_s"]]
    n_cell = int(round(statistics.median(ns)))
    rows.append({
        "environment": "local_sink",
        "operating_point": "r8_second_point_2026-08-14",
        "omega": omega,
        "segment_policy": policy,
        "tsw_length": L,
        "arm": "A2",
        "defense_mode": "NONE",
        "injected_delay_ms": 0,
        "T_window_s": T_WINDOW,
        "N_windows_step_a": len(ws),
        "N_window_step_a_values": " ".join(str(x) for x in sorted(ns)),
        "N_window_predicted": n_cell,
        "T_round_measured_s": round(statistics.median(trs), 6) if trs else "unrecorded",
        "T_delivery_measured_s": host_of(ws, "T_delivery_median_s"),
        "T_rtt_measured_s": host_of(ws, "T_rtt_s"),
        "N_trials": N_TRIALS,
        "P_predicted": round(p_success(omega, n_cell), 6),
        "host_cpu_load_pct": host_of(ws, "host_cpu_load_pct"),
        "host_cpu_cores": host_of(ws, "host_cpu_cores"),
        "host_cpu_logical": host_of(ws, "host_cpu_logical"),
        "host_cpu_mhz": host_of(ws, "host_cpu_mhz"),
        "host_cpu_max_mhz": host_of(ws, "host_cpu_max_mhz"),
        "host_mem_avail_mb": host_of(ws, "host_mem_avail_mb"),
        "host_mem_total_mb": host_of(ws, "host_mem_total_mb"),
        "host_procs": host_of(ws, "host_procs"),
        "host_uptime_h": host_of(ws, "host_uptime_h"),
        "formula": f"1-(1-1/{omega})^N_cell  (N_cell={n_cell}, median issuances/90s over "
                   f"{len(ws)} STEP A windows of THIS session at {policy} L={L})",
        "basis": "SECOND OPERATING POINT for deviations.md R8. N is measured per cell in "
                 "this session, never computed; host state recorded on every row.",
    })

cols = list(rows[0].keys())
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

md = out[:-4] + ".md" if out.endswith(".csv") else out + ".md"
with open(md, "w", encoding="utf-8") as f:
    f.write(f"""# PRE-REGISTRATION — R8 second operating point (loopback A2 attack)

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
three cells, omega in {{24, 140, 1700}}, realised by the segment policy / TSW length the
server is booted at — the same mapping Experiments B and C used. **{N_TRIALS} trials per
cell**, each a real {T_WINDOW:.0f} s wall-clock window; early success ends the window and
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
""")
    for r in rows:
        f.write(f"| {r['omega']} | {r['segment_policy']} | {r['tsw_length']} | "
                f"{r['N_windows_step_a']} | {r['N_window_step_a_values']} | "
                f"**{r['N_window_predicted']}** | {r['T_round_measured_s']} | "
                f"**{r['P_predicted']:.6f}** |\n")
    f.write(f"""
## Host state of this session, recorded

The thing R8 says was missing. Medians over this session's STEP A windows:

| omega | CPU load % | cores / logical | clock MHz (max) | mem avail / total MB | procs | uptime h |
|---|---|---|---|---|---|---|
""")
    for r in rows:
        f.write(f"| {r['omega']} | {r['host_cpu_load_pct']} | {r['host_cpu_cores']} / "
                f"{r['host_cpu_logical']} | {r['host_cpu_mhz']} ({r['host_cpu_max_mhz']}) | "
                f"{r['host_mem_avail_mb']} / {r['host_mem_total_mb']} | {r['host_procs']} | "
                f"{r['host_uptime_h']} |\n")
    f.write(f"""
**Caveat registered up front:** on this platform the reported clock is the nominal base
clock and does not track boost or thermal throttling, so `host_cpu_mhz` bounds the
frequency question rather than answering it. The host is a laptop with a known thermal
problem, which is the mechanism `deviations.md` R8 already proposed for the 2.26x.

## The comparison this run is for

| operating point | N_window | T_round (s) |
|---|---|---|
""")
    for name, n, tr in PRIOR_POINTS:
        f.write(f"| {name} | {n} | {tr} |\n")
    for r in rows:
        f.write(f"| **this run, omega = {r['omega']} ({r['segment_policy']} "
                f"L={r['tsw_length']})** | **{r['N_window_predicted']}** | "
                f"{r['T_round_measured_s']} |\n")
    f.write(f"""
## Registered scoring rule

MATCH iff `ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9`, Wilson 95 % — the rule the
rest of the package is scored with (`results/deviations.md` R1). No other criterion will
be introduced afterwards.

## Registered power, stated before the run rather than after

At n = {N_TRIALS} the omega = 24 and omega = 140 cells are expected to saturate: any
budget of a few hundred predicts P = 1.000000 there, so **those two cells cannot
discriminate** and will not be reported as if they could. Only omega = 1700 sits where
candidate budgets separate, and even there n = {N_TRIALS} is a weak test — the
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
""")

print(f"wrote {out}")
print(f"wrote {md}")
for r in rows:
    print(f"  omega={r['omega']:>5} {r['segment_policy']:<14} L={r['tsw_length']}  "
          f"N_cell={r['N_window_predicted']:>5}  T_round={r['T_round_measured_s']}  "
          f"P_pred={r['P_predicted']:.6f}  (windows: {r['N_window_step_a_values']})")
