#!/usr/bin/env python3
"""M2 model curves for Fig 3: P(K<=r-1) corrected and P(K<=r) uncorrected, r=1..12,
from the seeded support-recovery Monte-Carlo (PREFIX_SUFFIX L6, m={2,3,4}).
-> results/m2_corrected_curve.csv"""
import csv, os, random
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

def support(ms, L):
    return set().union(*[(set(range(0, m)) | set(range(L - m, L))) for m in ms])

def observe(m, L, rng):
    # ONE observation reveals a prefix OR a suffix of length m (not both).
    return set(range(0, m)) if rng.random() < 0.5 else set(range(L - m, L))

def sim_K(ms, L, seed=0, trials=200_000):
    target = len(support(ms, L))
    rng = random.Random(seed); ks = []
    for _ in range(trials):
        cov = set(); k = 0
        while len(cov) < target and k < 100000:
            cov |= observe(rng.choice(ms), L, rng)
            k += 1
        ks.append(k)
    return ks

ks = sim_K([2, 3, 4], 6)
def cdf(x): return sum(1 for k in ks if k <= x) / len(ks)

rows = [{"r": r, "p_uncorrected": round(cdf(r), 5), "p_corrected": round(cdf(r - 1), 5)}
        for r in range(1, 13)]
with open(os.path.join(ROOT, "results", "m2_corrected_curve.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["r", "p_uncorrected", "p_corrected"]); w.writeheader(); w.writerows(rows)
print("wrote results/m2_corrected_curve.csv")
for row in rows: print(f"  r={row['r']:<2} P(K<=r)={row['p_uncorrected']:.3f}  P(K<=r-1)={row['p_corrected']:.3f}")
