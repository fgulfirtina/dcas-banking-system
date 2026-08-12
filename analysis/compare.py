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

def m_config_of(row):
    """Map an observed row's mValues to the pre-registration's `m_config` key.

    `preregistration/predictions.csv` registers a cell per m-configuration:
    a single-m cell is keyed by that m ("2", "3", "4"), and a cell run over the
    whole m set is keyed "agg". The harness records the m set it ran as a
    dash-joined list (`mValues`, e.g. "2-3-4"), so a multi-m run is "agg".

    Without this key the lookups below match on (attacker, policy, L,
    defense_mode, metric) only, which is NOT unique: CONTIGUOUS L=10 M2_OFF has
    an m=2 row (16.22939) and an m=4 row (10.67363), and ARBITRARY L=10 M2_OFF
    has an m=4 row (6.47807). The observed cells are all "2-3-4" = agg, so the
    unfiltered lookup returned the first per-m row and scored two aggregate
    observations against single-m predictions, producing spurious MISMATCHes.
    """
    ms = [x for x in row["mValues"].split("-") if x]
    return ms[0] if len(ms) == 1 else "agg"

def predicted_for(row):
    """Pre-registered predicted value + source for an observed cell."""
    cell = row["cell"]; L = row["L"]; policy = row["policy"]; mcfg = m_config_of(row)
    om = OMEGA_BY.get((policy, int(L)))
    def ek_lookup(mtag, metric):
        with open(os.path.join(ROOT, "preregistration", "predictions.csv")) as f:
            for r in csv.DictReader(f):
                if (r["attacker"] == "CollectorAttacker" and r["segment_policy"] == policy
                        and r["tsw_length"] == L and r["m_config"] == mcfg
                        and r["defense_mode"] == mtag and r["metric"] == metric):
                    return float(r["predicted"]), f"preregistration/predictions.csv:{mtag}/m={mcfg}"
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
                        and r["segment_policy"] == policy and r["tsw_length"] == L
                        and r["m_config"] == mcfg):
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

def phase4_registered(row):
    """True if this cell's prediction lives in predictions_phase4.csv instead.

    Phase 4 registered four collector cells that predictions.csv does not carry
    (PREFIX_SUFFIX L=6 r=4 and r=7; CONTIGUOUS L=10 and ARBITRARY L=10 M2_OFF).
    They are scored by compare_phase4.py -> results/comparison_phase4.csv. Naming
    the file here keeps `n/a` from reading as `unregistered`.
    """
    if not row["cell"].startswith("collector"):
        return False
    dm = "M2_OFF" if row["cell"] == "collector_M2_OFF" else f"M2_ON_r{row['r']}"
    with open(os.path.join(ROOT, "preregistration", "predictions_phase4.csv")) as f:
        return any(r["attacker"] == "CollectorAttacker" and r["segment_policy"] == row["policy"]
                   and r["tsw_length"] == row["L"] and r["defense_mode"] == dm
                   for r in csv.DictReader(f))

out = []
for r in rows:
    if r["cell"].startswith("control"):
        pred, src = (1.0, "control=1.0") if "positive" in r["cell"] else (0.0, "control=0")
    else:
        pred, src = predicted_for(r)
        if pred is None and phase4_registered(r):
            src = "registered in predictions_phase4.csv -> scored in comparison_phase4.csv"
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
