#!/usr/bin/env python3
"""
PRE-REGISTRATION generator for EXPERIMENT A (B sweep, lockout fixed = 3).
Written and committed BEFORE the harness runs. Deterministic (no RNG).

Model: arm A3/ORACLE, Shopping_new_txn, as-shipped PREFIX_SUFFIX L=6, |Omega|=24.
Per-sample match prob p = 1/|Omega|. With a server-enforced issuance budget B the
attacker gets at most B fresh rules per window, so
    P_success(B) = 1 - (1 - 1/|Omega|)^B.
For B = UNLIMITED the attacker is bounded only by how many issue+read round-trips
fit in the TOTP validity window: N_A3 = floor(T_window / (2 * T_rtt)), giving
    P_success(UNLIMITED) = 1 - (1 - 1/|Omega|)^N_A3  (~1.0).

T_rtt is a MEASURED single HTTP round-trip (GET /api/account/balance, N=100) taken
just before this file was committed; value recorded below.

Output policy: the committed record is preregistration/predictions_bsweep.csv and is
never written by this script (see analysis/prereg_guard.py). Default output is
results/generated/predictions_bsweep.csv; existing files are not clobbered.
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prereg_guard import resolve_out

OMEGA = 24
LOCKOUT = 3           # FIXED across every cell (server MAX_FAILED_ATTEMPTS); never varied
T_WINDOW = 90.0
T_RTT = 0.0130164     # MEASURED, s (single round-trip, N=100)
N_A3 = int(T_WINDOW / (2 * T_RTT))   # = 3457

def geom(p, n):
    return 1.0 - (1.0 - p) ** n

here = os.path.dirname(os.path.abspath(__file__))
out = resolve_out(os.path.join(here, ".."), "predictions_bsweep.csv", __doc__)

rows = []
p = 1.0 / OMEGA
for B in (1, 2, 3, 5, 10):
    rows.append({"B": B, "lockout": LOCKOUT, "arm": "A3", "defenseMode": "M1_BUDGET",
                 "omega": OMEGA, "N": 10000, "P_predicted": round(geom(p, B), 6),
                 "formula": f"1-(1-1/{OMEGA})^{B}", "N_A3": "", "T_rtt_s": T_RTT,
                 "notes": "server-enforced budget B; lockout fixed=3, never exercised"})
rows.append({"B": "UNLIMITED", "lockout": LOCKOUT, "arm": "A3", "defenseMode": "NONE",
             "omega": OMEGA, "N": 10000, "P_predicted": round(geom(p, N_A3), 6),
             "formula": f"1-(1-1/{OMEGA})^N_A3", "N_A3": N_A3, "T_rtt_s": T_RTT,
             "notes": f"window-limited: N_A3=floor(90/(2*{T_RTT}))={N_A3}; ~1.0"})

cols = ["B", "lockout", "arm", "defenseMode", "omega", "N", "P_predicted",
        "formula", "N_A3", "T_rtt_s", "notes"]
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader(); w.writerows(rows)
print(f"wrote {out}  N_A3={N_A3}")
for r in rows:
    print(f"  B={r['B']:>9}  P_pred={r['P_predicted']}")
