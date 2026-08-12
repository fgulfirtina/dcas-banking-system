#!/usr/bin/env python3
"""
PRE-REGISTRATION of analytic predictions, written BEFORE the attack harness runs.
(Correction v2 — still no observations; see commit message for rationale.)

Model constants (grounded in earlier measurement / server computation):
  T_window   = 90 s        (TOTP validity: verify accepts current +/-1 window)
  T_delivery = 2.131 s      (MEASURED p50, real Gmail SMTP path; Phase 2)
  T_rtt      = 0.0137 s      (MEASURED p50 fast HTTP round-trip; GET /login, N=100)
  N_A2 = floor(T_window / T_delivery)        = 42     (email-limited samples)
  N_A3 = floor(T_window / (2 * T_rtt))       = 3284   (ORACLE: 2 round-trips/sample,
                                                        issue + read-rule, no email)
  lockout    = 3 wrong answers -> account locks
  BUDGET_B   = 3            (M1 challenge-issuance budget used in experiments)

Attackers (v2 correction #1): ResendShoppingAttacker (resends within the SAME
pending transaction) and Shopping_new_txn (opens a NEW transaction / new nonce)
are SEPARATE. M1' (idempotent issuance) closes ONLY ResendShopping; Shopping_new_txn
still draws fresh rules by varying the nonce, so M1' alone does not stop it.

OUTPUT POLICY (reviewer round-2, finding 5.1)
  The committed pre-registration record lives in `preregistration/` and is NEVER
  written by this script. The default output is `results/generated/predictions.csv`,
  the script REFUSES to overwrite an existing file unless `--force` is given, and it
  refuses outright to write anywhere under `preregistration/`. Re-running this
  generator therefore produces a comparison artefact, never a replacement record.
"""
import csv, hashlib, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prereg_guard import resolve_out

T_WINDOW = 90.0
T_DELIVERY = 2.131
# T_rtt: the PHASE-3 measurement (GET /login, N=100, 2026-07-31). It is SUPERSEDED for
# all new work by 0.0130164 s (GET /api/account/balance, N=100, 2026-08-11 — an
# authenticated JSON endpoint, so a better proxy for the attacker's issue round-trip),
# which gives N_A3 = 3457. See results/model_corrections.md section 7.
# It is deliberately NOT updated here: this script is the generator OF the frozen record
# in preregistration/predictions.csv, and changing the constant would make the script
# describe a record it did not produce. The numeric consequence of the two values is
# tabulated in section 7 — exactly one prediction family moves (|Omega|=1700, arm A3,
# unbudgeted: 0.85519 -> 0.86921) and no calibration verdict depends on it.
T_RTT = 0.0137
N_A2 = math.floor(T_WINDOW / T_DELIVERY)          # 42
N_A3 = math.floor(T_WINDOW / (2 * T_RTT))         # 3284 (current value would be 3457)
LOCKOUT = 3
BUDGET_B = 3
MC_TRIALS = 100_000
MC_SEED = 0

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, "..")

# Output path is resolved BEFORE the 100 000-trial Monte-Carlo, so a bad invocation
# fails in milliseconds instead of after several minutes of simulation.
out = resolve_out(root, "predictions.csv", __doc__)

def geom(p, n):
    return 1.0 - (1.0 - p) ** n

OMEGA = {("PREFIX_SUFFIX", 6): 24, ("CONTIGUOUS", 6): 92,
         ("CONTIGUOUS", 8): 140, ("ARBITRARY", 6): 1700}

# ---- seeded Monte-Carlo for the K distribution (M2 P(K<=r), correction #2) ----
def select(policy, n, k, rng):
    if policy == "PREFIX_SUFFIX":
        return range(0, k) if rng.random() < 0.5 else range(n - k, n)
    if policy == "CONTIGUOUS":
        s = rng.randint(0, n - k); return range(s, s + k)
    return rng.sample(range(n), k)  # ARBITRARY

def support_size(policy, ms, L):
    s = set()
    for m in ms:
        s |= (set(range(0, m)) | set(range(L - m, L))) if policy == "PREFIX_SUFFIX" else set(range(L))
    return len(s)

def _stable_seed(seed, policy, L, ms):
    # EXPLICIT, process-independent seed. The previous version used Python's
    # built-in hash((policy, L, tuple(ms))), which is randomized per process
    # (PYTHONHASHSEED), so this script was NOT reproducible (reviewer N2). A
    # SHA-256 digest of the config gives a fixed per-cell seed across runs.
    h = hashlib.sha256(f"{seed}|{policy}|{L}|{tuple(ms)}".encode()).hexdigest()
    return int(h[:16], 16)

def sim_K(policy, ms, L, trials=MC_TRIALS, seed=MC_SEED):
    target = support_size(policy, ms, L)
    rng = random.Random(_stable_seed(seed, policy, L, ms))
    ks = []
    for _ in range(trials):
        cov = set(); k = 0
        while len(cov) < target and k < 100000:
            m = rng.choice(ms); cov.update(select(policy, L, m, rng)); k += 1
        ks.append(k)
    return ks

rows = []
def add(attacker, arm, policy, L, mcfg, omega, defense, metric, predicted, formula, notes=""):
    rows.append({"attacker": attacker, "arm": arm, "segment_policy": policy, "tsw_length": L,
                 "m_config": mcfg, "omega": omega, "defense_mode": defense, "metric": metric,
                 "predicted": round(predicted, 5) if isinstance(predicted, float) else predicted,
                 "formula": formula, "notes": notes})

# ---- Shopping_new_txn & ResendShopping across arms x defense modes ----
for (policy, L), om in OMEGA.items():
    p = 1.0 / om
    for defense in ("NONE", "M1_BUDGET", "M1P_IDEMPOTENT", "BOTH"):
        for arm, Nbase in (("A1", LOCKOUT), ("A2", N_A2), ("A3", N_A3)):
            budget_capped = defense in ("M1_BUDGET", "BOTH")
            # Shopping_new_txn: new nonce -> fresh rule even under M1' -> only budget caps it
            N = min(Nbase, BUDGET_B) if budget_capped else Nbase
            add("Shopping_new_txn", arm, policy, L, "agg", om, defense, "P_success",
                geom(p, N), f"1-(1-1/{om})^{N}",
                ("A2 computed=1-(1-p_A3)^42" if arm == "A2" else
                 ("N_A3=floor(90/(2*RTT))" if arm == "A3" else "lockout-capped")))
            add("Shopping_new_txn", arm, policy, L, "agg", om, defense, "E_sessions_to_match",
                float(om), "E=|Omega|", "capped by budget" if budget_capped else "")
            # ResendShopping: idempotent modes return SAME rule on resend -> ~0
            if defense in ("M1P_IDEMPOTENT", "BOTH"):
                Pr, fr = 0.0, "M1' returns same rule on resend within a transaction"
            elif defense == "M1_BUDGET":
                Pr, fr = geom(p, min(Nbase, BUDGET_B)), f"1-(1-1/{om})^{min(Nbase, BUDGET_B)}"
            else:
                Pr, fr = geom(p, Nbase), f"1-(1-1/{om})^{Nbase}"
            add("ResendShopping", arm, policy, L, "agg", om, defense, "P_success", Pr, fr,
                "A2 computed" if arm == "A2" else "")

# ---- Explicit contrast predictions (correction #5) ----
add("Shopping_new_txn", "A3", "PREFIX_SUFFIX", 6, "agg", 24, "M1_BUDGET", "P_success_CONTRAST",
    geom(1/24, BUDGET_B), "= A1/NONE = 1-(1-1/24)^3",
    "CONTRAST-5a: M1 erases the challenge-visibility (A3) advantage -> equals blind A1/NONE")
add("Shopping_new_txn", "A1", "ARBITRARY", 6, "agg", 1700, "NONE", "P_success_CONTRAST",
    geom(1/1700, LOCKOUT), "1-(1-1/1700)^3",
    "CONTRAST-5b: blind attacker bounded by LOCKOUT not |Omega|; cf A1/|Omega|=24=0.120")

# ---- ReplayAttacker (baseline) ----
for (policy, L), om in OMEGA.items():
    add("ReplayAttacker", "A1", policy, L, "agg", om, "NONE", "P_success",
        1.0 / om, f"1/|Omega|=1/{om}", "Q-collision, 1 blind attempt")

# ---- BruteForceAttacker (baseline) — bounds, labeled (correction #3) ----
for m, H in ((2, 25.20), (3, 27.83), (4, 30.46)):
    add("BruteForceAttacker", "A1", "PREFIX_SUFFIX", 6, str(m), 24, "NONE", "P_success",
        LOCKOUT / (2 ** H), f"{LOCKOUT}/2^H(m), H={H}",
        "LOWER BOUND on attacker success: assumes UNIFORM-RANDOM TSW; user-chosen TSW "
        "(lower entropy) makes the attacker STRONGER. H(m) is an UPPER BOUND on secret entropy.")

# ---- CollectorAttacker: live-auth; M2_OFF=E[k]; M2_ON=P(K<=r) (correction #2) ----
collector_cells = [("PREFIX_SUFFIX", 6, "agg"), ("PREFIX_SUFFIX", 10, "agg"),
                   ("CONTIGUOUS", 10, "2"), ("CONTIGUOUS", 10, "4"), ("ARBITRARY", 10, "4")]
def ms_of(mcfg):
    return [2, 3, 4] if mcfg == "agg" else [int(mcfg)]
for policy, L, mcfg in collector_cells:
    ms = ms_of(mcfg)
    ks = sim_K(policy, ms, L)
    mean_k = sum(ks) / len(ks)
    om = OMEGA.get((policy, L), "")
    note = "as-shipped" if (policy, L, mcfg) == ("PREFIX_SUFFIX", 6, "agg") else ""
    add("CollectorAttacker", "A3", policy, L, mcfg, om, "M2_OFF", "obs_to_first_live_auth",
        mean_k, "E[K] (seeded MC of support-recovery)", note)
    for r in (2, 3, 5, 10):
        p_le = sum(1 for k in ks if k <= r) / len(ks)
        add("CollectorAttacker", "A3", policy, L, mcfg, om, f"M2_ON_r{r}", "P_recover_before_rotation",
            p_le, f"P(K<=r={r}) from K-distribution (seeded MC, {MC_TRIALS} trials)",
            "attacker must recover support within r observed completions before TSW rotates")

os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["attacker", "arm", "segment_policy", "tsw_length", "m_config",
                                      "omega", "defense_mode", "metric", "predicted", "formula", "notes"])
    w.writeheader(); w.writerows(rows)
print(f"wrote {out} ({len(rows)} cells).  N_A2={N_A2}  N_A3={N_A3}")
print("Shopping_new_txn A3 |O|=24 NONE:", round(geom(1/24, N_A3), 4),
      " |O|=1700 NONE:", round(geom(1/1700, N_A3), 4), " |O|=140 NONE:", round(geom(1/140, N_A3), 4))
print("Collector as-shipped E[K]~", round(sum(sim_K('PREFIX_SUFFIX',[2,3,4],6))/MC_TRIALS, 3),
      "(server design_space=3.50)")
