package org.otp.dcas_banking_system.service;

import org.junit.jupiter.api.Test;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class LeakageAnalyzerTest {

    private final LeakageAnalyzer la = new LeakageAnalyzer();
    private static final List<Integer> M = List.of(2, 3, 4);

    @Test
    void prefixSuffixSupport_fullWhen2MaxGeL_partialOtherwise() {
        // L=6, max m=4: 2*4=8 >= 6 -> full
        assertTrue(la.isFullSupport(SegmentPolicy.PREFIX_SUFFIX, M, 6));
        // L=8, max m=4: 2*4=8 >= 8 -> full
        assertTrue(la.isFullSupport(SegmentPolicy.PREFIX_SUFFIX, M, 8));
        // L=10, max m=4: 2*4=8 < 10 -> PARTIAL, positions {4,5} (0-based) never queried
        assertFalse(la.isFullSupport(SegmentPolicy.PREFIX_SUFFIX, M, 10));
        var support = la.supportSet(SegmentPolicy.PREFIX_SUFFIX, M, 10);
        assertEquals(8, support.size());
        assertFalse(support.contains(4));
        assertFalse(support.contains(5));
    }

    @Test
    void contiguousAndArbitraryAlwaysFullSupport() {
        for (int L : new int[]{6, 8, 10}) {
            assertTrue(la.isFullSupport(SegmentPolicy.CONTIGUOUS, M, L));
            assertTrue(la.isFullSupport(SegmentPolicy.ARBITRARY, M, L));
        }
    }

    @Test
    void deadChars_prefixSuffixOnly() {
        // PREFIX_SUFFIX L=10, max m=4: 10 - 2*4 = 2 never-queried chars
        assertEquals(2, la.deadChars(SegmentPolicy.PREFIX_SUFFIX, M, 10));
        assertEquals(0, la.deadChars(SegmentPolicy.PREFIX_SUFFIX, M, 8));
        // sliding/arbitrary always cover everything -> 0 dead chars
        assertEquals(0, la.deadChars(SegmentPolicy.CONTIGUOUS, M, 10));
        assertEquals(0, la.deadChars(SegmentPolicy.ARBITRARY, M, 10));
    }

    @Test
    void expectedKFunctional_isFiniteEvenWhenSupportPartial() {
        // PREFIX_SUFFIX L=10 has 2 dead chars but functional recovery targets only
        // the 8 support positions -> FINITE, ~9 (m=4 prefix and m=4 suffix, each p=1/6).
        var ek = la.expectedKFunctional(SegmentPolicy.PREFIX_SUFFIX, M, 10, 100_000, 0);
        assertFalse(ek.infinite());
        assertEquals(9.0, ek.mean(), 0.6, "E[k]_functional should be ~9");
    }

    @Test
    void expectedKFunctional_reproducibleWithSameSeed() {
        var a = la.expectedKFunctional(SegmentPolicy.ARBITRARY, M, 10, 20_000, 7);
        var b = la.expectedKFunctional(SegmentPolicy.ARBITRARY, M, 10, 20_000, 7);
        assertEquals(a.mean(), b.mean(), 0.0, "same seed must be reproducible");
        assertTrue(a.mean() > 0);
    }

    @Test
    void entropyBits_mixedAlphabet() {
        // m=4, MIXED(62): 4*log2(62) + 2*log2(10) ~= 30.46
        assertEquals(30.46, la.entropyBits(4, 62), 0.05);
        // NUMERIC(10): constant 6*log2(10) regardless of m
        assertEquals(la.entropyBits(2, 10), la.entropyBits(4, 10), 1e-9);
    }
}
