#!/usr/bin/env python3
"""
Shopping-attack success as a GEOMETRIC function of challenge-space size and
delivery latency (NOT a binary feasible/infeasible threshold).

  P = 1 - (1 - 1/|Omega|)^N ,   N = floor(T_window / T_delivery)

T_window = 90 s (TOTP validity, verify checks +/-1 window).
T_delivery MEASURED = 2.131 s (p50, real Gmail SMTP path; see Phase 2 report).
A local-relay deployment would be < 0.1 s.

Writes results/shopping_feasibility.csv (feeds Figure 2 feasibility contours).
Pure analytic derivation from the MEASURED T_delivery and server-computed |Omega|.
"""
import csv, math, os

T_WINDOW = 90.0
T_DELIVERY = [0.05, 0.1, 0.5, 1.0, 2.0, 2.131, 5.0]
OMEGA = [8, 24, 92, 140, 188, 1700, 5180, 12450]
MEASURED = 2.131

def p_shopping(omega, n):
    return 1.0 - (1.0 - 1.0 / omega) ** n

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "..", "results")
os.makedirs(out, exist_ok=True)
path = os.path.join(out, "shopping_feasibility.csv")

rows = []
for t in T_DELIVERY:
    n = math.floor(T_WINDOW / t)
    for om in OMEGA:
        rows.append({"t_delivery_s": t, "omega": om, "N_sessions": n,
                     "P_shopping": round(p_shopping(om, n), 4),
                     "measured_delivery": (t == MEASURED)})

with open(path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["t_delivery_s", "omega", "N_sessions", "P_shopping", "measured_delivery"])
    w.writeheader()
    w.writerows(rows)

print(f"wrote {path} ({len(rows)} rows)")
print("\n=== P_shopping at MEASURED T_delivery=2.131s (N=42) ===")
n = math.floor(T_WINDOW / MEASURED)
for om in OMEGA:
    print(f"  |Omega|={om:6d} -> P={p_shopping(om, n)*100:5.1f}%")
print(f"\n=== local-relay deployment T_delivery=0.1s (N={math.floor(T_WINDOW/0.1)}) ===")
n = math.floor(T_WINDOW / 0.1)
for om in (24, 140, 1700, 12450):
    print(f"  |Omega|={om:6d} -> P={p_shopping(om, n)*100:5.1f}%")
