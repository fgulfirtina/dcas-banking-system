#!/usr/bin/env python3
"""
EXPERIMENT C — RATE-ENFORCED delivery latency (arm A2 / MAILBOX).

Why this exists
---------------
Experiment B (`exp_b_localrelay.py`) did NOT apply delivery latency as an
intervention. It computed `n_window = T_window / T_delivery` and then handed the
attacker that many samples as fast as 16 threads could pull them, with no per-sample
wait (reviewer round-2 §3.2; `results/model_corrections.md` §8.5). It therefore
measured "does an attacker given 15000 samples win?" — yes, trivially — and could not
adjudicate a model whose entire content is *how many samples the attacker gets*.

Experiment C measures that number instead of computing it.

  STEP A (`windows`)  In a real 90 s wall-clock window, a SINGLE sequential attacker
                      runs the A2 loop and we count the issuances it completes.
  STEP B (`attack`)   The end-to-end shopping attack, run inside that same real
                      window, so the sample budget is whatever the transport allows.

The intervention is real, and it is imposed by the system under test rather than by
this script: `TransferRestController` calls `javaMailSender.send()` synchronously in
the request path, so `POST /api/transfer` does not return until the challenge e-mail
has actually been handed to the relay. There is no injected sleep anywhere in this
file, and `--dcas.experiment.oracle-delay-ms` is left at 0 on purpose: a fake delay
would reproduce Experiment B's defect in a new place.

The attacker round is exactly the round the threat model describes:

    request challenge  ->  WAIT for delivery (inside the POST)  ->  read the rule
    ->  compare with the held target rule

LIMIT, stated here because it bounds every number this script produces: the mailbox
READ leg is still the experiment oracle `GET /api/test/issued-rule`, not an IMAP
fetch of a real inbox. Only the DELIVERY leg is real. A real A2 attacker's read is
at least as expensive as this HTTP GET (an IMAP poll is slower), so the issuance
counts reported here are an UPPER BOUND on what a real A2 attacker achieves.

Environments
------------
  local_sink   app wired to the loopback SMTP sink (`smtp_sink.py`), measured
               delivery p50 = 6 ms
  public_smtp  app wired to smtp.gmail.com:587 submission with the credentials and
               the shipped timeouts in `src/main/resources/application.properties`
               — the same path the Phase-2 p50 = 2.131 s was measured on

Model under test (`results/model_corrections.md` §8.4, pre-registered for this
experiment in `preregistration/predictions_rate_enforced.csv`):

    N_window   = floor(T_window / max(T_delivery, T_rtt))
    P_success  = 1 - (1 - 1/omega)^N_window

Usage
-----
  python attack-harness/analysis/exp_c_rate_enforced.py windows \
      --environment local_sink --policy ARBITRARY --L 6 --omega 1700 \
      --windows 20 --applog <app.log> --out results/rate_enforced_windows.csv

  python attack-harness/analysis/exp_c_rate_enforced.py attack \
      --environment public_smtp --policy PREFIX_SUFFIX --L 6 --omega 24 \
      --trials 50 --applog <app.log> --out results/rate_enforced_attack.csv \
      --prereg preregistration/predictions_rate_enforced.csv
"""
import argparse, csv, math, os, re, statistics, subprocess, sys, time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import harness as H

T_WINDOW = 90.0
EPS = 1e-9   # same tolerance the rest of the package scores with (deviations.md R1)

# --------------------------------------------------------------------- host state
# deviations.md R8: the same cell, the same code and the same machine produced 1918 and
# 4327.5 issuances per 90 s window in two sessions (2.26x), and NO run in this package
# recorded the machine state that would let the two be reconciled afterwards.  They can
# only be observed to differ.  These columns close that gap going forward.  They are
# PURELY ADDITIVE -- nothing that was measured before is measured differently -- and they
# are sampled OUTSIDE the timed window, never inside it.
#
# Anything unavailable is written as the literal string "unrecorded", which is also what
# every pre-existing row is back-filled with: absence of a value is recorded as absence,
# never as a guess.
HOST_COLS = ["host_run_tag", "host_cpu_load_pct", "host_cpu_cores", "host_cpu_logical",
             "host_cpu_mhz", "host_cpu_max_mhz", "host_mem_avail_mb", "host_mem_total_mb",
             "host_procs", "host_uptime_h"]

UNRECORDED = "unrecorded"


def host_state(tag):
    """Sample the machine state.  Called between windows / trials, never inside one.

    CAVEAT, stated because a reviewer will ask: on Windows `psutil.cpu_freq().current`
    reports the nominal/base clock and does NOT track per-core boost or thermal
    throttling, so `host_cpu_mhz` bounds the frequency question, it does not answer it.
    `host_cpu_load_pct` is a 0.3 s sample of TOTAL system load including this process."""
    row = {c: UNRECORDED for c in HOST_COLS}
    row["host_run_tag"] = tag or UNRECORDED
    try:
        import psutil
    except Exception:
        return row
    try:
        row["host_cpu_load_pct"] = round(psutil.cpu_percent(interval=0.3), 1)
    except Exception:
        pass
    try:
        row["host_cpu_cores"] = psutil.cpu_count(logical=False)
        row["host_cpu_logical"] = psutil.cpu_count(logical=True)
    except Exception:
        pass
    try:
        f = psutil.cpu_freq()
        if f:
            row["host_cpu_mhz"] = round(f.current, 1)
            row["host_cpu_max_mhz"] = round(f.max, 1)
    except Exception:
        pass
    try:
        m = psutil.virtual_memory()
        row["host_mem_avail_mb"] = m.available // (1024 * 1024)
        row["host_mem_total_mb"] = m.total // (1024 * 1024)
    except Exception:
        pass
    try:
        row["host_procs"] = len(psutil.pids())
    except Exception:
        pass
    try:
        row["host_uptime_h"] = round((time.time() - psutil.boot_time()) / 3600.0, 2)
    except Exception:
        pass
    return row

MARKER = re.compile(rb"DCAS_EMAIL_SEND_MS (\d+)")
FAILED = re.compile(rb"Failed to send email")


class AppLog:
    """Tail-follower for the app log: reads only bytes appended since the last call,
    so a 100 MB log costs nothing to sample once per window."""

    def __init__(self, path):
        self.path = path
        self.offset = os.path.getsize(path) if path and os.path.exists(path) else 0

    def since(self):
        """(delivery_ms list, send_failure count) appended since the previous call."""
        if not self.path or not os.path.exists(self.path):
            return [], 0
        with open(self.path, "rb") as fh:
            fh.seek(self.offset)
            chunk = fh.read()
            self.offset = fh.tell()
        return [int(m.group(1)) for m in MARKER.finditer(chunk)], len(FAILED.findall(chunk))


def rule_key(r):
    return (tuple(r["tswIdx"]), tuple(r["totpIdx"]), r["tswFirst"])


def median(xs):
    return round(statistics.median(xs), 6) if xs else ""


def fresh_attacker(L, tag):
    u = H.fresh_user(tag, H.tsw_for(L))
    if not u.get("jwt"):
        raise RuntimeError("registration/login failed (server unhealthy)")
    return u


def run_window(att, rcv, tgt, deadline, stop_on_hit=True):
    """One real wall-clock window for one sequential attacker.

    Returns (issuances_completed, hit, read_rtts, elapsed, err).
    A round is counted only if it COMPLETED at or before the deadline; a round is
    only started if there is time left.

    `stop_on_hit` is the difference between the two steps and it matters:
      STEP B (True)   a match ends the window -- the attacker has won and stops.
      STEP A (False)  the match is still checked, because it is part of the round
                      being timed, but it does NOT end the window. Step A measures
                      the window's CAPACITY; stopping at the first match would
                      truncate it to a draw from a geometric distribution and, at
                      omega = 24, would report ~24 instead of the real capacity.
    """
    n = 0
    hit = False
    reads = []
    err = ""
    t_start = time.perf_counter()
    while time.perf_counter() < deadline:
        try:
            st, ch = H.issue(att, rcv, amount=1.00, nonce=f"c{n}")
        except Exception as e:                      # transport failure, not evidence
            err = f"issue:{type(e).__name__}"
            break
        if st != 202:
            err = f"issue_status:{st}"
            break
        t_read = time.perf_counter()
        try:
            _, rule = H.oracle(att, ch["challengeId"])
        except Exception as e:
            err = f"read:{type(e).__name__}"
            break
        t_done = time.perf_counter()
        if "tswIdx" not in rule:
            err = f"read_no_rule:{str(rule)[:60]}"
            break
        if t_done > deadline:            # round did not finish inside the window
            break
        reads.append(t_done - t_read)
        n += 1
        if rule_key(rule) == tgt:
            hit = True
            if stop_on_hit:
                break
    return n, hit, reads, time.perf_counter() - t_start, err


def target_rule(L):
    """Hold one target rule, exactly as the Shopping_new_txn attacker does."""
    rcv = H.receiver()
    tu = fresh_attacker(L, "tgt")
    st, tch = H.issue(tu, rcv, nonce="tgt")
    if st != 202:
        raise RuntimeError(f"target issuance failed: {st}")
    _, target = H.oracle(tu, tch["challengeId"])
    if "tswIdx" not in target:
        raise RuntimeError(f"target oracle returned no rule: {target}")
    return rcv, rule_key(target)


def append_row(path, cols, row):
    write_header = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        if write_header:
            w.writeheader()
        w.writerow(row)


def restart(script):
    if script and subprocess.call(["bash", script]) != 0:
        sys.exit("ABORT: app restart failed — NO ROW WRITTEN")


# --------------------------------------------------------------------------- Step A
WCOLS = ["environment", "window_index", "T_delivery_median_s", "T_rtt_s",
         "issuances_completed", "window_seconds", "seed",
         "policy", "L", "omega", "arm", "defense_mode",
         "T_delivery_p90_s", "T_round_median_s", "elapsed_s",
         "send_failures", "err"] + HOST_COLS


def step_a(a):
    log = AppLog(a.applog)
    rcv, tgt = target_rule(a.L)
    print(f"[C/A {a.environment}] {a.policy} L={a.L} omega={a.omega} "
          f"windows={a.windows} x {a.window_seconds}s", flush=True)
    counts = []
    for w in range(a.windows):
        if a.restart_every and w > 0 and w % a.restart_every == 0:
            restart(a.restart_script)
            log = AppLog(a.applog)
            rcv, tgt = target_rule(a.L)
        hs = host_state(a.run_tag)                # sampled OUTSIDE the timed window
        att = fresh_attacker(a.L, f"w{w}")        # setup is OUTSIDE the timed window
        log.since()                               # drop setup markers
        t0 = time.perf_counter()
        n, hit, reads, elapsed, err = run_window(att, rcv, tgt, t0 + a.window_seconds,
                                                 stop_on_hit=False)
        dels, fails = log.since()
        row = {"environment": a.environment, "window_index": w,
               "T_delivery_median_s": median([d / 1000.0 for d in dels]),
               "T_rtt_s": median(reads), "issuances_completed": n,
               "window_seconds": a.window_seconds, "seed": a.seed,
               "policy": a.policy, "L": a.L, "omega": a.omega, "arm": "A2",
               "defense_mode": "NONE",
               "T_delivery_p90_s": (round(sorted(dels)[min(len(dels) - 1,
                                    int(round(0.9 * (len(dels) - 1))))] / 1000.0, 6)
                                    if dels else ""),
               "T_round_median_s": round(elapsed / n, 6) if n else "",
               "elapsed_s": round(elapsed, 3), "send_failures": fails, "err": err}
        row.update(hs)
        append_row(a.out, WCOLS, row)
        counts.append(n)
        print(f"  window {w:>2}: n={n:<6} T_del_med={row['T_delivery_median_s']} "
              f"T_rtt={row['T_rtt_s']} T_round={row['T_round_median_s']} "
              f"fails={fails} {err}", flush=True)
    s = sorted(counts)
    q = lambda p: s[min(len(s) - 1, int(round(p * (len(s) - 1))))]
    print(f"[C/A {a.environment}] issuances per {a.window_seconds}s window over "
          f"{len(s)} windows: min={s[0]} p50={q(0.5)} p90={q(0.9)} max={s[-1]}")


# --------------------------------------------------------------------------- Step B
ACOLS = ["environment", "omega", "N_trials", "successes", "P_observed",
         "ci_low", "ci_high", "N_issuances_median", "P_predicted",
         "delta", "verdict", "seed",
         "policy", "L", "arm", "defense_mode", "N_window_prereg",
         "N_issuances_median_unsuccessful", "P_from_measured_N",
         "window_seconds", "total_seconds", "errs"] + HOST_COLS + ["host_samples"]


def host_summary(samples, tag):
    """One row per cell, but the machine state moves during a cell that can run an hour.
    Numeric fields are therefore reported as the MEDIAN over the per-trial samples, and
    `host_samples` says how many there were.  Static fields (core counts, total memory)
    are constant, so their median is that constant."""
    out = {c: UNRECORDED for c in HOST_COLS}
    out["host_run_tag"] = tag or UNRECORDED
    out["host_samples"] = len(samples)
    if not samples:
        return out
    for c in HOST_COLS:
        if c == "host_run_tag":
            continue
        vals = [s[c] for s in samples if isinstance(s[c], (int, float))]
        out[c] = round(statistics.median(vals), 1) if vals else UNRECORDED
    return out


def load_prereg(path, environment, omega):
    with open(path) as fh:
        for r in csv.DictReader(fh):
            if r["environment"] == environment and int(r["omega"]) == omega:
                return int(r["N_window_predicted"]), float(r["P_predicted"])
    sys.exit(f"no pre-registered row for environment={environment} omega={omega} in {path}")


def step_b(a):
    n_window_prereg, p_pred = load_prereg(a.prereg, a.environment, a.omega)
    log = AppLog(a.applog)
    rcv, tgt = target_rule(a.L)
    print(f"[C/B {a.environment} omega={a.omega}] {a.policy} L={a.L} trials={a.trials} "
          f"x {a.window_seconds}s  prereg N_window={n_window_prereg} P_pred={p_pred:.6f}",
          flush=True)
    succ = 0
    errs = 0
    used = []
    used_fail = []
    hsamples = []
    t_all = time.perf_counter()
    for t in range(a.trials):
        if a.restart_every and t > 0 and t % a.restart_every == 0:
            restart(a.restart_script)
            log = AppLog(a.applog)
            rcv, tgt = target_rule(a.L)
        hsamples.append(host_state(a.run_tag))    # sampled OUTSIDE the timed window
        att = fresh_attacker(a.L, f"t{t}")        # setup is OUTSIDE the timed window
        t0 = time.perf_counter()
        n, hit, reads, elapsed, err = run_window(att, rcv, tgt, t0 + a.window_seconds)
        if err:
            errs += 1
            print(f"   TRIAL {t} ERROR: {err}", flush=True)
            continue
        succ += hit
        used.append(n)
        if not hit:
            used_fail.append(n)
        if (t + 1) % 10 == 0:
            el = time.perf_counter() - t_all
            print(f"   {t+1}/{a.trials} succ={succ} errs={errs} "
                  f"({el:.0f}s, {el/(t+1):.1f}s/trial)", flush=True)
    if errs:
        print(f"ABORT: {errs}/{a.trials} trials failed on transport — NO ROW WRITTEN")
        sys.exit(2)
    n_eff = len(used)
    p_obs, lo, hi = H.wilson(succ, n_eff)
    n_med = statistics.median(used) if used else 0
    p_from_measured = 1.0 - (1.0 - 1.0 / a.omega) ** n_med
    dels, fails = log.since()
    row = {"environment": a.environment, "omega": a.omega, "N_trials": n_eff,
           "successes": succ, "P_observed": round(p_obs, 6),
           "ci_low": round(lo, 6), "ci_high": round(hi, 6),
           "N_issuances_median": n_med, "P_predicted": round(p_pred, 6),
           "delta": round(p_obs - p_pred, 6),
           "verdict": "MATCH" if (lo - EPS <= p_pred <= hi + EPS) else "MISMATCH",
           "seed": a.seed, "policy": a.policy, "L": a.L, "arm": "A2",
           "defense_mode": "NONE", "N_window_prereg": n_window_prereg,
           "N_issuances_median_unsuccessful":
               (statistics.median(used_fail) if used_fail else ""),
           "P_from_measured_N": round(p_from_measured, 6),
           "window_seconds": a.window_seconds,
           "total_seconds": round(time.perf_counter() - t_all, 1), "errs": errs}
    row.update(host_summary(hsamples, a.run_tag))
    append_row(a.out, ACOLS, row)
    print(f"[C/B {a.environment} omega={a.omega}] DONE succ={succ}/{n_eff} "
          f"P_obs={p_obs:.6f} CI=[{lo:.6f},{hi:.6f}] P_pred={p_pred:.6f} "
          f"-> {row['verdict']}   N_med={n_med} (unsuccessful trials: "
          f"{row['N_issuances_median_unsuccessful']})  "
          f"{row['total_seconds']}s  send_failures={fails}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["windows", "attack"])
    ap.add_argument("--environment", required=True, choices=["local_sink", "public_smtp"])
    ap.add_argument("--policy", required=True)
    ap.add_argument("--L", type=int, required=True)
    ap.add_argument("--omega", type=int, required=True)
    ap.add_argument("--windows", type=int, default=20)
    ap.add_argument("--trials", type=int, default=50)
    ap.add_argument("--window-seconds", type=float, default=T_WINDOW)
    ap.add_argument("--applog", default="")
    ap.add_argument("--prereg", default="")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--restart-every", type=int, default=0)
    ap.add_argument("--restart-script", default="")
    ap.add_argument("--run-tag", default="",
                    help="free-text session identifier written to host_run_tag, so rows "
                         "from different sessions can be told apart (deviations.md R8)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.mode == "windows":
        step_a(a)
    else:
        if not a.prereg:
            sys.exit("--prereg is required in attack mode: the prediction is scored "
                     "against the committed record, never recomputed here")
        step_b(a)


if __name__ == "__main__":
    main()
