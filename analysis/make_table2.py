#!/usr/bin/env python3
"""Table 2 — calibration table (replaces the deleted fig1). Every observed cell with its
pre-registered prediction, 95% CI, N, MATCH/MISMATCH, and a note (corrected / OOS).
-> results/table2_calibration.csv"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def load(p): return list(csv.DictReader(open(os.path.join(ROOT, "results", p))))

# predicted + match keyed by (cell, policy, L, r)
pm = {}
for src in ("comparison.csv", "comparison_phase4.csv"):
    for r in load(src):
        pm[(r["cell"], r["policy"], r["L"], r.get("r", ""))] = (r.get("predicted", ""), r.get("match", ""))
corr = {int(r["r"]): float(r["p_corrected"]) for r in load("m2_corrected_curve.csv")}
OOS = {4, 7}

rows = []
for r in load("attack_results.csv"):
    key = (r["cell"], r["policy"], r["L"], r["r"])
    pred, match = pm.get(key, ("", ""))
    note = ""
    if r["cell"].startswith("control"):
        note = "harness control"
    elif r["cell"].startswith("collector_M2_ON_r"):
        rr = int(r["cell"].split("_r")[-1])
        if rr in OOS:
            note = f"out-of-sample; corrected P(K<=r-1)={corr[rr]:.3f}"
        elif match == "MISMATCH":
            note = f"MISMATCH; corrected P(K<=r-1)={corr[rr]:.3f} (see model_corrections.md)"
    rows.append({"cell": r["cell"], "attacker": r["attacker"], "arm": r["arm"], "policy": r["policy"],
                 "L": r["L"], "defenseMode": r["defenseMode"], "r": r["r"], "metric": r["metric"],
                 "predicted": pred, "observed": r["observed"], "ci_low": r["ci_low"], "ci_high": r["ci_high"],
                 "N": r["N"], "match": match, "note": note})

cols = ["cell", "attacker", "arm", "policy", "L", "defenseMode", "r", "metric",
        "predicted", "observed", "ci_low", "ci_high", "N", "match", "note"]
with open(os.path.join(ROOT, "results", "table2_calibration.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(f"wrote results/table2_calibration.csv ({len(rows)} rows)")
for r in rows:
    print(f"  {r['cell']:<24} {r['metric']:<24} pred={r['predicted']:<8} obs={r['observed']:<8} "
          f"N={r['N']:<6} {r['match']:<9} {r['note']}")
