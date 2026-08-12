# -*- coding: utf-8 -*-
"""Calibration tables (replaces the cancelled forest-plot figure).

The calibration result is CATEGORICAL -- each cell either agrees or it does not -- so it
belongs in a table.  Two CSVs are written for typesetting:

  results/table2_summary.csv       3 rows: the headline counts
  results/tableA1_calibration.csv  21 rows: the full per-cell appendix table

Agreement criterion (the pre-registered one): ci_low <= prediction <= ci_high, i.e. the
prediction falls inside the observation's 95% CI.  The script first asserts that this
criterion reproduces the `match` column of results/table2_calibration.csv on all 21 rows,
so the counts below cannot drift from the recorded verdicts.  Nothing is hand-entered.
"""
import csv, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
RES = os.path.join(ROOT, "results")
ROWS = list(csv.DictReader(open(os.path.join(RES, "table2_calibration.csv"))))
assert len(ROWS) == 21, len(ROWS)

def agrees(pred, r):
    return float(r["ci_low"]) <= pred <= float(r["ci_high"])
def corrected(r):
    m = re.search(r"corrected P\(K<=r-1\)=([0-9.]+)", r["note"])
    return float(m.group(1)) if m else None
def is_oos(r):
    return "out-of-sample" in r["note"]
def deterministic(r):                      # zero-width CI: exact deterministic outcome
    return float(r["ci_high"]) - float(r["ci_low"]) == 0.0

# the criterion must reproduce the recorded verdicts before anything is counted
for r in ROWS:
    want = r["match"] == "MATCH"
    assert agrees(float(r["predicted"]), r) == want, (r["cell"], r["r"], r["match"])

# a readable, UNIQUE row name: `cell` alone repeats (shopping_p_sample x4, M2_OFF x3)
POL = {"PREFIX_SUFFIX": "prefix/suffix", "CONTIGUOUS": "contiguous", "ARBITRARY": "arbitrary"}
NAME = {
 ("control_positive", "PREFIX_SUFFIX", "6", "A3", "0"): "control, positive",
 ("control_negative", "PREFIX_SUFFIX", "6", "A3", "0"): "control, negative",
 ("shopping_p_sample", "PREFIX_SUFFIX", "6", "A3", "0"): "shopping A3, prefix/suffix L=6",
 ("replay", "PREFIX_SUFFIX", "6", "A3", "0"): "replay A3, prefix/suffix L=6",
 ("bruteforce", "PREFIX_SUFFIX", "6", "A3", "0"): "brute force A3, prefix/suffix L=6",
 ("shopping_p_sample", "ARBITRARY", "6", "A3", "0"): "shopping A3, arbitrary L=6",
 ("shopping_p_sample", "CONTIGUOUS", "8", "A3", "0"): "shopping A3, contiguous L=8",
 ("shopping_p_sample", "PREFIX_SUFFIX", "6", "A2", "0"): "shopping A2, prefix/suffix L=6",
 ("m1_budget_enforcement", "PREFIX_SUFFIX", "6", "A3", "0"): "M1 budget enforcement",
 ("m1p_resend_idempotent", "PREFIX_SUFFIX", "6", "A3", "0"): "M1' resend idempotence",
 ("shopping_capped", "PREFIX_SUFFIX", "6", "A3", "0"): "shopping, M1+M1' (B=3)",
 ("shopping_m1p", "PREFIX_SUFFIX", "6", "A3", "0"): "shopping, M1' alone",
 ("collector_M2_OFF", "PREFIX_SUFFIX", "6", "A3", "0"): "collector, M2 off, prefix/suffix L=6",
 ("collector_M2_OFF", "CONTIGUOUS", "10", "A3", "0"): "collector, M2 off, contiguous L=10",
 ("collector_M2_OFF", "ARBITRARY", "10", "A3", "0"): "collector, M2 off, arbitrary L=10",
 ("collector_M2_ON_r2", "PREFIX_SUFFIX", "6", "A3", "2"): "collector, M2 on, r=2",
 ("collector_M2_ON_r3", "PREFIX_SUFFIX", "6", "A3", "3"): "collector, M2 on, r=3",
 ("collector_M2_ON_r4", "PREFIX_SUFFIX", "6", "A3", "4"): "collector, M2 on, r=4",
 ("collector_M2_ON_r5", "PREFIX_SUFFIX", "6", "A3", "5"): "collector, M2 on, r=5",
 ("collector_M2_ON_r7", "PREFIX_SUFFIX", "6", "A3", "7"): "collector, M2 on, r=7",
 ("collector_M2_ON_r10", "PREFIX_SUFFIX", "6", "A3", "10"): "collector, M2 on, r=10",
}
def key(r): return (r["cell"], r["policy"], r["L"], r["arm"], r["r"])
assert set(map(key, ROWS)) == set(NAME), "row naming does not cover the 21 cells exactly"

# ---------------------------------------------------------------- Table A1 (21 rows)
a1 = []
BY_KEY = {key(r): r for r in ROWS}
for k in NAME:                             # emit in the grouped reading order, not CSV order
    r = BY_KEY[k]
    corr = corrected(r)
    if is_oos(r):
        verdict = "MATCH (out-of-sample)"
        corr = None                    # its `predicted` IS already the corrected model
    else:
        verdict = r["match"]
    a1.append({
        "cell": NAME[key(r)],
        "metric": r["metric"],
        "predicted": r["predicted"],
        "observed": r["observed"],
        "ci_low": "exact" if deterministic(r) else r["ci_low"],
        "ci_high": "exact" if deterministic(r) else r["ci_high"],
        "N": r["N"],
        "corrected_prediction": "" if corr is None else f"{corr:.3f}",
        "verdict": verdict,
    })
with open(os.path.join(RES, "tableA1_calibration.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(a1[0].keys())); w.writeheader(); w.writerows(a1)

# ---------------------------------------------------------------- Table 2 (3 rows)
n_pre = len(ROWS)
agreed_pre = sum(1 for r in ROWS if agrees(float(r["predicted"]), r))
# corrected model on the SAME cells: use the corrected prediction where one exists
agreed_corr = sum(1 for r in ROWS
                  if agrees(corrected(r) if corrected(r) is not None and not is_oos(r)
                            else float(r["predicted"]), r))
oos = [r for r in ROWS if is_oos(r)]
agreed_oos = sum(1 for r in oos if agrees(float(r["predicted"]), r))

summary = [{"stage": "pre-registered model", "cells": n_pre, "agreed": agreed_pre},
           {"stage": "corrected model, same cells", "cells": n_pre, "agreed": agreed_corr},
           {"stage": f"out-of-sample (r={','.join(sorted(r['r'] for r in oos))})",
            "cells": len(oos), "agreed": agreed_oos}]
with open(os.path.join(RES, "table2_summary.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["stage", "cells", "agreed"]); w.writeheader(); w.writerows(summary)

print("criterion ci_low <= predicted <= ci_high reproduces all 21 recorded verdicts")
for s in summary:
    print(f"  {s['stage']:<32} cells={s['cells']:<3} agreed={s['agreed']}")
print("  deterministic cells (ci written as 'exact'):",
      [NAME[key(r)] for r in ROWS if deterministic(r)])
print("  corrected_prediction filled on:",
      [a['cell'] for a in a1 if a['corrected_prediction']])
print("  out-of-sample rows:", [NAME[key(r)] for r in oos])
print("wrote results/table2_summary.csv and results/tableA1_calibration.csv")
