package org.otp.dcas_banking_system.service;

import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;

import java.util.Random;

/**
 * Shared, O(n) position selection used by BOTH the live generator
 * ({@link DcasService}) and the leakage Monte-Carlo ({@link LeakageAnalyzer}),
 * so simulated and issued rules are drawn from the same distribution.
 *
 * Returns k ascending positions out of [0, n) per the policy:
 *   PREFIX_SUFFIX : prefix [0,k) or suffix [n-k, n)
 *   CONTIGUOUS    : a random contiguous window
 *   ARBITRARY     : a uniform random k-subset (ascending)
 */
public final class SegmentSelector {

    private SegmentSelector() {}

    public static int[] select(SegmentPolicy policy, int n, int k, Random rng) {
        return switch (policy) {
            case PREFIX_SUFFIX -> rng.nextBoolean() ? range(0, k) : range(n - k, k);
            case CONTIGUOUS -> range(rng.nextInt(n - k + 1), k);
            case ARBITRARY -> arbitrary(n, k, rng);
        };
    }

    private static int[] range(int start, int k) {
        int[] out = new int[k];
        for (int i = 0; i < k; i++) out[i] = start + i;
        return out;
    }

    private static int[] arbitrary(int n, int k, Random rng) {
        int[] pool = new int[n];
        for (int i = 0; i < n; i++) pool[i] = i;
        for (int i = 0; i < k; i++) {                 // partial Fisher-Yates
            int j = i + rng.nextInt(n - i);
            int t = pool[i]; pool[i] = pool[j]; pool[j] = t;
        }
        int[] out = new int[k];
        System.arraycopy(pool, 0, out, 0, k);
        java.util.Arrays.sort(out);
        return out;
    }
}
