#!/usr/bin/env python3
"""
EXPERIMENT A — B (issuance budget) sweep with lockout HELD FIXED at 3.

Addresses reviewer N12 / K2 confound: every prior cell had B = lockout = 3, so no
measurement could tell the issuance-budget control apart from the answer-lockout
control. Here lockout is FIXED at 3 (server default MAX_FAILED_ATTEMPTS) and never
exercised (this attacker only ISSUES challenges and reads the ORACLE; it never
submits a wrong ANSWER, so User.failedAttempts stays 0 in every trial). Only the
server-enforced M1 budget B stops it (HTTP 429). If P moves with B while lockout is
pinned, the two controls are MEASURABLY distinct.

Arm A3/ORACLE, Shopping_new_txn: attacker holds one target rule, opens fresh
transactions (new nonce -> fresh rule each issuance) and wins if any issued rule
equals the target. Per-sample match prob = 1/|Omega| (=1/24 as-shipped).
Prediction: P = 1 - (1 - 1/|Omega|)^B ; for UNLIMITED, ^N_A3 (window-limited).

Run against a LIVE server started at the matching defense/budget. Parallelised
across independent trials (fresh user per trial) — concurrency changes only
wall-clock, not the measured probability.
"""
import argparse, csv, math, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import harness as H  # reuse LIVE-server helpers: req/issue/oracle/receiver/wilson

_cnt = 0
_lock = threading.Lock()
def uid():
    global _cnt
    with _lock:
        _cnt += 1
        return _cnt

def fresh_user(tag, tsw):
    # thread-safe unique email (harness.fresh_user shares a non-atomic counter)
    n = uid()
    email = f"ea.{tag}.{n}.{threading.get_ident()%100000}.{int(time.time()*1000)%100000}@x.local"
    _, reg = H.req('POST', '/api/auth/register',
                   body={"fullName": f"U {email}", "email": email, "password": H.PW,
                         "tsw": tsw, "apw": "Anchor"})
    _, lg = H.req('POST', '/api/auth/login', body={"email": email, "password": H.PW})
    jwt = lg.get('token')
    acc = H.req('GET', '/api/account/balance', jwt)[1].get('accountNumber')
    return {"email": email, "jwt": jwt, "acc": acc, "tsw": tsw}

def rule_key(r):
    return (tuple(r['tswIdx']), tuple(r['totpIdx']), r['tswFirst'])

def one_trial(tgt, rcv, L, cap):
    """One Shopping_new_txn trial: fresh user, up to `cap` fresh issuances (server
    429 stops earlier under a budget). Returns 1 if any issued rule == target.
    Raises on transport failure so a dead server can NEVER be scored as a miss."""
    au = fresh_user("a", H.tsw_for(L))
    if not au.get("jwt"):
        raise RuntimeError("registration/login failed (server unhealthy)")
    for i in range(cap):
        st, ch = H.issue(au, rcv, amount=1.00, nonce=f"n{i}")
        if st != 202:            # 429 => budget exhausted; anything else => stop
            break
        _, rule = H.oracle(au, ch["challengeId"])
        if "tswIdx" not in rule:
            raise RuntimeError(f"oracle returned no rule: {rule}")
        if rule_key(rule) == tgt:
            return 1
    return 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, required=True, help="budget; -1 = UNLIMITED")
    ap.add_argument("--N", type=int, default=10000)
    ap.add_argument("--omega", type=int, default=24)
    ap.add_argument("--L", type=int, default=6)
    ap.add_argument("--cap", type=int, default=0, help="attacker sample cap (UNLIMITED uses N_A3)")
    ap.add_argument("--n_a3", type=int, default=3457)
    ap.add_argument("--lockout", type=int, default=3)
    ap.add_argument("--defenseMode", default="M1_BUDGET")
    ap.add_argument("--arm", default="A3")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    unlimited = (a.B < 0)
    # per-trial sample cap: budget cells cap at B+1 (extra issue to observe the 429,
    # harmless); UNLIMITED caps at the window budget N_A3.
    cap = a.cap or (a.n_a3 if unlimited else a.B + 1)
    p = 1.0 / a.omega
    N_for_pred = a.n_a3 if unlimited else a.B
    P_pred = 1.0 - (1.0 - p) ** N_for_pred

    rcv = H.receiver()
    # hold ONE target rule (same methodology as committed shopping_capped cell)
    tu = fresh_user("tgt", H.tsw_for(a.L))
    _, tch = H.issue(tu, rcv, nonce="tgt")
    _, target = H.oracle(tu, tch["challengeId"])
    tgt = rule_key(target)

    Bs = "UNLIMITED" if unlimited else str(a.B)
    print(f"[exp_a B={Bs}] N={a.N} omega={a.omega} cap={cap} P_pred={P_pred:.6f} workers={a.workers}")
    succ = 0; done = 0; errs = 0; t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(one_trial, tgt, rcv, a.L, cap) for _ in range(a.N)]
        for f in as_completed(futs):
            try:
                succ += f.result()
            except Exception as e:
                errs += 1
                if errs <= 3:
                    print(f"   TRIAL ERROR ({type(e).__name__}): {str(e)[:120]}")
            done += 1
            if done % 500 == 0:
                el = time.perf_counter() - t0
                print(f"   {done}/{a.N} succ={succ} err={errs} p={succ/max(1,done-errs):.4f} "
                      f"({el:.0f}s, {done/el:.1f} trials/s)")
    # INTEGRITY GATE: a dead/unhealthy server must abort the cell, never be recorded
    # as a row of misses. No row is written unless every trial completed cleanly.
    if errs:
        print(f"ABORT: {errs}/{a.N} trials failed (server unhealthy) — NO ROW WRITTEN")
        sys.exit(2)
    p_obs, lo, hi = H.wilson(succ, a.N)
    # CI inclusion with a numerical tolerance. At succ==N the Wilson upper bound is
    # mathematically exactly 1.0 but evaluates to 1-1.1e-16 in float64, which would
    # flip a genuine MATCH to MISMATCH on a rounding artifact. EPS is 7 orders of
    # magnitude below the reported precision (6 dp), so it cannot mask a real gap.
    EPS = 1e-9
    verdict = "MATCH" if (lo - EPS <= P_pred <= hi + EPS) else "MISMATCH"
    delta = round(p_obs - P_pred, 6)
    row = {"B": Bs, "lockout": a.lockout, "arm": a.arm, "defenseMode": a.defenseMode,
           "omega": a.omega, "N": a.N, "successes": succ, "P_observed": round(p_obs, 6),
           "ci_low": round(lo, 6), "ci_high": round(hi, 6), "P_predicted": round(P_pred, 6),
           "delta": delta, "verdict": verdict, "seed": a.seed}
    cols = ["B", "lockout", "arm", "defenseMode", "omega", "N", "successes", "P_observed",
            "ci_low", "ci_high", "P_predicted", "delta", "verdict", "seed"]
    write_header = not os.path.exists(a.out)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        if write_header: w.writeheader()
        w.writerow(row)
    el = time.perf_counter() - t0
    print(f"[exp_a B={Bs}] DONE succ={succ}/{a.N} P_obs={p_obs:.6f} CI=[{lo:.6f},{hi:.6f}] "
          f"P_pred={P_pred:.6f} -> {verdict}  ({el:.0f}s)")

if __name__ == "__main__":
    main()
