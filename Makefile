# DCAS reproducibility. `make up` (app+postgres), `make experiments` (live harness),
# `make figures` (regenerate every figure from the committed observed CSVs).
.PHONY: up down experiments figures clean

up:                     ## bring up postgres + app (experiment profile) via docker compose
	docker compose up --build -d

down:
	docker compose down

# Re-derive the analysis CSVs and every figure from the committed results/*.csv.
# Fully offline; no server needed. Figures are reproducible from the observed data.
#
# NOTE: the pre-registration generators (analysis/make_predictions*.py) are NOT
# invoked here and must never be added back. The pre-registration record now lives in
# preregistration/ (predictions.csv, predictions_phase4.csv, predictions_bsweep.csv,
# predictions_localrelay.csv, predictions_rate_enforced.csv,
# predictions_injected_delay.csv, predictions_r8_second_point.csv); it is an INPUT to
# the figures and is never regenerated. (This list previously named only the first four
# and was stale by three records.)
# Reviewer round-2 finding 5.1: this target used to call make_predictions.py, which
# wrote results/predictions.csv in place, so `make figures` silently replaced the
# record (0.61357 -> 0.61079). The generators now default to results/generated/ and
# refuse to write into preregistration/ at all (analysis/prereg_guard.py).
figures:
	python analysis/shopping_feasibility.py
	python analysis/make_m2_curve.py
	python analysis/compare.py
	python analysis/compare_phase4.py
	python analysis/make_coverage.py
	python analysis/make_table2.py
	python attack-harness/analysis/fig1_protocol.py
	python attack-harness/analysis/fig2_entropy_budget.py
	python attack-harness/analysis/fig3_design_space.py
	python attack-harness/analysis/fig4_shopping_feasibility.py
	python attack-harness/analysis/fig6_rotation_viability.py
	python attack-harness/analysis/fig7_defenses.py
	python attack-harness/analysis/make_calibration_tables.py

# Re-run the LIVE attack harness (requires `make up` first). This target runs the
# controls + the as-shipped cells against a running experiment-profile app. The full
# sweep restarts the app with different --dcas.experiment.* per config; see README
# "Experiment protocol". The committed results/*.csv are the canonical observations.
experiments:
	python attack-harness/harness.py --policy PREFIX_SUFFIX --L 6 --m 2,3,4 --defense NONE \
	  --B -1 --r 0 --arm A3 --mailMode NOOP --omega 24 --seed 0 --N 200 --cells controls
	python attack-harness/harness.py --policy PREFIX_SUFFIX --L 6 --m 2,3,4 --defense NONE \
	  --B -1 --r 0 --arm A3 --mailMode NOOP --omega 24 --seed 0 --cells p_sample,collector_off

clean:
	rm -f figures/*.pdf figures/*.png
