#!/usr/bin/env python3
"""
Join observed harness results (results/attack_results.csv) with the pre-registered
predictions and classify each cell MATCH/MISMATCH by the fixed criterion:
predicted lies inside the observed 95% CI. Writes results/comparison.csv and prints
the raw predicted-vs-observed table, MATCH and MISMATCH listed separately.
"""
import csv, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

OMEGA_BY = {("PREFIX_SUFFIX", 6): 24, ("PREFIX_SUFFIX", 8): 24, ("PREFIX_SUFFIX", 10): 24,
            ("CONTIGUOUS", 6): 92, ("CONTIGUOUS", 8): 140, ("CONTIGUOUS", 10): 188,
            ("ARBITRARY", 6): 1700, ("ARBITRARY", 8): 5180, ("ARBITRARY", 10): 12450}

def predicted_for(row):
    """Pre-registered predicted value + source for an observed cell."""
    cell = row["cell"]; L = row["L"]; policy = row["policy"]
    om = OMEGA_BY.get((policy, int(L)))
    def ek_lookup(mtag, metric):
        with open(os.path.join(ROOT, "preregistration", "predictions.csv")) as f:
            for r in csv.DictReader(f):
                if (r["attacker"] == "CollectorAttacker" and r["segment_policy"] == policy
                        and r["tsw_length"] == L and r["defense_mode"] == mtag and r["metric"] == metric):
                    return float(r["predicted"]), f"preregistration/predictions.csv:{mtag}"
        return None, "n/a"
    if cell == "shopping_p_sample":
        return 1.0 / om, "1/|Omega|"
    if cell == "replay":
        return 1.0 / om, "1/|Omega|"
    if cell == "bruteforce":
        return 3.0 / (2 ** 25.20), "3/2^H(m=2) (LOWER BOUND)"  # smallest m -> largest attacker P
    if cell == "collector_M2_OFF":
        return ek_lookup("M2_OFF", "obs_to_first_live_auth")
    if cell.startswith("collector_M2_ON"):
        r = cell.split("_r")[-1]
        return ek_lookup(f"M2_ON_r{r}", "P_recover_before_rotation")
    if cell in ("shopping_capped", "shopping_m1p"):
        dmap = {"shopping_capped": "BOTH", "shopping_m1p": "M1P_IDEMPOTENT"}
        with open(os.path.join(ROOT, "preregistration", "predictions.csv")) as f:
            for r in csv.DictReader(f):
                if (r["attacker"] == "Shopping_new_txn" and r["arm"] == "A3"
                        and r["defense_mode"] == dmap[cell] and r["metric"] == "P_success"
                        and r["segment_policy"] == policy and r["tsw_length"] == L):
                    return float(r["predicted"]), f"preregistration/predictions.csv:Shopping_new_txn/{dmap[cell]}"
        return None, "n/a"
    if cell == "m1_budget_enforcement":
        return float(row["B"]), "= B"
    if cell == "m1p_resend_idempotent":
        return 1.0, "1 distinct rule (idempotent)"
    return None, "n/a"

rows = []
with open(os.path.join(ROOT, "results", "attack_results.csv")) as f:
    for r in csv.DictReader(f):
        rows.append(r)

out = []
for r in rows:
    if r["cell"].startswith("control"):
        pred, src = (1.0, "control=1.0") if "positive" in r["cell"] else (0.0, "control=0")
    else:
        pred, src = predicted_for(r)
    lo, hi = float(r["ci_low"]), float(r["ci_high"])
    obs = float(r["observed"])
    match = "" if pred is None else ("MATCH" if lo <= pred <= hi else "MISMATCH")
    delta = "" if pred is None else round(obs - pred, 6)
    out.append({**r, "predicted": ("" if pred is None else round(pred, 6)),
                "pred_source": src, "delta": delta, "match": match})

cols = ["cell","attacker","arm","policy","L","mValues","defenseMode","B","r","mailMode",
        "metric","N","observed","ci_low","ci_high","predicted","pred_source","delta","match","seed"]
with open(os.path.join(ROOT, "results", "comparison.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(out)

def show(r):
    om = OMEGA_BY.get((r['policy'], int(r['L'])), "?")
    return (f"  {r['cell']:<26} {r['arm']:<3} |O|={om:<5} def={r['defenseMode']:<14} "
            f"obs={r['observed']:<9} CI[{r['ci_low']},{r['ci_high']}] "
            f"pred={r['predicted']} ({r['pred_source']}) d={r['delta']}")

print("=== MATCH ===")
for r in out:
    if r["match"] == "MATCH": print(show(r))
print("\n=== MISMATCH (model wrong here) ===")
for r in out:
    if r["match"] == "MISMATCH": print(show(r))
print("\n=== no prediction / diagnostic ===")
for r in out:
    if r["match"] == "": print(show(r))
