# Post-hoc model correction — M2 (TSW rotation) collector

**This correction was made AFTER observing Phase-3 data (post-hoc).** It is
documented here in full, and its corrected prediction is re-validated on
*out-of-sample* points (r ∈ {4,7}) that were pre-registered in a separate commit
*before* those points were run.

## 1. Pre-registered prediction (before any observation)

Commits `f27599e` / `9e46967` (`results/predictions.csv`):

> CollectorAttacker, M2_ON, metric = P_recover_before_rotation
> **Predicted = P(K ≤ r)**, where K = number of observed sessions until the
> attacker has seen every TSW support position (seeded Monte-Carlo of the
> support-recovery coupon-collector).

Predicted: r=2 → 0.335, r=3 → 0.614, r=5 → 0.888, r=10 → 0.996.

## 2. Observation (Phase 3, `results/attack_results.csv`)

| r | observed P (95% CI) | pre-registered P(K≤r) | MATCH? |
|---|---|---|---|
| 2 | 0.000 [0.000, 0.008] | 0.335 | MISMATCH |
| 3 | 0.332 [0.292, 0.374] | 0.614 | MISMATCH |
| 5 | 0.790 [0.752, 0.823] | 0.888 | MISMATCH |
| 10 | 0.996 [0.986, 0.999] | 0.996 | match (CDF saturated) |

Observed(r) tracks **P(K ≤ r−1)**, not P(K ≤ r): 0.000 = P(K≤1), 0.332 ≈ P(K≤2)=0.335,
0.790 ≈ P(K≤4).

## 3. Detected mechanism

`TswRotationService.recordSuccessfulUse` increments `User.tswUseCount` on **every**
successful DCAS completion, and rotation is forced once `tswUseCount ≥ r`. The
attacker's own successful live authentication is itself a successful DCAS
completion, so **it consumes one rotation slot**. Therefore the attacker's
effective observation budget before rotation is **r − 1**, not r: the attacker
must recover the support within r−1 observed sessions and spend the r-th slot on
the fraudulent auth.

## 4. Corrected formula

> **P(recover before rotation) = P(K ≤ r − 1).**

(At large r the correction is invisible because the recovery CDF is saturated,
which is why r=10 matched the uncorrected prediction.)

## 5. Out-of-sample validation (pre-registered separately, then run)

`results/predictions_phase4.csv`, committed **before** running r ∈ {4,7} — points
NOT used to derive the correction:

| r | corrected predicted = P(K≤r−1) |
|---|---|
| 4 | 0.610 |
| 7 | 0.941 |

Observed values and MATCH/MISMATCH are recorded in `results/comparison_phase4.csv`.
