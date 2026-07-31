#!/usr/bin/env python3
"""
PRE-REGISTRATION of analytic predictions, written BEFORE the attack harness runs.
Committed as a separate commit so commit order proves the predictions predate the
observations. Every predicted value carries the formula it came from.

Model constants (all grounded in earlier measurement / server computation):
  T_window   = 90 s      (TOTP validity: verify accepts current +/-1 window)
  T_delivery = 2.131 s   (MEASURED p50, real Gmail SMTP path; Phase 2)
  N_A2       = floor(T_window / T_delivery) = 42   (email-limited sample budget)
  lockout    = 3 wrong answers -> account locks (MAX_FAILED_ATTEMPTS)
  E[k]_functional : taken from results/design_space.csv (server-computed Monte-Carlo)

Arms:
  A1/BLIND  : attacker cannot see Q -> must blind-SUBMIT R_t1; each wrong submit
              counts toward lockout -> <= 3 submits per window.
  A2/MAILBOX: A3 reweighted by the email budget:  P = 1-(1-p)^N_A2 .  (COMPUTED, not run,
              except one validation cell run with real delay.)
  A3/ORACLE : attacker reads Q per sample (no submit -> no lockout); fast sampling.
"""
import csv, math, os

T_WINDOW = 90.0
T_DELIVERY = 2.131
N_A2 = math.floor(T_WINDOW / T_DELIVERY)     # 42
LOCKOUT = 3
BUDGET_B = 3                                  # M1 challenge budget used in experiments

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, "..")

def geom(p, n):
    return 1.0 - (1.0 - p) ** n

# |Omega| set to sweep for shopping/replay (from server-computed design space)
OMEGA = {  # (policy, L) -> |Omega| (aggregate m={2,3,4})
    ("PREFIX_SUFFIX", 6): 24,
    ("CONTIGUOUS", 6): 92,
    ("CONTIGUOUS", 8): 140,
    ("ARBITRARY", 6): 1700,
}

# Load server-computed E[k]_functional for Collector predictions
ek = {}
ds = os.path.join(root, "results", "design_space.csv")
if os.path.exists(ds):
    with open(ds) as f:
        for r in csv.DictReader(f):
            ek[(r["policy"], int(r["tswLength"]), r["m"])] = float(r["ekFunctional"])

rows = []
def add(attacker, arm, policy, L, mcfg, omega, defense, metric, predicted, formula, notes=""):
    rows.append({"attacker": attacker, "arm": arm, "segment_policy": policy, "tsw_length": L,
                 "m_config": mcfg, "omega": omega, "defense_mode": defense, "metric": metric,
                 "predicted": round(predicted, 4) if isinstance(predicted, float) else predicted,
                 "formula": formula, "notes": notes})

# ---- ShoppingAttacker & ResendShoppingAttacker ----
for (policy, L), om in OMEGA.items():
    p = 1.0 / om
    for defense in ("NONE", "M1_BUDGET", "M1P_IDEMPOTENT", "BOTH"):
        # per-window sample budget by arm
        for arm, Nbase in (("A1", LOCKOUT), ("A2", N_A2), ("A3", 10_000)):
            # ShoppingAttacker (varies transaction => fresh rules even under M1P)
            if defense in ("M1_BUDGET", "BOTH"):
                N = min(Nbase, BUDGET_B)
            else:
                N = Nbase
            P = geom(p, N)
            add("ShoppingAttacker", arm, policy, L, "agg", om, defense, "P_success",
                P, f"1-(1-1/{om})^N, N=min(budget,{arm}_samples)={N}",
                "A2 computed" if arm == "A2" else "")
            add("ShoppingAttacker", arm, policy, L, "agg", om, defense, "E_sessions_to_match",
                float(om), "E=|Omega| (geometric mean)", "" if defense == "NONE" else "capped by budget")
            # ResendShoppingAttacker: idempotent modes return SAME rule on resend -> ~0
            if defense in ("M1P_IDEMPOTENT", "BOTH"):
                Pr = 0.0
                fr = "idempotent issuance returns same rule on resend"
            elif defense == "M1_BUDGET":
                Pr = geom(p, min(Nbase, BUDGET_B))
                fr = f"1-(1-1/{om})^{min(Nbase, BUDGET_B)}"
            else:
                Pr = geom(p, Nbase)
                fr = f"1-(1-1/{om})^{Nbase}"
            add("ResendShoppingAttacker", arm, policy, L, "agg", om, defense, "P_success",
                Pr, fr, "A2 computed" if arm == "A2" else "")

# ---- ReplayAttacker (baseline): send old R in new session, blind, 1 attempt ----
for (policy, L), om in OMEGA.items():
    add("ReplayAttacker", "A1", policy, L, "agg", om, "NONE", "P_success",
        1.0 / om, f"1/|Omega|=1/{om}", "Q-collision; theoretical 1/|Omega|")

# ---- BruteForceAttacker (baseline): guess composite answer under lockout ----
# As-shipped worst case for attacker: answer entropy ~ H(m); 3 tries.
for m, H in ((2, 25.20), (3, 27.83), (4, 30.46)):
    space = 2 ** H
    add("BruteForceAttacker", "A1", "PREFIX_SUFFIX", 6, str(m), 24, "NONE", "P_success",
        LOCKOUT / space, f"{LOCKOUT}/2^H(m), H={H}", "answer-space guessing under lockout")

# ---- CollectorAttacker: observations to first successful LIVE auth = E[k]_functional ----
collector_cells = [
    ("PREFIX_SUFFIX", 6, "agg"), ("PREFIX_SUFFIX", 10, "agg"),
    ("CONTIGUOUS", 10, "2"), ("CONTIGUOUS", 10, "4"),
    ("ARBITRARY", 10, "4"),
]
for policy, L, mcfg in collector_cells:
    val = ek.get((policy, L, mcfg))
    if val is None:
        continue
    om = OMEGA.get((policy, L), "")
    for m2 in ("OFF", "ON"):
        pred = val if m2 == "OFF" else "resets@r"
        note = "as-shipped" if (policy, L, mcfg) == ("PREFIX_SUFFIX", 6, "agg") else ""
        add("CollectorAttacker", "A3", policy, L, mcfg, om, f"M2_{m2}",
            "obs_to_first_live_auth", pred,
            "E[k]_functional (design_space.csv)" if m2 == "OFF" else "TSW rotates every r uses -> no full recovery",
            note)

out = os.path.join(root, "results", "predictions.csv")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["attacker", "arm", "segment_policy", "tsw_length", "m_config",
                                      "omega", "defense_mode", "metric", "predicted", "formula", "notes"])
    w.writeheader()
    w.writerows(rows)
print(f"wrote {out} ({len(rows)} predicted cells)")
# sanity echoes
print("as-shipped Collector E[k] prediction:", ek.get(("PREFIX_SUFFIX", 6, "agg")))
print("Shopping A2 |Omega|=24 NONE P:", round(geom(1/24, N_A2), 4), " |Omega|=140:", round(geom(1/140, N_A2), 4))
