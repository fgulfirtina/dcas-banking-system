#!/usr/bin/env python3
"""
Re-derive the CI + verdict columns of an experiment CSV from its RECORDED
observations. This creates no new data: (ci_low, ci_high, P_observed, delta,
verdict) are pure functions of (successes, N, P_predicted), so running this is
idempotent and auditable.

Why it exists: the verdict rule `ci_low <= P_predicted <= ci_high` was evaluated on
raw float64. At successes == N the Wilson upper bound is mathematically exactly 1.0
but evaluates to 1 - 1.1e-16, which flipped the B=UNLIMITED cell of b_sweep.csv to
MISMATCH even though P_predicted, P_observed and ci_high all print as 1.0. The rule
now carries EPS = 1e-9 (seven orders of magnitude below the reported 6-dp precision,
so it cannot mask a real disagreement). This script re-applies the corrected rule to
already-recorded rows.

Usage: python rederive_verdicts.py <csv> [--n-col N] [--succ-col successes]
"""
import argparse, csv, os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import harness as H

EPS = 1e-9

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--n-col", default="N")
    ap.add_argument("--succ-col", default="successes")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv)))
    if not rows:
        print("empty csv"); sys.exit(1)
    cols = list(rows[0].keys())
    changed = 0
    for r in rows:
        n = int(r[a.n_col]); k = int(r[a.succ_col])
        pred = float(r["P_predicted"])
        p_obs, lo, hi = H.wilson(k, n)
        new = "MATCH" if (lo - EPS <= pred <= hi + EPS) else "MISMATCH"
        old = r.get("verdict")
        r["P_observed"] = round(p_obs, 6)
        r["ci_low"] = round(lo, 6); r["ci_high"] = round(hi, 6)
        r["delta"] = round(p_obs - pred, 6)
        r["verdict"] = new
        if old != new:
            changed += 1
            print(f"  verdict {old} -> {new}  (row {r.get('B', r.get('omega'))}: "
                  f"{k}/{n}, pred={pred}, CI=[{lo:.6f},{hi:.6f}])")
    with open(a.csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    print(f"re-derived {len(rows)} rows in {a.csv}; {changed} verdict(s) changed")

if __name__ == "__main__":
    main()
