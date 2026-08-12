#!/usr/bin/env python3
"""
EXPERIMENT B — Shopping attack in arm A2/MAILBOX over a LOCAL SMTP relay.

Addresses reviewer K3/N7: the manuscript claims out-of-band delivery latency "drops
to zero in production and the protection vanishes", but that was only computed from
the model; there was no low-latency MEASUREMENT (the only real datum was Gmail
p50 = 2.131 s). Here the app sends real challenge e-mails through a local SMTP sink
(delivery latency measured separately, < 100 ms), so the A2 sample budget is
N_window = floor(T_window / T_delivery) with a MEASURED T_delivery.

Attacker: Shopping_new_txn holding one target rule, sampling fresh rules (new nonce)
up to the window budget N_window; wins if any equals the target. Per-sample match
prob = 1/omega. Prediction (pre-registered from the measured T):
    P = 1 - (1 - 1/omega)^(T_window / T_delivery_median).

The server must be started at the policy/L that realises the target omega and with
the local relay wired in (mail-sink=false). Parallelised over independent trials.
"""
import argparse, csv, math, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import harness as H

T_WINDOW = 90.0
_cnt = 0
_lock = threading.Lock()
def uid():
    global _cnt
    with _lock:
        _cnt += 1
        return _cnt

def fresh_user(tag, tsw):
    n = uid()
    email = f"eb.{tag}.{n}.{threading.get_ident()%100000}.{int(time.time()*1000)%100000}@x.local"
    _, reg = H.req('POST', '/api/auth/register',
                   body={"fullName": f"U {email}", "email": email, "password": H.PW,
                         "tsw": tsw, "apw": "Anchor"})
    _, lg = H.req('POST', '/api/auth/login', body={"email": email, "password": H.PW})
    jwt = lg.get('token')
    acc = H.req('GET', '/api/account/balance', jwt)[1].get('accountNumber')
    return {"email": email, "jwt": jwt, "acc": acc, "tsw": tsw}

def rule_key(r):
    return (tuple(r['tswIdx']), tuple(r['totpIdx']), r['tswFirst'])

def one_trial_retry(tgt, rcv, L, cap, tries=4):
    """Retry a trial that fails for TRANSPORT reasons (server restart window, socket
    reset). A transport failure is not evidence about the attacker, so it must never
    be scored as a miss; re-running the trial is the correct handling. Only when all
    retries are exhausted does the error propagate and abort the cell."""
    last = None
    for t in range(tries):
        try:
            return one_trial(tgt, rcv, L, cap)
        except Exception as e:
            last = e
            time.sleep(1.5 * (t + 1))
    raise last

def one_trial(tgt, rcv, L, cap):
    """Raises on transport failure so a dead server can never be scored as a miss."""
    au = fresh_user("a", H.tsw_for(L))
    if not au.get("jwt"):
        raise RuntimeError("registration/login failed (server unhealthy)")
    for i in range(cap):
        st, ch = H.issue(au, rcv, amount=1.00, nonce=f"n{i}")
        if st != 202:
            break
        _, rule = H.oracle(au, ch["challengeId"])
        if "tswIdx" not in rule:
            raise RuntimeError(f"oracle returned no rule: {rule}")
        if rule_key(rule) == tgt:
            return 1
    return 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--omega", type=int, required=True)
    ap.add_argument("--L", type=int, required=True)
    ap.add_argument("--T_median", type=float, required=True, help="measured delivery median (s)")
    ap.add_argument("--N", type=int, default=1000)
    ap.add_argument("--arm", default="A2")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--restart-every", type=int, default=0,
                    help="restart the app every N trials (bounds pending-challenge heap)")
    ap.add_argument("--restart-script", default="",
                    help="path to a no-arg bash script that restarts the app, exit 0 when ready")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    n_window = int(T_WINDOW / a.T_median)            # floor
    p = 1.0 / a.omega
    P_pred = 1.0 - (1.0 - p) ** (T_WINDOW / a.T_median)

    rcv = H.receiver()
    tu = fresh_user("tgt", H.tsw_for(a.L))
    _, tch = H.issue(tu, rcv, nonce="tgt")
    _, target = H.oracle(tu, tch["challengeId"])
    tgt = rule_key(target)

    print(f"[exp_b omega={a.omega}] L={a.L} T_med={a.T_median}s N_window={n_window} "
          f"N={a.N} P_pred={P_pred:.6f} workers={a.workers}")
    succ = 0; done = 0; errs = 0; t0 = time.perf_counter()
    # Chunking: RestChallengeStore never evicts pending challenges, so a high-omega
    # cell (~omega issuances per trial) would exhaust the JVM heap. Trials are
    # independent, so they run in chunks with an app restart between chunks; the
    # target rule is a plain value and stays valid across restarts.
    chunk = a.restart_every if a.restart_every > 0 else a.N
    remaining = a.N; chunk_i = 0
    while remaining > 0:
        this = min(chunk, remaining)
        if chunk_i > 0 and a.restart_script:
            print(f"   -- restarting app before chunk {chunk_i+1} (heap hygiene) --", flush=True)
            # invoke bash directly: shell=True would go through cmd.exe on Windows,
            # which does not honour POSIX quoting and silently fails to find the script
            if subprocess.call(["bash", a.restart_script]) != 0:
                print("ABORT: app restart failed — NO ROW WRITTEN"); sys.exit(3)
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            futs = [ex.submit(one_trial_retry, tgt, rcv, a.L, n_window) for _ in range(this)]
            for f in as_completed(futs):
                try:
                    succ += f.result()
                except Exception as e:
                    errs += 1
                    if errs <= 3:
                        print(f"   TRIAL ERROR ({type(e).__name__}): {str(e)[:120]}", flush=True)
                done += 1
                if done % 100 == 0:
                    el = time.perf_counter() - t0
                    print(f"   {done}/{a.N} succ={succ} err={errs} "
                          f"p={succ/max(1,done-errs):.4f} ({el:.0f}s, {done/el:.2f} trials/s)",
                          flush=True)
        remaining -= this; chunk_i += 1
    if errs:
        print(f"ABORT: {errs}/{a.N} trials failed (server unhealthy) — NO ROW WRITTEN")
        sys.exit(2)
    p_obs, lo, hi = H.wilson(succ, a.N)
    EPS = 1e-9   # see rederive_verdicts.py: Wilson hi is 1-1.1e-16 when succ==N
    verdict = "MATCH" if (lo - EPS <= P_pred <= hi + EPS) else "MISMATCH"
    row = {"omega": a.omega, "T_delivery_median": a.T_median, "N_window": n_window,
           "N_trials": a.N, "successes": succ, "P_observed": round(p_obs, 6),
           "ci_low": round(lo, 6), "ci_high": round(hi, 6), "P_predicted": round(P_pred, 6),
           "delta": round(p_obs - P_pred, 6), "verdict": verdict, "seed": a.seed}
    cols = ["omega", "T_delivery_median", "N_window", "N_trials", "successes", "P_observed",
            "ci_low", "ci_high", "P_predicted", "delta", "verdict", "seed"]
    write_header = not os.path.exists(a.out)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        if write_header: w.writeheader()
        w.writerow(row)
    el = time.perf_counter() - t0
    print(f"[exp_b omega={a.omega}] DONE succ={succ}/{a.N} P_obs={p_obs:.6f} "
          f"CI=[{lo:.6f},{hi:.6f}] P_pred={P_pred:.6f} -> {verdict}  ({el:.0f}s)")

if __name__ == "__main__":
    main()
