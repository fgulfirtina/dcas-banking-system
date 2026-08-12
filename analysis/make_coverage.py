#!/usr/bin/env python3
"""
Coverage accounting (mandatory): for every pre-registered cell in preregistration/predictions.csv,
mark status = RUN | PARTIAL | DROPPED with a reason. No silent skips. -> results/coverage.csv
"""
import csv, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# (policy,L) whose per-sample match rate p=1/|Omega| was measured directly (p_sample)
RAN_P = {("PREFIX_SUFFIX", "6"), ("CONTIGUOUS", "8"), ("ARBITRARY", "6")}

def classify(r):
    a, arm, pol, L, m, d, met = (r["attacker"], r["arm"], r["segment_policy"], r["tsw_length"],
                                 r["m_config"], r["defense_mode"], r["metric"])
    if met == "E_sessions_to_match":
        return "DROPPED", "diagnostic; E=|Omega| not directly timed (p_per_sample measured instead)"
    if arm == "A2":
        return "DROPPED", "A2 computed analytically (guardrail #1); validated by p under REAL mail (mailMode=REAL cell)"
    if a == "Shopping_new_txn" and arm == "A3" and met == "P_success":
        if d == "NONE" and (pol, L) in RAN_P:
            return "RUN", "p_sample measured p=1/|Omega|; P=1-(1-p)^N_A3 derived"
        if d in ("M1_BUDGET", "BOTH") and (pol, L) == ("PREFIX_SUFFIX", "6"):
            return "RUN", "shopping_capped + m1_budget enforcement (|Omega|=24)"
        if d == "M1P_IDEMPOTENT" and (pol, L) == ("PREFIX_SUFFIX", "6"):
            return "RUN", "shopping_m1p (|Omega|=24)"
        return "DROPPED", "other (policy,L,defense) not booted (time)"
    if a == "ResendShopping":
        if (pol, L) == ("PREFIX_SUFFIX", "6") and d in ("M1P_IDEMPOTENT", "BOTH"):
            return "RUN", "m1p_resend distinct_rules=1 -> P_success=0"
        if arm == "A3":
            return "DROPPED", "other |Omega|/defense not booted (time)"
        return "DROPPED", "A1 arm derived from measured p (time)"
    if a == "ReplayAttacker":
        if (pol, L) == ("PREFIX_SUFFIX", "6"):
            return "RUN", "replay live, |Omega|=24"
        return "DROPPED", "p measured via p_sample; replay-verify at this |Omega| dropped (time)"
    if a == "BruteForceAttacker":
        return ("RUN", "bruteforce live") if m == "2" else ("DROPPED", "one representative m run (all ~0)")
    if a == "CollectorAttacker":
        if (pol, L, m) == ("PREFIX_SUFFIX", "6", "agg"):
            return "RUN", "collector live (as-shipped): M2_OFF + M2_ON r in {2,3,5,10}"
        return "DROPPED", "other (policy,L,m) collector cell needs a dedicated boot (time)"
    if met.endswith("CONTRAST"):
        if str(r["omega"]) == "1700":
            return "RUN", "5b: p_sample |Omega|=1700 measured -> A1 derived"
        return "PARTIAL", "5a: m1_budget enforcement measured at |Omega|=24"
    if arm == "A1":
        return "DROPPED", "A1 lockout-bounded, derived from measured p; direct full-run dropped (time)"
    return "DROPPED", "not booted (time)"

preds = list(csv.DictReader(open(os.path.join(ROOT, "preregistration", "predictions.csv"))))
out = []
for r in preds:
    st, reason = classify(r)
    out.append({**{k: r[k] for k in ("attacker","arm","segment_policy","tsw_length","m_config",
                                     "omega","defense_mode","metric","predicted")}, "status": st, "reason": reason})

with open(os.path.join(ROOT, "results", "coverage.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

from collections import Counter
c = Counter(o["status"] for o in out)
print(f"coverage.csv: {len(out)} cells -> {dict(c)}")
