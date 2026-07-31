package org.otp.dcas_banking_system.service;

import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * Computes the realized challenge-rule space |Omega| directly from the
 * parameters the generator actually draws from. This is the SAME enumeration
 * {@link DcasService} uses to produce rules, so the number is "realized", not a
 * theoretical constant hand-copied into a paper.
 *
 * A rule fixes: (a) which m positions of the TSW are read, (b) which (6-m)
 * positions of the 6-digit TOTP are read, (c) the concatenation order. Composite
 * answer length is fixed at 6. Per m, the count is (TSW segment choices) *
 * (TOTP segment choices) * 2 (order). Segment choices depend on the policy:
 *
 *   PREFIX_SUFFIX : segment is a prefix or suffix           -> 2 (TSW), 2 (TOTP)
 *   CONTIGUOUS    : segment is any contiguous window        -> (L-m+1) (TSW), (m+1) (TOTP)
 *   ARBITRARY     : segment is any subset of positions      -> C(L,m) (TSW), C(6,m) (TOTP)
 *
 * (For TOTP length 6: contiguous windows of length 6-m = 6-(6-m)+1 = m+1;
 *  arbitrary subsets of size 6-m = C(6,6-m) = C(6,m).)
 *
 * WHY THE x2 IS NOT DOUBLE-COUNTING (justification, all three policies):
 * The composite answer is ALWAYS two contiguous blocks -- [TSW block]||[TOTP block]
 * or [TOTP block]||[TSW block] (see DcasService.verifyChallenge:
 *   expected = tswFirst ? tswPart+totpPart : totpPart+tswPart). The x2 is the
 * BLOCK ORDER: "AB"||"1234"=AB1234 differs from "1234"||"AB"=1234AB, and this
 * choice is independent of WHICH source positions each block reads. So the two
 * binomial/count terms enumerate source-position selection only, and x2 is a
 * separate degree of freedom -- no overlap. This is the same x2 that yields the
 * paper's CONTIGUOUS(L=6, m in 1..5) = 140.
 *
 * For ARBITRARY specifically: the second term C(6,6-m) is TOTP SOURCE selection
 * (which digits of the 6-digit code are read), NOT the answer-slot interleaving.
 * Because the answer keeps the two segments as blocks, the only arrangement
 * freedom is block order (x2). This is design decision "Model X" (block answer),
 * the consistent generalization PREFIX_SUFFIX c CONTIGUOUS c ARBITRARY.
 * The alternative "Model Y" (TSW/TOTP scattered across the 6 answer slots, where
 * C(6,m) IS the interleaving and there is no separate order factor) would give
 * C(L,m)*C(6,m) = half these numbers -- but that is a different generator and is
 * NOT what is implemented here.
 */
@Component
public class RuleSpaceCalculator {

    /** |Omega| over a set of m values for one policy and TSW length L. */
    public long omega(SegmentPolicy policy, List<Integer> mValues, int tswLength) {
        long total = 0;
        for (int m : mValues) {
            total += omegaForM(policy, m, tswLength);
        }
        return total;
    }

    /** Contribution of a single m value. */
    public long omegaForM(SegmentPolicy policy, int m, int tswLength) {
        int totpLen = 6 - m;
        long tswChoices;
        long totpChoices;
        switch (policy) {
            case PREFIX_SUFFIX -> {
                tswChoices = 2;
                totpChoices = 2;
            }
            case CONTIGUOUS -> {
                tswChoices = Math.max(0, tswLength - m + 1);
                totpChoices = Math.max(0, 6 - totpLen + 1); // = m + 1
            }
            case ARBITRARY -> {
                tswChoices = nCr(tswLength, m);
                totpChoices = nCr(6, totpLen);            // = C(6, m)
            }
            default -> throw new IllegalArgumentException("policy=" + policy);
        }
        return tswChoices * totpChoices * 2L; // x2 for concatenation order
    }

    private static long nCr(int n, int r) {
        if (r < 0 || r > n) return 0;
        r = Math.min(r, n - r);
        long result = 1;
        for (int i = 0; i < r; i++) {
            result = result * (n - i) / (i + 1);
        }
        return result;
    }

    // ----- full enumeration (independent cross-check of omega, and nesting proof) -----

    /**
     * All segment position-sets a policy can read for k positions out of n
     * (ascending). PREFIX_SUFFIX -> {prefix, suffix}; CONTIGUOUS -> every window;
     * ARBITRARY -> every k-subset. These are exactly the sets DcasService draws from.
     */
    public List<int[]> segmentChoices(SegmentPolicy policy, int n, int k) {
        List<int[]> out = new ArrayList<>();
        switch (policy) {
            case PREFIX_SUFFIX -> {
                out.add(range(0, k));
                if (k < n) out.add(range(n - k, k));
            }
            case CONTIGUOUS -> {
                for (int s = 0; s + k <= n; s++) out.add(range(s, k));
            }
            case ARBITRARY -> combinations(n, k, 0, new int[k], 0, out);
        }
        return out;
    }

    /**
     * Full set of distinct rule keys for (policy, mValues, L). A rule is
     * (TSW positions, TOTP positions, block order). |enumerate| MUST equal
     * {@link #omega}; the nesting PREFIX_SUFFIX subset of CONTIGUOUS subset of
     * ARBITRARY holds because segmentChoices are themselves nested.
     */
    public Set<String> enumerate(SegmentPolicy policy, List<Integer> mValues, int tswLength) {
        Set<String> rules = new LinkedHashSet<>();
        for (int m : validMValues(mValues, tswLength)) {
            List<int[]> tsw = segmentChoices(policy, tswLength, m);
            List<int[]> totp = segmentChoices(policy, 6, 6 - m);
            for (int[] a : tsw) {
                for (int[] b : totp) {
                    for (int order = 0; order < 2; order++) {
                        rules.add(Arrays.toString(a) + "#" + Arrays.toString(b) + "#" + order);
                    }
                }
            }
        }
        return rules;
    }

    public static List<Integer> validMValues(List<Integer> mValues, int tswLength) {
        List<Integer> out = new ArrayList<>();
        for (int m : mValues) if (m >= 1 && m <= 5 && m <= tswLength) out.add(m);
        return out;
    }

    private static int[] range(int start, int len) {
        int[] r = new int[len];
        for (int i = 0; i < len; i++) r[i] = start + i;
        return r;
    }

    private static void combinations(int n, int k, int start, int[] cur, int depth, List<int[]> out) {
        if (depth == k) { out.add(cur.clone()); return; }
        for (int i = start; i <= n - (k - depth); i++) {
            cur[depth] = i;
            combinations(n, k, i + 1, cur, depth + 1, out);
        }
    }
}
