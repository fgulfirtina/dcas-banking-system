# DCAS reproducibility. `make up` (app+postgres), `make experiments` (live harness),
# `make figures` (regenerate every figure from the committed observed CSVs).
.PHONY: up down experiments figures clean

up:                     ## bring up postgres + app (experiment profile) via docker compose
	docker compose up --build -d

down:
	docker compose down

# Re-derive every analysis CSV and every figure from the committed results/*.csv.
# Fully offline; no server needed. Figures are reproducible from the observed data.
figures:
	python analysis/make_predictions.py
	python analysis/make_predictions_phase4.py
	python analysis/make_m2_curve.py
	python analysis/shopping_feasibility.py
	python analysis/compare.py
	python analysis/compare_phase4.py
	python analysis/make_coverage.py
	python attack-harness/analysis/fig1_calibration.py
	python attack-harness/analysis/fig2_design_space.py
	python attack-harness/analysis/fig3_rotation.py
	python attack-harness/analysis/fig4_defenses.py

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
