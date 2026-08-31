# -*- coding: utf-8 -*-
"""Calibration tables (replaces the cancelled forest-plot figure).

The calibration result is CATEGORICAL -- each cell either agrees or it does not -- so it
belongs in a table.  Two CSVs are written for typesetting:

  results/table2_summary.csv       the headline counts, one row per STAGE, each row
                                   carrying its own `independence` and
                                   `counts_as_a_test` so a circular count cannot be
                                   read as a validation (see the Table 2 block below)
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

# ---------------------------------------------------------------- Table 2 summary
#
# EVERY ROW CARRIES ITS OWN INDEPENDENCE.  The old three-row version reported
# "corrected model, same cells: 21/21" beside the two rows that are real tests, with
# nothing to tell them apart.  That row is circular -- the correction P(K<=r) ->
# P(K<=r-1) was DERIVED FROM these cells, so its agreement with them is definitional --
# and a reader who quotes it as a validation has been misled by the table, not by a
# misreading of it (reviewer round-1 N14, and the final round item 2).
#
# It is kept rather than deleted, because silently dropping a count is its own kind of
# dishonesty, but it is marked `independence = NONE - by construction` and
# `counts_as_a_test = no`.
n_pre = len(ROWS)
agreed_pre = sum(1 for r in ROWS if agrees(float(r["predicted"]), r))
# corrected model on the SAME cells: use the corrected prediction where one exists
agreed_corr = sum(1 for r in ROWS
                  if agrees(corrected(r) if corrected(r) is not None and not is_oos(r)
                            else float(r["predicted"]), r))
oos = [r for r in ROWS if is_oos(r)]
agreed_oos = sum(1 for r in oos if agrees(float(r["predicted"]), r))

summary = [
    # The stage label used to read "Phase-3 calibration cells", which merges two counts
    # that must stay apart: coverage.csv accounts for 178 PRE-REGISTERED Phase-3 cells of
    # which 19 were run (18 RUN + 1 PARTIAL), while this table has 21 ROWS because it also
    # carries the two Phase-4 out-of-sample cells (r=4, r=7) that are registered in
    # predictions_phase4.csv and are NOT among the 178.  21 - 2 = 19.  Written out here so
    # the CSV itself cannot be quoted as "21 of the 178 were run".
    {"stage": f"pre-registered model, all {n_pre} calibration cells "
              f"({n_pre - len(oos)} of the 178 Phase-3 cells that were run, "
              f"+ {len(oos)} Phase-4 out-of-sample cells not among the 178)",
     "cells": n_pre, "agreed": agreed_pre,
     "independence": "pre-registered", "counts_as_a_test": "yes",
     "note": "The registered prediction scored against the observation it was registered "
             "before. The disagreements are the M2 collector cells r=2/3/5; see "
             "model_corrections.md 1-5. COUNT NOTE: coverage.csv says 18 RUN + 1 PARTIAL "
             "of 178; this row's cell count is 21 because it adds the two Phase-4 "
             "out-of-sample cells. The two numbers must never be merged."},
    {"stage": "corrected M2 model, same cells",
     "cells": n_pre, "agreed": agreed_corr,
     "independence": "NONE - by construction", "counts_as_a_test": "no",
     "note": "IN-SAMPLE FIT, NOT AN INDEPENDENT RESULT. The correction P(K<=r) -> "
             "P(K<=r-1) was derived FROM these same cells, so agreement with them is "
             "definitional, not evidential. Retained only so the count is not silently "
             "dropped; it must never be quoted as a validation."},
    {"stage": f"out-of-sample: corrected M2 at r={' and r='.join(sorted(r['r'] for r in oos))}",
     "cells": len(oos), "agreed": agreed_oos,
     "independence": "out-of-sample", "counts_as_a_test": "yes",
     "note": "Registered at 40ff0a3 (predictions_phase4.csv) before the cells were run, "
             "and these points were NOT used to derive the correction. The package's "
             "only validation that is independent in BOTH prediction and parameter."},
]

# The injected-delay cells are a DIFFERENT kind of independence and get their own row
# rather than being folded into the one above.  Their prediction was registered before
# any trial existed, so the TRIAL data is out-of-sample -- but the N it was computed from
# was measured in the same session on the same host, so the PARAMETER is not independent.
# Only the capacity -> win-rate mapping is under test there.  Read from the observation
# file so this row cannot drift from it.
inj_path = os.path.join(RES, "injected_delay_attack.csv")
if os.path.exists(inj_path):
    with open(inj_path, newline="") as fh:
        inj = list(csv.DictReader(ln for ln in fh if not ln.lstrip().startswith("#")))
    if inj:
        omegas = ", ".join(sorted(inj, key=lambda r: int(r["omega"]))[i]["omega"]
                           for i in range(len(inj)))
        summary.append({
            "stage": f"out-of-sample trials, in-sample parameter: injected-delay A2 win "
                     f"rates, omega = {omegas}",
            "cells": len(inj),
            "agreed": sum(1 for r in inj if r["verdict"] == "MATCH"),
            "independence": "partial - prediction registered before any trial existed; "
                            "its N was measured in the same session",
            "counts_as_a_test": "yes (weak)",
            "note": "Registered at 740dd2d before a single trial existed, so the trial "
                    "data is out-of-sample; but N=41 came from STEP 1 windows of the same "
                    "session on the same host, so the parameter is not independent. "
                    "Deliberately NOT merged into the row above. Power is weak: at n=50 "
                    "the omega=1700 interval admits any budget from 6 to 188, so that "
                    "cell is consistent-with, never confirming (deviations.md D2)."})

SUMCOLS = ["stage", "cells", "agreed", "independence", "counts_as_a_test", "note"]
with open(os.path.join(RES, "table2_summary.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=SUMCOLS); w.writeheader(); w.writerows(summary)

print("criterion ci_low <= predicted <= ci_high reproduces all 21 recorded verdicts")
for s in summary:
    print(f"  cells={s['cells']:<3} agreed={s['agreed']:<3} "
          f"test={s['counts_as_a_test']:<10} [{s['independence']}]\n"
          f"      {s['stage']}")
print("  deterministic cells (ci written as 'exact'):",
      [NAME[key(r)] for r in ROWS if deterministic(r)])
print("  corrected_prediction filled on:",
      [a['cell'] for a in a1 if a['corrected_prediction']])
print("  out-of-sample rows:", [NAME[key(r)] for r in oos])
print("wrote results/table2_summary.csv and results/tableA1_calibration.csv")
