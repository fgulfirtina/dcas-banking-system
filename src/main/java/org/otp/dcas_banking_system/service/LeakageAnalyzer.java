package org.otp.dcas_banking_system.service;

import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Random;
import java.util.TreeSet;

/**
 * Analytic leakage / secret-lifetime metrics for the design-space map (Phase 2,
 * task 3). Cheap: closed-form support set, seeded Monte-Carlo E[k], and closed-form
 * per-session entropy. No live server, no attack traffic.
 */
@Component
public class LeakageAnalyzer {

    public record EkEstimate(double mean, double ci95HalfWidth, boolean infinite, int trials) {}

    /**
     * TSW positions that SOME challenge can read, under (policy, mValues, L).
     * If this is not all of [0, L), the TSW can NEVER be fully recovered by
     * observation alone (asymptotic leakage is bounded) -- a reportable result.
     *
     * PREFIX_SUFFIX: union over m of prefix[0,m) and suffix[L-m,L).
     * CONTIGUOUS / ARBITRARY: sliding windows / arbitrary subsets cover all of [0,L).
     */
    public TreeSet<Integer> supportSet(SegmentPolicy policy, List<Integer> mValues, int tswLength) {
        TreeSet<Integer> support = new TreeSet<>();
        List<Integer> ms = RuleSpaceCalculator.validMValues(mValues, tswLength);
        for (int m : ms) {
            switch (policy) {
                case PREFIX_SUFFIX -> {
                    for (int i = 0; i < m; i++) support.add(i);
                    for (int i = tswLength - m; i < tswLength; i++) support.add(i);
                }
                case CONTIGUOUS, ARBITRARY -> {
                    for (int i = 0; i < tswLength; i++) support.add(i);
                }
            }
        }
        return support;
    }

    public boolean isFullSupport(SegmentPolicy policy, List<Integer> mValues, int tswLength) {
        return supportSet(policy, mValues, tswLength).size() == tswLength;
    }

    public int maxLeakPerSession(List<Integer> mValues, int tswLength) {
        return RuleSpaceCalculator.validMValues(mValues, tswLength).stream()
                .mapToInt(Integer::intValue).max().orElse(0);
    }

    /**
     * TSW characters that NO challenge ever reads (zero security contribution but
     * full usability cost). This is the true never-queried count L - |support|,
     * which for PREFIX_SUFFIX equals max(0, L - 2*max(m)); for CONTIGUOUS/ARBITRARY
     * it is 0 (support is full).
     */
    public int deadChars(SegmentPolicy policy, List<Integer> mValues, int tswLength) {
        return tswLength - supportSet(policy, mValues, tswLength).size();
    }

    /**
     * FUNCTIONAL recovery: expected observed sessions until the attacker has seen
     * EVERY position in the SUPPORT SET (i.e., every character the scheme can ever
     * reveal). Never-queried positions are NOT a target -- the attacker does not
     * need them -- so this is FINITE for every configuration. Seeded Monte-Carlo;
     * every drawn position is in the support by construction.
     */
    public EkEstimate expectedKFunctional(SegmentPolicy policy, List<Integer> mValues,
                                          int tswLength, int trials, long seed) {
        List<Integer> ms = RuleSpaceCalculator.validMValues(mValues, tswLength);
        int target = supportSet(policy, mValues, tswLength).size();
        if (target == 0) return new EkEstimate(0, 0, false, trials);
        double sum = 0, sumSq = 0;
        for (int t = 0; t < trials; t++) {
            Random rng = new Random(seed * 1_000_003L + t);
            boolean[] covered = new boolean[tswLength];
            int got = 0, draws = 0;
            while (got < target && draws < 10_000_000) {
                int m = ms.get(rng.nextInt(ms.size()));
                int[] pos = SegmentSelector.select(policy, tswLength, m, rng);
                for (int p : pos) if (!covered[p]) { covered[p] = true; got++; }
                draws++;
            }
            sum += draws;
            sumSq += (double) draws * draws;
        }
        double mean = sum / trials;
        double var = Math.max(0.0, sumSq / trials - mean * mean);
        double ci = 1.96 * Math.sqrt(var / trials);
        return new EkEstimate(mean, ci, false, trials);
    }

    /** Brute-force entropy of one composite answer: m TSW chars + (6-m) TOTP digits. */
    public double entropyBits(int m, int tswAlphabetSize) {
        return m * log2(tswAlphabetSize) + (6 - m) * log2(10);
    }

    private static double log2(double x) { return Math.log(x) / Math.log(2); }
}
