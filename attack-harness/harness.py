#!/usr/bin/env python3
"""
DCAS attack harness. Talks to the LIVE server over HTTPS (no mocking). Seeded.
Writes observed results incrementally to results/attack_results.csv (resumable).
Match against pre-registered predictions is done afterwards by compare.py.

Usage:
  python attack-harness/harness.py --policy PREFIX_SUFFIX --L 6 --m 2,3,4 \
      --defense NONE --B 3 --r 0 --arm A3 --mailMode NOOP --omega 24 \
      --seed 0 --cells controls,p_sample,collector_off,replay,bruteforce
"""
import argparse, base64, hashlib, hmac, json, math, os, random, ssl, struct, time
import urllib.request, urllib.error

BASE = "https://localhost:8443"; PW = "Passw0rd!"
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "results", "attack_results.csv")
COLS = ["cell","attacker","arm","policy","L","mValues","defenseMode","B","r","rngMode",
        "mailMode","metric","N","successes","observed","ci_low","ci_high","seed","notes"]

def req(method, path, token=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    r.add_header('Content-Type', 'application/json')
    if token: r.add_header('Authorization', 'Bearer ' + token)
    try:
        with urllib.request.urlopen(r, context=CTX) as resp:
            return resp.status, json.loads(resp.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read().decode() or '{}')
        except Exception: return e.code, {}

def totp(secret, digits=6, period=30, t=None):
    if t is None: t = time.time()
    key = base64.b32decode(secret + '=' * ((8 - len(secret) % 8) % 8), casefold=True)
    h = hmac.new(key, struct.pack('>Q', int(t // period)), hashlib.sha1).digest()
    o = h[-1] & 0x0f
    return str((struct.unpack('>I', h[o:o+4])[0] & 0x7fffffff) % 10**digits).zfill(digits)

BASE_TSW = "ABCDEFGHIJKLMNOP"
def tsw_for(L):
    # TSW length MUST equal the cell's L: the server generates rules over the
    # ACTUAL registered TSW length (not the config value), and |Omega|/support
    # depend on it for CONTIGUOUS/ARBITRARY.
    return BASE_TSW[:L]

_uid = [0]
def fresh_user(tag, tsw):
    _uid[0] += 1
    email = f"h.{tag}.{_uid[0]}.{int(time.time()*1000)%100000}@x.local"
    _, reg = req('POST', '/api/auth/register',
                 body={"fullName": f"U {email}", "email": email, "password": PW, "tsw": tsw, "apw": "Anchor"})
    secret = reg.get('secret')
    _, lg = req('POST', '/api/auth/login', body={"email": email, "password": PW})
    jwt = lg.get('token')
    acc = req('GET', '/api/account/balance', jwt)[1].get('accountNumber')
    return {"email": email, "jwt": jwt, "acc": acc, "secret": secret, "tsw": tsw, "name": f"U {email}"}

def receiver():
    return fresh_user("rcv", "BLUEsky12")

def issue(u, rcv, amount=1.00, nonce=None):
    body = {"receiverAccount": rcv["acc"], "receiverName": rcv["name"], "amount": amount, "description": "h"}
    if nonce is not None: body["nonce"] = nonce
    return req('POST', '/api/transfer', u["jwt"], body)

def oracle(u, cid):
    return req('GET', f'/api/test/issued-rule?challengeId={cid}', u["jwt"])

def solve(tsw, secret, rule):
    t = totp(secret)
    a = ''.join(tsw[i] for i in rule['tswIdx'])
    b = ''.join(t[i] for i in rule['totpIdx'])
    return a + b if rule['tswFirst'] else b + a

def wilson(k, n):
    if n == 0: return (0.0, 0.0, 0.0)
    p = k / n; z = 1.96; z2 = z * z
    denom = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))) / denom
    return (p, max(0.0, centre - half), min(1.0, centre + half))

def normal_ci(vals):
    n = len(vals); m = sum(vals) / n
    var = sum((v - m) ** 2 for v in vals) / n
    half = 1.96 * math.sqrt(var / n)
    return (m, m - half, m + half)

_rows = []
def emit(cfg, cell, attacker, metric, N, successes, observed, ci_low, ci_high, notes=""):
    row = {**cfg, "cell": cell, "attacker": attacker, "metric": metric, "N": N,
           "successes": successes, "observed": round(observed, 6),
           "ci_low": round(ci_low, 6), "ci_high": round(ci_high, 6), "notes": notes}
    write_header = not os.path.exists(OUT)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    import csv
    with open(OUT, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if write_header: w.writeheader()
        w.writerow({k: row.get(k, "") for k in COLS})
    print(f"  [{cell}/{attacker}/{metric}] N={N} obs={observed:.4f} CI=[{ci_low:.4f},{ci_high:.4f}] {notes}")

# ---------- cells ----------
def cell_controls(cfg, N=200):
    rcv = receiver()
    # positive: correct answer -> 200
    su = fresh_user("ctlp", tsw_for(cfg['L'])); ok = 0
    for _ in range(N):
        st, ch = issue(su, rcv)
        if st != 202: continue
        _, rule = oracle(su, ch["challengeId"])
        stv, _ = req('POST', '/api/transfer/verify', su["jwt"],
                     {"challengeId": ch["challengeId"], "userResponse": solve(su["tsw"], su["secret"], rule)})
        ok += (stv == 200)
    p, lo, hi = wilson(ok, N); emit(cfg, "control_positive", "control", "P_success", N, ok, p, lo, hi, "expect 1.0")
    # negative: garbage -> ~0 ; fresh user each attempt (avoid lockout carry)
    ok = 0
    for _ in range(N):
        gu = fresh_user("ctln", tsw_for(cfg['L']))
        st, ch = issue(gu, rcv)
        if st != 202: continue
        stv, _ = req('POST', '/api/transfer/verify', gu["jwt"],
                     {"challengeId": ch["challengeId"], "userResponse": "ZZZZZZ"})
        ok += (stv == 200)
    p, lo, hi = wilson(ok, N); emit(cfg, "control_negative", "control", "P_success", N, ok, p, lo, hi, "expect ~0")
    return lo <= 1.0 <= hi if False else (ok == 0)

def cell_p_sample(cfg, N=10000):
    su = fresh_user("psmp", tsw_for(cfg['L'])); rcv = receiver()
    _, ch = issue(su, rcv, nonce="t0"); _, target = oracle(su, ch["challengeId"])
    key = lambda r: (tuple(r['tswIdx']), tuple(r['totpIdx']), r['tswFirst'])
    tgt = key(target); matches = 0; n = 0
    for i in range(N):
        st, ch = issue(su, rcv, nonce=f"s{i}")
        if st != 202: continue
        _, rule = oracle(su, ch["challengeId"]); n += 1
        matches += (key(rule) == tgt)
    p, lo, hi = wilson(matches, n)
    emit(cfg, "shopping_p_sample", "Shopping_new_txn", "p_per_sample", n, matches, p, lo, hi,
         f"predict 1/|O|={1/cfg['omega_i']:.5f}")

def cell_replay(cfg, N=1000):
    rcv = receiver(); ok = 0
    # capture one (Q,R) then replay R blindly in a fresh session, fresh user each attempt
    for _ in range(N):
        su = fresh_user("rep", tsw_for(cfg['L']))
        _, ch1 = issue(su, rcv, nonce="c"); _, r1 = oracle(su, ch1["challengeId"])
        R = solve(su["tsw"], su["secret"], r1)
        st, ch2 = issue(su, rcv, nonce="d")
        if st != 202: continue
        stv, _ = req('POST', '/api/transfer/verify', su["jwt"], {"challengeId": ch2["challengeId"], "userResponse": R})
        ok += (stv == 200)
    p, lo, hi = wilson(ok, N); emit(cfg, "replay", "ReplayAttacker", "P_success", N, ok, p, lo, hi,
                                    f"predict 1/|O|={1/cfg['omega_i']:.5f}")

def cell_bruteforce(cfg, N=1000):
    rcv = receiver(); ok = 0; rng = random.Random(cfg['seed_i'])
    for _ in range(N):
        bu = fresh_user("bf", tsw_for(cfg['L']))  # fresh user -> lockout resets each trial
        got = False
        for _try in range(3):  # 3 guesses then lock
            st, ch = issue(bu, rcv)
            if st != 202: break
            guess = ''.join(rng.choice("0123456789") for _ in range(6))
            stv, _ = req('POST', '/api/transfer/verify', bu["jwt"], {"challengeId": ch["challengeId"], "userResponse": guess})
            if stv == 200: got = True; break
        ok += got
    p, lo, hi = wilson(ok, N); emit(cfg, "bruteforce", "BruteForceAttacker", "P_success", N, ok, p, lo, hi,
                                    "3 numeric guesses/trial, fresh user")

def support_of(policy, ms, L):
    s = set()
    for m in ms:
        s |= (set(range(m)) | set(range(L - m, L))) if policy == "PREFIX_SUFFIX" else set(range(L))
    return s

def cell_collector(cfg, trials=500, m2_on=False):
    rcv = receiver(); support = support_of(cfg['policy'], cfg['ms'], cfg['L']); ks = []; succ = 0
    for _ in range(trials):
        su = fresh_user("col", tsw_for(cfg['L'])); revealed = set(); k = 0; done = False
        while k < 200:
            st, ch = issue(su, rcv)
            if st == 409:  # M2 rotation forced before recovery
                break
            if st != 202:
                break
            _, rule = oracle(su, ch["challengeId"]); k += 1
            # legit user completes the session (attacker observes Q and R)
            req('POST', '/api/transfer/verify', su["jwt"],
                {"challengeId": ch["challengeId"], "userResponse": solve(su["tsw"], su["secret"], rule)})
            revealed |= set(rule['tswIdx'])
            if revealed >= support:
                # live auth on a FRESH challenge using recovered TSW chars
                st2, ch2 = issue(su, rcv)
                if st2 == 202:
                    _, r2 = oracle(su, ch2["challengeId"])
                    stv, _ = req('POST', '/api/transfer/verify', su["jwt"],
                                 {"challengeId": ch2["challengeId"], "userResponse": solve(su["tsw"], su["secret"], r2)})
                    if stv == 200: done = True
                break
        if done:
            ks.append(k); succ += 1
    tag = f"M2_ON_r{cfg['r_i']}" if m2_on else "M2_OFF"
    if m2_on:
        p, lo, hi = wilson(succ, trials)
        emit(cfg, f"collector_{tag}", "CollectorAttacker", "P_recover_before_rotation", trials, succ, p, lo, hi,
             "live-auth before TSW rotation")
    else:
        m, lo, hi = normal_ci(ks) if ks else (0, 0, 0)
        emit(cfg, "collector_M2_OFF", "CollectorAttacker", "obs_to_first_live_auth", len(ks), succ, m, lo, hi,
             "mean observations to first successful live auth")

def _target_rule(cfg):
    rcv = receiver(); cu = fresh_user("tgt", tsw_for(cfg['L']))
    _, tch = issue(cu, rcv, nonce="tgt"); _, target = oracle(cu, tch["challengeId"])
    key = lambda r: (tuple(r['tswIdx']), tuple(r['totpIdx']), r['tswFirst'])
    return rcv, key, key(target)

def cell_shopping_capped(cfg, trials=1000):
    # Shopping_new_txn under a budget (M1_BUDGET/BOTH): attacker gets <=B fresh
    # issuances per window (new nonce each); success if any matches the held target.
    rcv, key, tgt = _target_rule(cfg); succ = 0
    for _ in range(trials):
        au = fresh_user("shcA", tsw_for(cfg['L'])); found = False; i = 0
        while i <= 50:
            st, ch = issue(au, rcv, nonce=f"n{i}")
            if st != 202: break            # 429 when budget exhausted
            _, rule = oracle(au, ch["challengeId"])
            if key(rule) == tgt: found = True; break
            i += 1
        succ += found
    p, lo, hi = wilson(succ, trials)
    emit(cfg, "shopping_capped", "Shopping_new_txn", "P_success", trials, succ, p, lo, hi,
         "budget-capped shopping (new nonce each)")

def cell_shopping_m1p(cfg, trials=300, cap=200):
    # Shopping_new_txn under M1P alone (idempotent, NO budget): varying the nonce
    # yields fresh rules unboundedly -> M1' does not stop this attacker.
    rcv, key, tgt = _target_rule(cfg); succ = 0
    for _ in range(trials):
        au = fresh_user("smpA", tsw_for(cfg['L'])); found = False
        for i in range(cap):
            st, ch = issue(au, rcv, nonce=f"n{i}")
            if st != 202: break
            _, rule = oracle(au, ch["challengeId"])
            if key(rule) == tgt: found = True; break
        succ += found
    p, lo, hi = wilson(succ, trials)
    emit(cfg, "shopping_m1p", "Shopping_new_txn", "P_success", trials, succ, p, lo, hi,
         "M1P alone: nonce-varied, unbounded fresh rules")

def cell_m1_budget(cfg):
    su = fresh_user("m1b", "GREENtea34"); rcv = receiver(); issued = 0
    for i in range(cfg['B_i'] + 5):
        st, _ = issue(su, rcv, nonce=f"b{i}")
        if st == 202: issued += 1
        elif st == 429: break
    emit(cfg, "m1_budget_enforcement", "Shopping_new_txn", "issuances_before_429", 1, issued, issued, issued, issued,
         f"expect = B={cfg['B_i']}")

def cell_m1p_resend(cfg):
    su = fresh_user("m1p", "GREENtea34"); rcv = receiver()
    _, ch = issue(su, rcv, nonce="fixed")
    cid0 = ch.get("challengeId"); distinct = {cid0}
    for _ in range(10):
        _, ch = issue(su, rcv, nonce="fixed")  # SAME transaction (same nonce) => resend
        distinct.add(ch.get("challengeId"))
    emit(cfg, "m1p_resend_idempotent", "ResendShopping", "distinct_rules_from_resend", 11, len(distinct), len(distinct),
         len(distinct), len(distinct), "expect 1 (same rule); P_success=0")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy"); ap.add_argument("--L", type=int); ap.add_argument("--m")
    ap.add_argument("--defense"); ap.add_argument("--B", type=int, default=-1); ap.add_argument("--r", type=int, default=0)
    ap.add_argument("--rngMode", default="SECURE_RANDOM"); ap.add_argument("--arm", default="A3")
    ap.add_argument("--mailMode", default="NOOP"); ap.add_argument("--omega", type=int)
    ap.add_argument("--seed", type=int, default=0); ap.add_argument("--cells", required=True)
    ap.add_argument("--N", type=int, default=0)
    a = ap.parse_args()
    ms = [int(x) for x in a.m.split(",")]
    cfg = {"policy": a.policy, "L": a.L, "mValues": "-".join(map(str, ms)), "defenseMode": a.defense,
           "B": a.B, "r": a.r, "rngMode": a.rngMode, "arm": a.arm, "mailMode": a.mailMode, "seed": a.seed,
           "omega_i": a.omega, "ms": ms, "r_i": a.r, "B_i": a.B, "seed_i": a.seed}
    random.seed(a.seed)
    cells = a.cells.split(",")
    print(f"=== boot cfg: {a.policy} L={a.L} m={ms} defense={a.defense} B={a.B} r={a.r} arm={a.arm} "
          f"mail={a.mailMode} |O|={a.omega} seed={a.seed} cells={cells}")
    for c in cells:
        if c == "controls": cell_controls(cfg, N=a.N or 200)
        elif c == "p_sample": cell_p_sample(cfg, N=a.N or 10000)
        elif c == "replay": cell_replay(cfg, N=a.N or 1000)
        elif c == "bruteforce": cell_bruteforce(cfg, N=a.N or 1000)
        elif c == "collector_off": cell_collector(cfg, trials=a.N or 500, m2_on=False)
        elif c == "collector_on": cell_collector(cfg, trials=a.N or 500, m2_on=True)
        elif c == "m1_budget": cell_m1_budget(cfg)
        elif c == "m1p_resend": cell_m1p_resend(cfg)
        elif c == "shopping_capped": cell_shopping_capped(cfg, trials=a.N or 1000)
        elif c == "shopping_m1p": cell_shopping_m1p(cfg, trials=a.N or 300)
        else: print("  unknown cell:", c)

if __name__ == "__main__":
    main()
