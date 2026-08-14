#!/usr/bin/env python3
"""
R8 — the operating-point comparison, computed rather than asserted.

`results/deviations.md` R8: the package's carrying quantity `N_window` came out 1918 in
the recorded Experiment-C session and 4327.5 in the R8 regression — same cell, same code,
same machine, different session, 2.26x apart — and nothing was recorded that could
reconcile them.

The question that decides whether that is a chaotic number or a model property is NOT
"does N reproduce" (it does not, and §9 reports that as a finding). It is:

    does P = 1 - (1 - 1/omega)^N hold in EACH session, against THAT session's own
    measured N?

This script answers it from the committed observation files only. It prints, per session
and per cell: the measured capacity, the registered prediction derived from it, the
observed win rate with its Wilson interval, and the package's own MATCH rule applied
unmodified (`ci_low - 1e-9 <= P_predicted <= ci_high + 1e-9`, deviations.md R1).

It also reports, for each cell, whether the cell could have discriminated at all — a
saturated cell that MATCHes is not evidence, and this package has been criticised for
reporting one without saying so (round-2 §2.3). Discrimination is measured by inverting
the observed Wilson interval back to the set of budgets consistent with it.
"""
import csv, math, os, sys

EPS = 1e-9
T_WINDOW = 90.0
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "results")


def rd(name):
    p = os.path.join(RES, name)
    if not os.path.exists(p):
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(l for l in fh if not l.lstrip().startswith("#")))


def p_success(omega, n):
    return 1.0 - (1.0 - 1.0 / omega) ** n


def budgets_for(omega, lo, hi, cap=200000):
    """Every integer budget N whose predicted P falls inside the observed interval.
    A cell that admits a huge range did not constrain the budget, whatever its verdict."""
    ns = [n for n in range(1, cap + 1) if lo - EPS <= p_success(omega, n) <= hi + EPS]
    return (ns[0], ns[-1]) if ns else None


def capacity(att_row, win_rows, omega):
    """This cell's own measured capacity, else the session's STEP A median for its
    configuration. Successful trials stop at the first match, so only trials that ran a
    full window measure the window (deviations.md S5)."""
    raw = (att_row.get("N_issuances_median_unsuccessful") or "").strip()
    if raw and float(raw) > 0:
        return int(round(float(raw))), "in-cell"
    # Fall back to STEP A windows of the same configuration if the session measured one.
    # Session 1 ran STEP A only at PREFIX_SUFFIX L=6, so its omega=140 and omega=1700
    # cells have no same-configuration capacity and borrow the session's only one --
    # which is exactly the defect that put the omega=1700 marker at the wrong x in fig 4.
    same = sorted(int(r["issuances_completed"]) for r in win_rows
                  if int(r["omega"]) == omega)
    src = "STEP A"
    if not same:
        same = sorted(int(r["issuances_completed"]) for r in win_rows)
        src = "STEP A*"          # * = borrowed from a DIFFERENT configuration
    if not same:
        return None, "none"
    mid = same[len(same) // 2] if len(same) % 2 else \
        (same[len(same) // 2 - 1] + same[len(same) // 2]) / 2
    return int(round(mid)), src


SESSIONS = [
    ("session 1 — recorded Experiment C (2026-08-13)",
     "rate_enforced_attack.csv", "rate_enforced_windows.csv", "local_sink"),
    ("session 2 — R8 second operating point (2026-08-14)",
     "r8_second_point_attack.csv", "r8_second_point_windows.csv", None),
]

print("=" * 100)
print("R8 OPERATING POINTS — does the model hold in each session against that session's own N?")
print("=" * 100)

any_rows = False
for title, att_f, win_f, env in SESSIONS:
    att = [r for r in rd(att_f) if env is None or r.get("environment") == env]
    win = [r for r in rd(win_f) if env is None or r.get("environment") == env]
    if not att:
        print(f"\n{title}\n  (no observations committed)")
        continue
    any_rows = True
    print(f"\n{title}")
    print(f"  {'omega':>6} {'policy':<14} {'N':>6} {'src':<8} {'P_model':>9} "
          f"{'P_obs':>8} {'95% CI':>22} {'verdict':<9} budgets consistent with the CI")
    for r in sorted(att, key=lambda x: int(x["omega"])):
        om = int(r["omega"])
        n, src = capacity(r, win, om)
        obs = float(r["P_observed"]); lo = float(r["ci_low"]); hi = float(r["ci_high"])
        if n is None:
            print(f"  {om:>6} {r.get('policy',''):<14} {'?':>6} {'none':<8} "
                  f"{'—':>9} {obs:>8.6f} [{lo:.6f},{hi:.6f}] "
                  f"{'NOT SCORED':<9} no capacity measured in this session")
            continue
        mod = p_success(om, n)
        ok = "MATCH" if (lo - EPS <= mod <= hi + EPS) else "MISMATCH"
        b = budgets_for(om, lo, hi)
        span = f"{b[0]}–{b[1]}" if b else "none"
        disc = "SATURATED, cannot discriminate" if b and b[1] >= 100000 else ""
        print(f"  {om:>6} {r.get('policy',''):<14} {n:>6} {src:<8} {mod:>9.6f} "
              f"{obs:>8.6f} [{lo:.6f},{hi:.6f}] {ok:<9} {span} {disc}")

if not any_rows:
    sys.exit(0)

print("\n" + "-" * 100)
print("CAPACITY ACROSS SESSIONS (the R8 spread itself)")
print("-" * 100)
pts = []
for lbl, f, env, col in [
        ("recorded Exp C, PS L=6", "rate_enforced_windows.csv", "local_sink", 24),
        ("R8 regression, PS L=6 (new binary)", "r8_regression_windows.csv", None, 24),
        ("R8 second point, PS L=6", "r8_second_point_windows.csv", None, 24)]:
    rows = [r for r in rd(f) if (env is None or r.get("environment") == env)
            and int(r["omega"]) == col
            and (r.get("binary") in (None, "", "new_with_knob_delay0") or "binary" not in r)]
    if not rows:
        continue
    ns = sorted(int(r["issuances_completed"]) for r in rows)
    mid = ns[len(ns) // 2] if len(ns) % 2 else (ns[len(ns) // 2 - 1] + ns[len(ns) // 2]) / 2
    trs = sorted(float(r["T_round_median_s"]) for r in rows if r["T_round_median_s"])
    tr = trs[len(trs) // 2] if len(trs) % 2 else (trs[len(trs) // 2 - 1] + trs[len(trs) // 2]) / 2
    tag = rows[0].get("host_run_tag", "unrecorded")
    loads = sorted(float(r["host_cpu_load_pct"]) for r in rows
                   if (r.get("host_cpu_load_pct") or "unrecorded") != "unrecorded")
    load = f"{loads[len(loads)//2]:.1f}% (median)" if loads else "unrecorded"
    pts.append((lbl, mid, tr, len(ns), tag, load))
    print(f"  {lbl:<38} N={mid:>8}  T_round={tr:.6f}s  windows={len(ns):>2}  "
          f"host_load={load:<11} tag={tag}")
if len(pts) > 1:
    vals = [p[1] for p in pts]
    print(f"\n  spread across sessions: {min(vals)} .. {max(vals)}  "
          f"= {max(vals)/min(vals):.2f}x   (same cell, same code, same machine)")
print("\nRead this with deviations.md R8. Reproducibility of N is NOT claimed anywhere;")
print("what is under test is whether the model form survives each session's own N.")
