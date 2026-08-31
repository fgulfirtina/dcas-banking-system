# Pre-registration record — DO NOT REGENERATE

The **seven** CSVs in this directory (and the two `.md` companions) are **the record**,
not derived data. `git ls-files preregistration/` lists exactly those nine files.

> **Corrected count, twice.** This line said "the five CSVs" until the final review
> round, when `predictions_injected_delay.csv` and its `.md` (added at `740dd2d`, the D2
> closure pre-registration) made it six — and the correction note written at that moment
> **already said a seventh, `predictions_r8_second_point.csv`, was being added by the R8
> second-operating-point run described below.** The headline was then left reading "six"
> while the note under it said "seventh" and the table below listed seven rows. Corrected
> here to **seven**, which is what `git ls-files` returns. The five original records are
> untouched and their blob ids below still prove it — the count was stale twice, the
> record never was.
>
> This is the same class of defect as `deviations.md` R8's "every capacity … lies above
> that band": a summary sentence left behind by the table directly beneath it.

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

## Push status — what a third party can check, and what only the local clock supports

**Pushing a branch today does not date the commits on it.** Every commit that carries a
pre-registration or an observation on `dcas/phase-7-evidence` first reached `origin` on
**2026-08-31 12:52:45 +0300**, in **one** push carrying all 55 commits up to `65047aa`. A
remote receiving a commit today records *today*; it says nothing about when that commit
was written. The push is worth having — the record is now published and cannot be quietly
rewritten from here on — but it is **not retroactive evidence of order**, and nothing in
this package may be read as if it were.

*(Later pushes on the same branch exist and are not evidence of anything either: `origin`
also received `0e53e83` at 13:31:41, `bd21187` at 13:35:18 and `78db3f0` at 13:35:40 on
2026-08-31, and further documentation pushes after those. Each of those commits was
**written** on 2026-08-31 too, and none of them contains a pre-registration or an
observation — they are record-keeping, manuscript and figure commits. The evidential
statement above concerns the 55 commits of the first push; the reflog this is read from is
`.git/logs/refs/remotes/origin/dcas/phase-7-evidence`.)*

The two halves of the record are therefore in **different evidential positions**, and
they are separated here rather than averaged.

**(1) Phases 3 and 4 — pushed before their observations existed. Third-party
checkable.** These live on `origin/dcas/phase-3` (tip `b1bd528`), which was pushed
**incrementally, commit by commit**, so the remote saw each pre-registration before the
matching observation had been written:

| commit | what | committed (local) | reached `origin` | the observation it precedes |
|---|---|---|---|---|
| `f27599e` | Phase 3 PRE-REGISTRATION | 2026-07-31 18:41:37 | **2026-07-31 19:06:13** | — |
| `9e46967` | Phase 3 pre-registration CORRECTION v2 | 2026-07-31 19:08:16 | **2026-07-31 19:08:18** | `133e695`, committed 23:11:17 — **4 h 03 min later** |
| `847da54` | Phase 3 pre-registration, match criterion + controls | 2026-07-31 21:11:19 | **2026-07-31 21:11:23** | same |
| `133e695` | Phase 3 OBSERVATIONS | 2026-07-31 23:11:17 | 2026-07-31 23:11:20 | — |
| `40ff0a3` | Phase 4 PRE-REGISTRATION | 2026-08-01 09:15:10 | **2026-08-01 09:15:13** | `aaaebe6`, committed 09:30:50 — **15 min 40 s later** |
| `aaaebe6` | Phase 4 OBSERVATIONS | 2026-08-01 09:30:50 | 2026-08-01 09:30:52 | — |

For these six commits the ordering claim does **not** rest on the author's clock alone: a
third party (the hosting provider) received the Phase-3 and Phase-4 predictions hours and
minutes, respectively, before the commits containing their observations were created.
**What a reader can check independently** is the repository's own push/event record on the
host; **what is quoted above** comes from `.git/logs/refs/remotes/origin/dcas/phase-3`,
which is a **local** file and therefore evidence of the same rank as everything else here
until the host's copy is consulted. Stated that way deliberately: the local reflog points
at the independent evidence, it is not itself the independent evidence.

**(2) Everything on `dcas/phase-7-evidence` — committed locally, pushed only afterwards.
Order rests on local timestamps.** Branch created locally 2026-08-11 20:18:15; first push
2026-08-31 12:52:45, **17 days after the last of the commits it carried** (`65047aa`,
2026-08-14 14:15:05). Every pre-registration below was a **local commit only** at the
moment its observations were taken:

| record | pre-registration commit | its observation | remote timestamp |
|---|---|---|---|
| `predictions_bsweep.csv` (Exp A) | `9e2b5c4` 2026-08-11 20:18:50 | `fd7f3b6` 21:55:13 | 2026-08-31 12:52:45, with all 55 |
| `predictions_localrelay.csv` (Exp B) | `fe0bdb9` 2026-08-11 21:59:19 | `5ed1e61` 2026-08-12 23:06:05 | 2026-08-31 12:52:45, with all 55 |
| `predictions_rate_enforced.csv` (Exp C) | `07e975c` / `f737f81` 2026-08-13 00:39 | `fe5222d` 11:54:07 | 2026-08-31 12:52:45, with all 55 |
| `predictions_injected_delay.csv` (D2) | `740dd2d` 2026-08-13 13:35:53 | `2a162c6` 16:49:15 | 2026-08-31 12:52:45, with all 55 |
| `predictions_r8_second_point.csv` (R8) | `32a2f37` 2026-08-14 13:08:28 | `f0dfaf3` 14:10:37 | 2026-08-31 12:52:45, with all 55 |

For these five the evidence is (a) the **author's own clock**, and (b) the **internal
consistency of the commit graph** — each prediction commit is an ancestor of its
observation commit (checked: all five pairs, `git merge-base --is-ancestor`), the trees
differ in exactly the files the message claims, and a prediction file's blob id is
unchanged from the commit that introduced it. That is real and it is checkable, but it is
**weaker than (1)**: all of it could in principle have been constructed after the fact by
one party with a writable clock, and none of it was seen by anyone else until 2026-08-31.

**What would actually close the gap**, stated so the present state is not mistaken for
it: a third-party timestamp on the pre-registration blobs (OSF / Zenodo / OpenTimestamps),
taken **before** each run rather than after. This package does not have one.

## Other known limits of this record (state them in the paper; a reviewer will)

- There is **no** OSF / Zenodo / OpenTimestamps receipt for any record here, on either
  branch. **That is not the same as "no third-party evidence of order", and this file must
  not be read as saying it.** The two halves are in different positions and the push-status
  section above separates them:
  - **Phases 3 and 4** — the pre-registration commits reached `origin` **before the
    commits containing their observations existed**: `9e46967` (19:08:18) against
    `133e695` (committed 23:11:17, **4 h 03 min** later), and `40ff0a3` (09:15:13) against
    `aaaebe6` (committed 09:30:50, **15 min 40 s** later). A party other than the author
    held those predictions first; the ordering claim for these two phases is
    **third-party checkable**, and what a reader checks is the host's own event record
    (the times quoted here are read from
    `.git/logs/refs/remotes/origin/dcas/phase-3`, a local file that *points at* that
    evidence rather than being it).
  - **Phase 7** (Exp A, Exp B, Exp C, the D2 closure, the R8 second point) — local-only at
    the moment each run was made; the single push came 2026-08-31 12:52:45, 17 days after
    the last commit it carried. Here the ordering rests on **local timestamps and the
    internal consistency of the commit graph**, and on nothing a third party saw at the
    time. It is **not** third-party checkable.

  A cryptographic timestamp is missing for both halves; the difference above is about who
  held the bytes and when, not about seals.
- The Phase-4 window is **15 min 40 s**. That is short enough to invite the question of
  whether the run had already been done; the honest answer belongs in the text.
- Pre-registering a cell is not running it. `results/coverage.csv` accounts for all 178
  pre-registered cells: 18 RUN, 1 PARTIAL, 159 DROPPED.
- Every declared departure from what is registered here is listed in
  `results/deviations.md`.
