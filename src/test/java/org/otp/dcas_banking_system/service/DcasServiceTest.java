package org.otp.dcas_banking_system.service;

import org.junit.jupiter.api.Test;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;

import java.lang.reflect.Field;
import java.security.SecureRandom;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Regression tests for FIX 2 (CSPRNG) and the |Omega|=24 invariant under the
 * default configuration (PREFIX_SUFFIX, m in {2,3,4}, tswLength 6).
 */
class DcasServiceTest {

    private DcasService svc(DcasExperimentProperties props) {
        return new DcasService(null, props, new RuleSpaceCalculator());
    }

    private DcasExperimentProperties defaultProps() {
        return new DcasExperimentProperties(); // PREFIX_SUFFIX, {2,3,4}, L=6, SECURE_RANDOM
    }

    @Test
    void realizedRuleSpaceIs24UnderDefaultConfig() {
        assertEquals(24L, svc(defaultProps()).realizedRuleSpaceSize(),
                "Default DCAS rule space must be 3 (m) x 2 x 2 x 2 = 24");
    }

    @Test
    void generatorOnlyEmitsRulesWithinTheRealizedSpace() {
        DcasService svc = svc(defaultProps());
        Set<String> keys = new HashSet<>();
        for (int i = 0; i < 20_000; i++) {
            DcasService.ChallengeRule r = svc.buildRule(6);
            assertTrue(r.tswLen >= 2 && r.tswLen <= 4, "tswLen out of {2,3,4}: " + r.tswLen);
            assertEquals(6, r.tswLen + r.totpLen, "composite length must stay 6");
            keys.add(Arrays.toString(r.tswIdx) + "|" + Arrays.toString(r.totpIdx) + "|" + r.tswFirst);
        }
        assertTrue(keys.size() <= 24, "distinct rules (" + keys.size() + ") exceeded |Omega|=24");
        assertEquals(24, keys.size(), "expected all 24 rules to appear across 20k samples");
    }

    @Test
    void challengeRngIsSecureRandomByDefault() throws Exception {
        Field f = DcasService.class.getDeclaredField("random");
        f.setAccessible(true);
        Object rng = f.get(svc(defaultProps()));
        assertTrue(rng instanceof SecureRandom,
                "challenge RNG must be SecureRandom under default rngMode, was " + rng.getClass().getName());
    }

    @Test
    void seededTestModeIsDeterministic() {
        DcasExperimentProperties p = defaultProps();
        p.setRngMode(DcasExperimentProperties.RngMode.SEEDED_TEST);
        p.setSeed(42L);
        DcasService a = svc(p);
        DcasService b = svc(p);
        // same seed -> identical first rule
        DcasService.ChallengeRule ra = a.buildRule(6);
        DcasService.ChallengeRule rb = b.buildRule(6);
        assertEquals(ra.instruction, rb.instruction, "SEEDED_TEST must be reproducible");
    }
}
