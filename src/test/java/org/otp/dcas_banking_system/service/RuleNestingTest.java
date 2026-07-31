package org.otp.dcas_banking_system.service;

import org.junit.jupiter.api.Test;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;

import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Pins the design-space claim by FULL ENUMERATION (not sampling):
 * PREFIX_SUFFIX rules ⊆ CONTIGUOUS rules ⊆ ARBITRARY rules, for the same (L, m).
 * Also cross-checks that |enumerate| == omega() for every cell (an independent
 * re-derivation of the Eq. 12 numbers).
 */
class RuleNestingTest {

    private final RuleSpaceCalculator calc = new RuleSpaceCalculator();
    private static final List<Integer> M = List.of(2, 3, 4);
    private static final int[] LENGTHS = {6, 8, 10};

    @Test
    void enumerationSizeEqualsOmega() {
        for (SegmentPolicy p : SegmentPolicy.values()) {
            for (int L : LENGTHS) {
                long omega = calc.omega(p, M, L);
                int enumerated = calc.enumerate(p, M, L).size();
                assertEquals(omega, enumerated,
                        "omega != |enumerate| for policy=" + p + " L=" + L);
            }
        }
    }

    @Test
    void ruleSetsAreNested_prefixSuffix_subset_contiguous_subset_arbitrary() {
        for (int L : LENGTHS) {
            Set<String> ps = calc.enumerate(SegmentPolicy.PREFIX_SUFFIX, M, L);
            Set<String> cont = calc.enumerate(SegmentPolicy.CONTIGUOUS, M, L);
            Set<String> arb = calc.enumerate(SegmentPolicy.ARBITRARY, M, L);

            assertTrue(cont.containsAll(ps),
                    "PREFIX_SUFFIX not subset of CONTIGUOUS at L=" + L);
            assertTrue(arb.containsAll(cont),
                    "CONTIGUOUS not subset of ARBITRARY at L=" + L);
            // strict growth (they are not equal)
            assertTrue(cont.size() > ps.size() && arb.size() > cont.size(),
                    "expected strict nesting at L=" + L);
        }
    }
}
