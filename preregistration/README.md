# Pre-registration record — DO NOT REGENERATE

The **six** CSVs in this directory (and the two `.md` companions) are **the record**, not
derived data.

> **Corrected count.** This line said "the five CSVs" until the final review round. It was
> written when there were five; `predictions_injected_delay.csv` and its `.md` were added
> at `740dd2d` (the D2 closure pre-registration) and a **seventh** record,
> `predictions_r8_second_point.csv`, is added by the R8 second-operating-point run below.
> The five original records are untouched and their blob ids below still prove it — the
> count was stale, the record was not.

Each was written and committed **before** the corresponding observations existed. The
evidence for that claim is the git commit order, and the commit order is only evidence
as long as the files themselves are never rewritten. **No script in this repository may
write into this directory.** The values here are what was predicted, whatever a re-run
of the generator would print today.

## Why this directory exists

Reviewer round-2, finding 5.1 (`results/reviewer_report_round2.md`): these files used
to live in `results/`, `analysis/make_predictions.py` wrote `results/predictions.csv`
in place, and the `figures:` target of the `Makefile` invoked that script. Anyone who
ran the documented reproduction command destroyed the record. The reviewer demonstrated
it: `M2_ON_r3` went from the committed **0.61357** to **0.61079** and had to be restored
with `git checkout`.

Three changes close that hole:

1. the record moved here (`git mv`, byte-identical — see the blob hashes below);
2. `analysis/prereg_guard.py` makes every generator default to `results/generated/`,
   refuse to overwrite an existing file without `--force`, and refuse to write anywhere
   under `preregistration/` **even with `--force`**;
3. the `figures:` target no longer invokes any pre-registration generator.

## The files, and the commits that are their evidence

| File | Pre-registration commit (local time, +0300) | Observation commit that came after |
|---|---|---|
| `predictions.csv` | `f27599e` 2026-07-31 18:41:37 — *Phase 3 PRE-REGISTRATION: analytic predictions (before any harness run)*, superseded in place by `9e46967` 2026-07-31 19:08:16 — *Phase 3 pre-registration CORRECTION v2 (still no observations)* | `133e695` 2026-07-31 23:11:17 — *Phase 3 OBSERVATIONS* (gap after `9e46967`: **4 h 03 min**) |
| `predictions_phase4.csv` | `40ff0a3` 2026-08-01 09:15:10 — *Phase 4 PRE-REGISTRATION: corrected-M2 out-of-sample predictions (before run)* | `aaaebe6` 2026-08-01 09:30:50 — *Phase 4 OBSERVATIONS* (gap: **15 min 40 s**) |
| `predictions_bsweep.csv` | `9e2b5c4` 2026-08-11 20:18:50 — *Exp A PRE-REGISTRATION: B-sweep predictions (lockout fixed=3), before run* | `fd7f3b6` 2026-08-11 21:55:13 — *Exp A OBSERVATIONS* (gap: **1 h 36 min**) |
| `predictions_localrelay.csv` | `fe0bdb9` 2026-08-11 21:59:19 — *Exp B PRE-REGISTRATION: local-relay delivery latency + A2 predictions (before run)* | Exp B observations (`results/local_relay.csv`) were **not committed at the time of this note**; they are committed on this branch. |
| `predictions_rate_enforced.csv` | `07e975c` 2026-08-13 00:39:03 — *Exp C PRE-REGISTRATION: rate-enforced A2 delivery latency (before any run)*, with a runner amendment at `f737f81` 00:39:50 made **before any observation existed** (`results/deviations.md` R5) | `fe5222d` 2026-08-13 11:54:07 — *Exp C OBSERVATIONS* (gap after `f737f81`: **11 h 14 min**; the first observation window started at 00:41 and the run occupied the interval) |
| `predictions_injected_delay.csv` + `.md` | `740dd2d` 2026-08-13 — *D2 PRE-REGISTRATION: injected-delay A2 attack predictions (before any trial)*. **Deliberately preceded by an observation**, `9ce71f8` (STEP 1 validity windows): N here is *measured*, not computed (§9.4), so the capacity run must come first and the attack must come after. | `2a162c6` — *D2 OBSERVATIONS: the three win rates measured under the injected delay* |
| `predictions_r8_second_point.csv` + `.md` | `32a2f37` 2026-08-14 — *R8 SECOND POINT, PRE-REGISTRATION*. Same shape as the row above and for the same reason: preceded by `453dbab` (this session's STEP A capacity, measured per configuration), and committed **before any attack trial existed**. | `r8_second_point_attack.csv`, committed after |

Full commit ids:

```
f27599e0dfcc09b88b69cf4dca7925b7f407eb18   Phase 3 PRE-REGISTRATION
9e4696758e1fb99f102966079ca7d8189fb4630d   Phase 3 pre-registration CORRECTION v2
847da546fb1ef510a8c34687d8c192a14d4cf77a   Phase 3 pre-registration: match criterion + controls
133e695746bba87b4754c07e7c4447ff81c7c56e   Phase 3 OBSERVATIONS
40ff0a31d635313c4a06f0e9676f511ef7af9d13   Phase 4 PRE-REGISTRATION
aaaebe6880631b5332fc1919eda6a214587d62ab   Phase 4 OBSERVATIONS
9e2b5c427f53944a3216e0a47517c395301513c5   Exp A PRE-REGISTRATION
fd7f3b67b07bb8f4a5a1cebafa6ed7b595e62bec   Exp A OBSERVATIONS
fe0bdb98c9fff49227cb7096f28a226692cbdfd8   Exp B PRE-REGISTRATION
07e975c0d3343aa38d63f9633db6e13354f7eb40   Exp C PRE-REGISTRATION
f737f8199f37725abe588eabc5dad9f65cd068e6   Exp C PRE-REGISTRATION amendment (pre-observation)
fe5222df23c54d87d584109dd3324004e30fe321   Exp C OBSERVATIONS
```

## Proof that the move changed nothing

A git blob id is the SHA-1 of the file's content. If the id a file has here equals the
id it had in its pre-registration commit, the bytes are the same bytes. They are:

| File | blob id in the pre-registration commit | blob id here |
|---|---|---|
| `predictions.csv` | `4338e82a4c21a5ce017a762112b2f13086b3d9ed` (`9e46967:results/predictions.csv`) | `4338e82a4c21a5ce017a762112b2f13086b3d9ed` |
| `predictions_phase4.csv` | `06dc533efa0243b92ba257e9026ec0cb677aa803` (`40ff0a3:results/predictions_phase4.csv`) | `06dc533efa0243b92ba257e9026ec0cb677aa803` |
| `predictions_bsweep.csv` | `36d5bcbba5c115ef26577009c24033fc187add54` (`9e2b5c4:results/predictions_bsweep.csv`) | `36d5bcbba5c115ef26577009c24033fc187add54` |
| `predictions_localrelay.csv` | `fe29bf9dff3dddc73872629c09e951ec68dd4ae3` (`fe0bdb9:results/predictions_localrelay.csv`) | `fe29bf9dff3dddc73872629c09e951ec68dd4ae3` |
| `predictions_rate_enforced.csv` | `7d2847015ae90fa191abe270ddf93d396b272754` (`07e975c:preregistration/predictions_rate_enforced.csv`) | `7d2847015ae90fa191abe270ddf93d396b272754` |

Verify with:

```bash
git rev-parse 9e46967:results/predictions.csv 40ff0a3:results/predictions_phase4.csv \
              9e2b5c4:results/predictions_bsweep.csv fe0bdb9:results/predictions_localrelay.csv \
              07e975c:preregistration/predictions_rate_enforced.csv
git ls-files -s preregistration/
```

SHA-256 of the working-tree bytes (checked out with this repo's `.gitattributes`):

```
e0f13fd80c26e5bd5640546a125e0295c96b41b1db8e031881e9e8fe1ec04716  predictions.csv
d93ac6cd0154172e92ea70e1b458e2c4772d0a76c6ec51f9b03d87f8ac222e61  predictions_phase4.csv
996e9555601363524e76951d3b47dbb029aeec8bb9ba6a1058a9e663e1d01396  predictions_bsweep.csv
3eae4248cb04adbb3be38b8a7773564ccf7ecc6d5a8e6b6ee5e7bd2165707304  predictions_localrelay.csv
4ab6e6570b43db04ada0743bfa577614f4136a2c7dd9cd979bb7bb828ad03011  predictions_rate_enforced.csv
```

## How to re-derive without touching the record

```bash
python analysis/make_predictions.py            # -> results/generated/predictions.csv
python analysis/make_predictions_phase4.py     # -> results/generated/predictions_phase4.csv
python analysis/make_predictions_bsweep.py     # -> results/generated/predictions_bsweep.csv
python analysis/make_predictions_localrelay.py # -> results/generated/predictions_localrelay.csv
python analysis/make_predictions_rate_enforced.py # -> results/generated/predictions_rate_enforced.csv
python analysis/make_predictions_injected_delay.py # -> results/generated/predictions_injected_delay.csv
python analysis/make_predictions_r8_second_point.py --step-a results/r8_second_point_windows.csv
```

The last two take a **measured** capacity as input rather than computing one (§9.4), so
re-running them reproduces the record only if the observation file they read is the same
one. That is the point: the prediction is a function of a measurement, not of a formula.

`results/generated/` is git-ignored. Diff it against this directory to see how far the
generator has drifted; never copy it over the record.

The generator for `predictions.csv` **was** non-deterministic when it produced the
committed file: it seeded from Python's built-in `hash()`, which is randomised per
process (reviewer finding N2). It is deterministic now (SHA-256 of the config), and the
deterministic value differs from the recorded one:

| quantity | recorded (authoritative) | deterministic re-run today |
|---|---|---|
| `M2_OFF` E[K], prefix/suffix L=6 | 3.49296 | 3.50049 |
| `M2_ON_r2` = P(K≤2) | 0.33535 | 0.33415 |
| `M2_ON_r3` = P(K≤3) | 0.61357 | 0.61079 |
| `M2_ON_r5` = P(K≤5) | 0.88815 | 0.88743 |
| `M2_ON_r10` = P(K≤10) | 0.99628 | 0.99593 |

The recorded column is what the paper reports. §6 of `results/model_corrections.md`
shows, with the arithmetic, that no MATCH/MISMATCH verdict in the package depends on
which column is used.

## Known limits of this record (state them in the paper; a reviewer will)

- All timestamps are **local commits by one party, on that party's clock**. There is no
  push receipt and no third-party timestamp (OSF / Zenodo / OpenTimestamps). Local
  commit order is weaker evidence than the word "pre-registration" implies.
- The Phase-4 window is **15 min 40 s**. That is short enough to invite the question of
  whether the run had already been done; the honest answer belongs in the text.
- Pre-registering a cell is not running it. `results/coverage.csv` accounts for all 178
  pre-registered cells: 18 RUN, 1 PARTIAL, 159 DROPPED.
- Every declared departure from what is registered here is listed in
  `results/deviations.md`.
