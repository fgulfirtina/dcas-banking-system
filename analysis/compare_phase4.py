#!/usr/bin/env python3
"""Phase-4 out-of-sample comparison: the 4 new collector cells vs the pre-registered
corrected-model predictions (preregistration/predictions_phase4.csv). MATCH iff predicted
in observed 95% CI. -> results/comparison_phase4.csv"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

pred = {}
for r in csv.DictReader(open(os.path.join(ROOT, "preregistration", "predictions_phase4.csv"))):
    pred[(r["attacker"], r["segment_policy"], r["tsw_length"], r["defense_mode"], r["metric"])] = float(r["predicted"])

def key_for(row):
    if row["cell"].startswith("collector_M2_ON"):
        return ("CollectorAttacker", row["policy"], row["L"], f"M2_ON_r{row['r']}", "P_recover_before_rotation")
    if row["cell"] == "collector_M2_OFF":
        return ("CollectorAttacker", row["policy"], row["L"], "M2_OFF", "obs_to_first_live_auth")
    return None

out = []
for row in csv.DictReader(open(os.path.join(ROOT, "results", "attack_results.csv"))):
    k = key_for(row)
    if k is None or k not in pred:
        continue
    p = pred[k]; lo = float(row["ci_low"]); hi = float(row["ci_high"]); obs = float(row["observed"])
    out.append({"cell": row["cell"], "policy": row["policy"], "L": row["L"], "r": row["r"],
                "observed": obs, "ci_low": lo, "ci_high": hi, "predicted": p,
                "delta": round(obs - p, 4), "match": "MATCH" if lo <= p <= hi else "MISMATCH"})

with open(os.path.join(ROOT, "results", "comparison_phase4.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

print("=== PHASE 4 OUT-OF-SAMPLE (corrected model) ===")
for r in out:
    print(f"  {r['cell']:<20} {r['policy']:<14} L={r['L']} r={r['r']:<2} "
          f"obs={r['observed']:<8} CI[{r['ci_low']},{r['ci_high']}] pred={r['predicted']:<8} "
          f"d={r['delta']:<8} -> {r['match']}")
