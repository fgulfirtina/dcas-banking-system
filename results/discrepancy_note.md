# Two N = 10 000 measurements of the same quantity disagree at z = 2.21

Reviewer round-2 finding 5.5. Two cells in this package estimate the *same* number —
the probability that one freshly issued DCAS rule equals a fixed target rule, in the
as-shipped configuration (PREFIX_SUFFIX, L = 6, m ∈ {2,3,4}, |Ω| = 24, arm A3) — with
the same sample size, and they disagree:

| source | cell | N | successes | observed | 95 % Wilson CI |
|---|---|---|---|---|---|
| `results/attack_results.csv` | `shopping_p_sample`, `p_per_sample` | 10 000 | 455 | **0.0455** | [0.041587, 0.049762] |
| `results/b_sweep.csv` | `B = 1` | 10 000 | 392 | **0.0392** | [0.035570, 0.043184] |

Difference 0.0063; pooled p̂ = 0.042350; se = √(p̂(1−p̂)(1/n₁+1/n₂)) = 0.002848;
**z = 2.212, two-sided p = 0.027**. Both are labelled MATCH against the model value
1/24 = 0.041667, and they bracket it from opposite sides.

The reviewer asked for the code to be compared before anything is attributed to chance.
It has been. **Conclusion: the two modules measure the identical estimand, the estimand
is exactly 1/24 by construction, no sampling, issuance-counting or off-by-one difference
was found, and the disagreement is consistent with chance.** The evidence follows.

---

## 1. What each module actually does

### `attack-harness/harness.py :: cell_p_sample` (the 0.0455 cell)

```
su  = fresh_user("psmp", tsw_for(6))            # ONE attacker user, TSW = "ABCDEF"
rcv = receiver()
_, ch = issue(su, rcv, nonce="t0");  _, target = oracle(su, ch.challengeId)
tgt = key(target)                                # target drawn from su itself
matches = n = 0
for i in range(10000):
    st, ch = issue(su, rcv, nonce=f"s{i}")
    if st != 202: continue                       # NOT counted in the denominator
    _, rule = oracle(su, ch.challengeId); n += 1
    matches += (key(rule) == tgt)
emit(..., N=n, successes=matches)
```

Single-threaded; one long-lived user issues all 10 000 samples; defence mode `NONE`
(no budget), so no issuance is refused. The recorded `N` is 10 000, so `n` reached 10 000
and nothing was dropped.

### `attack-harness/analysis/exp_a_bsweep.py :: one_trial` at B = 1 (the 0.0392 cell)

```
tu = fresh_user("tgt", tsw_for(6))               # SEPARATE target user
_, tch = issue(tu, rcv, nonce="tgt");  _, target = oracle(tu, tch.challengeId)
tgt = rule_key(target)                            # target drawn ONCE, before all trials

cap = B + 1 = 2
def one_trial(...):                               # x10000, on 12 worker threads
    au = fresh_user("a", tsw_for(6))              # FRESH user per trial
    for i in range(cap):
        st, ch = issue(au, rcv, amount=1.00, nonce=f"n{i}")
        if st != 202: break                       # 429 at i=1 under B=1
        _, rule = oracle(au, ch.challengeId)
        if rule_key(rule) == tgt: return 1
    return 0
```

12 threads; a fresh user per trial; defence mode `M1_BUDGET`, `B = 1`. Any exception
aborts the whole cell (`if errs: sys.exit(2)`, no row written), so the denominator is
exactly `--N` = 10 000.

`rule_key` is character-for-character the same function in both:
`(tuple(tswIdx), tuple(totpIdx), tswFirst)`.

---

## 2. Are they the same estimand? Yes — and it is exactly 1/24

Server-side generation, `DcasService.buildRule(tswLength)` with `mValues = {2,3,4}`:

```java
int m        = ms.get(random.nextInt(ms.size()));               // uniform on {2,3,4}
int[] tswIdx = SegmentSelector.select(PREFIX_SUFFIX, tswLength, m,   random);
int[] totpIdx= SegmentSelector.select(PREFIX_SUFFIX, 6,         6-m, random);
boolean tswFirst = random.nextBoolean();
```

and `SegmentSelector.select(PREFIX_SUFFIX, n, k, rng)` is
`rng.nextBoolean() ? range(0,k) : range(n-k, k)` — two outcomes, equiprobable, and
**distinct** whenever `k < n`. At L = 6:

| draw | outcomes | probability each |
|---|---|---|
| `m` | 3 (2, 3, 4) | 1/3 |
| `tswIdx` | 2 (prefix / suffix of length m) | 1/2 |
| `totpIdx` | 2 (prefix / suffix of length 6−m) | 1/2 |
| `tswFirst` | 2 | 1/2 |

3 × 2 × 2 × 2 = **24 rules, each with probability exactly 1/24 = 0.0416667**. This
matches `design_space.csv` (ω = 24, `hBits` decomposition log₂3 + log₂8 = 4.585).

Consequence that matters: because the distribution is *exactly* uniform, the per-sample
match probability is 1/24 **whatever target rule was drawn**. The two cells conditioning
on two different targets therefore cannot differ in expectation. (Had the distribution
been non-uniform — the hypothesis floated as reviewer N21 — the two cells would estimate
q(ω*₁) and q(ω*₂) for two different targets and could legitimately differ. The code rules
that hypothesis out without needing a χ² test.)

The rule depends on `tswLength` and nothing else. It does not depend on the user, the
transaction, the nonce, the amount, or the defence mode. Both cells register a TSW of
length 6 (`tsw_for(6)` = `"ABCDEF"` in both), so both draw from the same 24.

Both servers ran with `rng-mode: SECURE_RANDOM` (`application.yml` default; recorded
explicitly in `attack_results.csv`, and not overridden anywhere for Experiment A). The
`seed` column is 0 in both files and is inert — `DcasExperimentProperties` uses `seed`
only when `rngMode = SEEDED_TEST`.

---

## 3. Differences that do exist, and why each is numerically inert

| # | difference | inert because |
|---|---|---|
| 1 | target drawn from the sampling user (`p_sample`) vs from a separate user (`B=1`) | generation ignores user identity; and under exact uniformity the target's value does not affect the match probability |
| 2 | one long-lived user samples 10 000 times vs a fresh user per sample | ditto; also `ChallengeIssuanceTracker` state is per-user and, at defence `NONE`, records without enforcing |
| 3 | sequential vs 12 concurrent workers | `SecureRandom` is thread-safe; interleaving permutes the stream but does not change marginals |
| 4 | defence `NONE` vs `M1_BUDGET` | the budget path (`tryIssue`) only refuses issuance; it never touches `buildRule` |
| 5 | **denominator definition** — `p_sample` silently drops a non-202 issuance from `n`; `exp_a` aborts the entire cell on any error | a real difference in sample definition, but numerically zero here: `p_sample` recorded N = 10 000, so nothing was dropped, and `exp_a` wrote a row, so nothing errored |

---

## 4. Off-by-one audit (the specific thing the reviewer asked for)

**`p_sample` — is the target itself counted as a sample?** No. The target is issued with
`nonce="t0"`; the samples are `s0 … s9999`. The loop runs exactly 10 000 times and the
target draw is outside it. If it *had* been counted it would add at most one match to
455 — 0.0001, the wrong sign and two orders too small.

**`B = 1` — does one trial yield 1 sample or 2?** One.
`ChallengeIssuanceTracker.tryIssue` refuses when `countInWindow(user) >= B`, checked
*before* recording. For a fresh user: issuance #1 sees count 0 < 1 → allowed (count → 1);
issuance #2 sees 1 ≥ 1 → 429 → `break`. `cap = B+1 = 2` exists exactly to observe that
429.

The data confirm the code independently. Had a trial drawn 2 samples, the expectation
would be 1−(23/24)² = 0.081597 → 816 successes; 392 observed is z = −15.6 against that.
Had it drawn 0, the observed count would be 0. Only the 1-sample reading is compatible
with 392/10 000.

**Denominator arithmetic.** 455/10 000 = 0.0455 exactly; 392/10 000 = 0.0392 exactly.
Both Wilson intervals reproduce from `harness.wilson` to all six recorded decimals. No
rounding or transcription defect.

---

## 5. Neither module shows a structural bias in its *other* cells

If either module systematically over- or under-counted, its other cells would show it.
They do not:

`cell_p_sample`, same code, other configurations:

| config | model 1/ω | observed | z |
|---|---|---|---|
| ARBITRARY L=6, ω = 1700 | 0.000588 | 0.000600 (6/10 000) | **+0.05** |
| CONTIGUOUS L=8, ω = 140 | 0.007143 | 0.007000 (70/10 000) | **−0.17** |

`exp_a_bsweep`, same code, other budgets:

| B | model | observed | z |
|---|---|---|---|
| 2 | 0.081597 | 0.0798 | −0.66 |
| 3 | 0.119864 | 0.1190 | −0.27 |
| 5 | 0.191681 | 0.1874 | −1.09 |
| 10 | 0.346620 | 0.3507 | +0.86 |

The B-sweep residuals **combine** to −1.07σ over five cells — no drift. *(−1.07 is the
Stouffer combination Σz/√n = −2.39/√5, not the arithmetic sum, which is −2.39. The word
"sum" was wrong; the number is right. The fifth cell is B = 1, tabulated separately
below — the four rows above are B ∈ {2,3,5,10}.)* The two other `p_sample`
cells sit essentially on the model. Whatever produced 0.0455 did not produce a shifted
0.0006 or 0.0070, and did not shift the B ∈ {2,3,5,10} rows either.

---

## 6. So: chance — quantified, not asserted

Against the model 1/24, **neither cell is individually anomalous**:

| cell | z vs 1/24 | two-sided p |
|---|---|---|
| 0.0455 | **+1.918** | 0.055 |
| 0.0392 | **−1.234** | 0.217 |

The z = 2.21 between them is the distance between a +1.9σ fluctuation and a −1.2σ one.
Neither rejects the model at α = 0.05.

The package scores **30** verdicts in total (21 in `tableA1_calibration.csv`, 6 in
`b_sweep.csv`, 3 in `local_relay.csv`). Under the null:

- expected number of cells with two-sided p < 0.05: **1.5**;
- P(at least one of 30 cells falls at |z| ≥ 1.918, the 0.0455 cell's distance):
  1 − (1 − 0.0551)³⁰ = **0.817**.

An 82 % event is not a finding. And the pairing itself was not pre-specified: the two
cells were placed side by side *after* both had been observed, by scanning for the
largest disagreement in the package — the classic setting in which a nominal p = 0.027
means very little.

**Verdict: no mechanism found; chance is the supported explanation.** Stated as the
reviewer allowed it to be stated — after the code comparison, not instead of it.

---

## 7. What this note does not settle

- The chance explanation is *not confirmed*, only *not contradicted*. Confirming it needs
  a repetition of the `p_sample` cell, which was not run in this round (this round is
  documentation only).
- The raw 10 000 issued rules were never retained — only the match count — so the
  χ²-goodness-of-fit test over the 24 rule classes that reviewer N21 asked for **cannot
  be run on the existing data**. §2 replaces it with a proof of uniformity from the
  generator's source, which is stronger where it applies (it establishes the design) and
  weaker where it does not (it cannot detect an implementation fault in `SecureRandom`
  or in the JVM's `nextInt`/`nextBoolean` path). To close it empirically, `cell_p_sample`
  would need to log each drawn `rule_key`; one added line, one re-run.
- The A2/REAL-mail `p_sample` cell (N = 100, observed 0.08, 1.92× the model) is a third
  measurement of the same estimand and is not addressed here. It is under-powered
  (CI [0.041093, 0.149983] contains both 0.0392 and 0.0455) and cannot discriminate.
