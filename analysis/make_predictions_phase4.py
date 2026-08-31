#!/usr/bin/env python3
"""
Phase 4 pre-registration (SEPARATE commit, before running).
Out-of-sample validation of the CORRECTED M2 model P(recover)=P(K<=r-1) at
r in {4,7} (values NOT used to derive the correction), plus two E[k] axis points
pulled from the server-computed design_space.csv.

Output policy: the committed record is preregistration/predictions_phase4.csv and is
never written by this script (see analysis/prereg_guard.py). Default output is
results/generated/predictions_phase4.csv; existing files are not clobbered.
"""
import csv, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prereg_guard import resolve_out

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MC_TRIALS = 100_000

def select(policy, n, k, rng):
    if policy == "PREFIX_SUFFIX":
        return range(0, k) if rng.random() < 0.5 else range(n - k, n)
    if policy == "CONTIGUOUS":
        s = rng.randint(0, n - k); return range(s, s + k)
    return rng.sample(range(n), k)

def support_size(policy, ms, L):
    s = set()
    for m in ms:
        s |= (set(range(0, m)) | set(range(L - m, L))) if policy == "PREFIX_SUFFIX" else set(range(L))
    return len(s)

def sim_K(policy, ms, L, seed=0, trials=MC_TRIALS):
    target = support_size(policy, ms, L); rng = random.Random(seed); ks = []
    for _ in range(trials):
        cov = set(); k = 0
        while len(cov) < target and k < 100000:
            m = rng.choice(ms); cov.update(select(policy, L, m, rng)); k += 1
        ks.append(k)
    return ks

ms = [2, 3, 4]
# NOTE: attack-harness/analysis/fig5_rotation_viability.py imports the model by exec'ing
# everything ABOVE the `ms = [2, 3, 4]` line. Keep every side effect (argument parsing,
# file writing) BELOW this marker, or fig5 will try to parse its own argv.
OUT = resolve_out(ROOT, "predictions_phase4.csv", __doc__)
ks = sim_K("PREFIX_SUFFIX", ms, 6)
def p_le(r): return sum(1 for k in ks if k <= r) / len(ks)

rows = []
# corrected model, out-of-sample r in {4,7}: P(recover before rotation) = P(K <= r-1)
for r in (4, 7):
    rows.append({"attacker": "CollectorAttacker", "segment_policy": "PREFIX_SUFFIX", "tsw_length": 6,
                 "m_config": "agg", "defense_mode": f"M2_ON_r{r}", "metric": "P_recover_before_rotation",
                 "predicted": round(p_le(r - 1), 5),
                 "formula": f"CORRECTED: P(K<=r-1)=P(K<={r-1}) (seeded MC); out-of-sample"})

# E[k] axis validation points (server-computed, from design_space.csv)
ek = {}
with open(os.path.join(ROOT, "results", "design_space.csv")) as f:
    for r in csv.DictReader(f):
        ek[(r["policy"], r["tswLength"], r["m"])] = float(r["ekFunctional"])
for policy, L in (("CONTIGUOUS", "10"), ("ARBITRARY", "10")):
    rows.append({"attacker": "CollectorAttacker", "segment_policy": policy, "tsw_length": int(L),
                 "m_config": "agg", "defense_mode": "M2_OFF", "metric": "obs_to_first_live_auth",
                 "predicted": ek[(policy, L, "agg")],
                 "formula": "E[k]_functional (design_space.csv, server-computed MC)"})

out = OUT
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["attacker", "segment_policy", "tsw_length", "m_config",
                                      "defense_mode", "metric", "predicted", "formula"])
    w.writeheader(); w.writerows(rows)
print(f"wrote {out}")
for r in rows: print(" ", r["defense_mode"], r["metric"], "=", r["predicted"], "|", r["formula"])
