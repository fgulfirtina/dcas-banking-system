package org.otp.dcas_banking_system.service;

import org.junit.jupiter.api.Test;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * Locks the server-computed |Omega| numbers that feed Eq. 12. If these change,
 * the paper's numbers change — so they are pinned here.
 */
class RuleSpaceCalculatorTest {

    private final RuleSpaceCalculator calc = new RuleSpaceCalculator();
    private static final List<Integer> M = List.of(2, 3, 4);

    @Test
    void prefixSuffixIs24RegardlessOfLength() {
        assertEquals(24, calc.omega(SegmentPolicy.PREFIX_SUFFIX, M, 6));
        assertEquals(24, calc.omega(SegmentPolicy.PREFIX_SUFFIX, M, 8));
        assertEquals(24, calc.omega(SegmentPolicy.PREFIX_SUFFIX, M, 10));
    }

    @Test
    void contiguousMatchesEq12Family() {
        assertEquals(92, calc.omega(SegmentPolicy.CONTIGUOUS, M, 6));
        assertEquals(140, calc.omega(SegmentPolicy.CONTIGUOUS, M, 8));  // the {24,140} family
        assertEquals(188, calc.omega(SegmentPolicy.CONTIGUOUS, M, 10));
    }

    @Test
    void arbitraryCombinatorics() {
        // per m: C(L,m) * C(6,m) * 2
        assertEquals(1700, calc.omega(SegmentPolicy.ARBITRARY, M, 6));   // 450+800+450
        assertEquals(5180, calc.omega(SegmentPolicy.ARBITRARY, M, 8));   // 840+2240+2100
        assertEquals(12450, calc.omega(SegmentPolicy.ARBITRARY, M, 10)); // 1350+4800+6300
    }

    @Test
    void perMContributionsContiguousL8() {
        // m=2: 7*3*2=42 ; m=3: 6*4*2=48 ; m=4: 5*5*2=50  => 140
        assertEquals(42, calc.omegaForM(SegmentPolicy.CONTIGUOUS, 2, 8));
        assertEquals(48, calc.omegaForM(SegmentPolicy.CONTIGUOUS, 3, 8));
        assertEquals(50, calc.omegaForM(SegmentPolicy.CONTIGUOUS, 4, 8));
    }
}
