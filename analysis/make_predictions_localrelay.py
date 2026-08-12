#!/usr/bin/env python3
"""
PRE-REGISTRATION generator for EXPERIMENT B (local-relay A2 cells).
Written AFTER the delivery latency was measured (that measurement is an input) but
BEFORE the attack cells were run, and committed in that order. Deterministic.

Measured input (results/local_relay_latency.csv, N=100, local SMTP sink):
    min 4 ms | p50 6 ms | p90 7 ms | p95 8 ms | max 11 ms
    T_delivery_median = 0.006 s      (vs 2.131 s on the real Gmail path)

Model (the manuscript's A2 formula, with the MEASURED T):
    N_window = floor(T_window / T_delivery)          T_window = 90 s
    P_success = 1 - (1 - 1/omega)^(T_window / T_delivery)

The point of the cell: at 2.131 s the model gives P = 0.83 / 0.26 / 0.02 for
omega = 24 / 140 / 1700, i.e. large omega looks protective. At a production-grade
relay latency the same formula gives ~1.0 for ALL THREE, i.e. the protection the
design attributes to challenge-space size disappears. That was previously only
computed; these predictions are registered so it can be MEASURED.

Output policy: the committed record is preregistration/predictions_localrelay.csv and
is never written by this script (see analysis/prereg_guard.py). Default output is
results/generated/predictions_localrelay.csv; existing files are not clobbered.
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prereg_guard import resolve_out

T_WINDOW = 90.0
T_MEDIAN = 0.006          # MEASURED p50, s (local SMTP sink, N=100)
T_GMAIL = 2.131           # measured p50 on the real Gmail path, for contrast
N_WINDOW = int(T_WINDOW / T_MEDIAN)     # 15000

def p_success(omega, t):
    return 1.0 - (1.0 - 1.0 / omega) ** (T_WINDOW / t)

CELLS = [(24, "PREFIX_SUFFIX", 6), (140, "CONTIGUOUS", 8), (1700, "ARBITRARY", 6)]

here = os.path.dirname(os.path.abspath(__file__))
out = resolve_out(os.path.join(here, ".."), "predictions_localrelay.csv", __doc__)

rows = []
for omega, policy, L in CELLS:
    rows.append({
        "omega": omega, "segment_policy": policy, "tsw_length": L, "arm": "A2",
        "defense_mode": "NONE", "T_delivery_median": T_MEDIAN, "N_window": N_WINDOW,
        "N_trials": 1000,
        "P_predicted": round(p_success(omega, T_MEDIAN), 6),
        "formula": f"1-(1-1/{omega})^(90/{T_MEDIAN})",
        "P_at_gmail_2131ms": round(p_success(omega, T_GMAIL), 6),
        "notes": "local SMTP relay; delivery latency measured before this file was written",
    })

cols = ["omega", "segment_policy", "tsw_length", "arm", "defense_mode",
        "T_delivery_median", "N_window", "N_trials", "P_predicted", "formula",
        "P_at_gmail_2131ms", "notes"]
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader(); w.writerows(rows)
print(f"wrote {out}   T_med={T_MEDIAN}s  N_window={N_WINDOW}")
for r in rows:
    print(f"  omega={r['omega']:>5}  P_pred={r['P_predicted']:.6f}   "
          f"(same formula at Gmail 2.131 s: {r['P_at_gmail_2131ms']:.4f})")
