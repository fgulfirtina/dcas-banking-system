#!/usr/bin/env python3
"""
Measure REAL delivery latency of the local SMTP relay (Experiment B, step 2).

Triggers N real challenge issuances against a server wired to the local SMTP sink
(mail-sink=false), each of which calls javaMailSender.send() synchronously in the
request path. The server logs the send() wall time as `DCAS_EMAIL_SEND_MS <ms>`
(TransferRestController) — the SAME quantity the Gmail p50=2.131 s was taken from.
We parse the last N such markers and report min/p50/p90/p95/max.

Writes results/local_relay_latency.csv.
"""
import argparse, csv, os, re, sys, time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import harness as H

def pct(sorted_vals, q):
    if not sorted_vals: return 0.0
    idx = min(len(sorted_vals) - 1, int(round(q * (len(sorted_vals) - 1))))
    return sorted_vals[idx]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, default=100)
    ap.add_argument("--applog", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    # baseline marker count already in log, so we only read the new ones
    before = 0
    if os.path.exists(a.applog):
        before = sum(1 for _ in re.finditer(r"DCAS_EMAIL_SEND_MS",
                                            open(a.applog, encoding="utf-8", errors="ignore").read()))

    rcv = H.receiver()
    u = H.fresh_user("relaylat", H.tsw_for(6))
    ok = 0
    for i in range(a.N):
        st, ch = H.issue(u, rcv, nonce=f"lat{i}")
        if st == 202:
            ok += 1
    time.sleep(2.0)  # let the server flush its log

    txt = open(a.applog, encoding="utf-8", errors="ignore").read()
    vals = [int(m.group(1)) for m in re.finditer(r"DCAS_EMAIL_SEND_MS (\d+)", txt)]
    new = vals[before:]                      # markers produced by this run
    new = new[-a.N:] if len(new) >= a.N else new
    if not new:
        print("ERROR: no DCAS_EMAIL_SEND_MS markers found — is org.otp at INFO and mail-sink=false?")
        sys.exit(2)
    s = sorted(new)
    stats = {"metric": "delivery_latency_ms", "N": len(new),
             "min_ms": s[0], "p50_ms": pct(s, 0.50), "p90_ms": pct(s, 0.90),
             "p95_ms": pct(s, 0.95), "max_ms": s[-1],
             "mean_ms": round(sum(s) / len(s), 3),
             "T_median_s": round(pct(s, 0.50) / 1000.0, 6),
             "source": "local SMTP sink (loopback), DCAS_EMAIL_SEND_MS marker"}
    cols = ["metric", "N", "min_ms", "p50_ms", "p90_ms", "p95_ms", "max_ms", "mean_ms",
            "T_median_s", "source"]
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerow(stats)
    print(f"issued OK={ok}/{a.N}  markers={len(new)}")
    print(f"  min={s[0]} p50={pct(s,0.5)} p90={pct(s,0.9)} p95={pct(s,0.95)} max={s[-1]} ms")
    print(f"  T_median_s={stats['T_median_s']}  -> N_window=floor(90/T)={int(90.0/max(stats['T_median_s'],1e-9))}")
    print(f"wrote {a.out}")

if __name__ == "__main__":
    main()
