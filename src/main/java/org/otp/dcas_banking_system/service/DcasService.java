package org.otp.dcas_banking_system.service;

import com.warrenstrange.googleauth.GoogleAuthenticator;
import jakarta.annotation.PostConstruct;
import lombok.extern.slf4j.Slf4j;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.SegmentPolicy;
import org.otp.dcas_banking_system.model.User;
import org.springframework.stereotype.Service;

import java.security.SecureRandom;
import java.util.List;
import java.util.Random;
import java.util.stream.Collectors;

/**
 * DCAS challenge generation and verification, parameterized by
 * {@link DcasExperimentProperties} (Phase 1).
 *
 * A challenge is a RULE: which positions of the TSW and of the 6-digit TOTP are
 * read, and in which order they are concatenated (composite length fixed at 6).
 * Position selection follows the configured {@link SegmentPolicy}. The realized
 * rule space |Omega| is computed by {@link RuleSpaceCalculator} from exactly the
 * space this generator draws from.
 */
@Slf4j
@Service
public class DcasService {

    private final EncryptionService encryptionService;
    private final DcasExperimentProperties props;
    private final RuleSpaceCalculator ruleSpace;
    private final GoogleAuthenticator gAuth = new GoogleAuthenticator();
    private final Random random;

    public DcasService(EncryptionService encryptionService,
                       DcasExperimentProperties props,
                       RuleSpaceCalculator ruleSpace) {
        this.encryptionService = encryptionService;
        this.props = props;
        this.ruleSpace = ruleSpace;
        this.random = switch (props.getRngMode()) {
            case JAVA_UTIL_RANDOM -> new Random();
            case SEEDED_TEST -> new Random(props.getSeed());
            case SECURE_RANDOM -> new SecureRandom();
        };
    }

    /** Session/pending-stored RULE (never the answer). */
    public static class ChallengeRule {
        public String instruction;
        public int[] tswIdx;      // positions read from the TSW (0-based, sorted)
        public int[] totpIdx;     // positions read from the 6-digit TOTP (0-based, sorted)
        public boolean tswFirst;  // concatenation order
        public int tswLen;        // = tswIdx.length (m)
        public int totpLen;       // = totpIdx.length (6 - m)
    }

    // ----- generation -----

    public ChallengeRule generateChallengeRule(User user) {
        int tswLength = encryptionService.decrypt(user.getTswEncrypted()).length();
        return buildRule(tswLength);
    }

    /** Pure generation for a given TSW length — no decryption (unit-testable). */
    public ChallengeRule buildRule(int tswLength) {
        List<Integer> ms = validMValues(tswLength);
        if (ms.isEmpty()) {
            throw new IllegalStateException("No valid m for tswLength=" + tswLength
                    + " and mValues=" + props.getMValues());
        }
        int m = ms.get(random.nextInt(ms.size()));
        int totpLen = 6 - m;

        SegmentPolicy policy = props.getSegmentPolicy();
        int[] tswIdx = SegmentSelector.select(policy, tswLength, m, random);
        int[] totpIdx = SegmentSelector.select(policy, 6, totpLen, random);
        boolean tswFirst = random.nextBoolean();

        ChallengeRule r = new ChallengeRule();
        r.tswIdx = tswIdx;
        r.totpIdx = totpIdx;
        r.tswFirst = tswFirst;
        r.tswLen = m;
        r.totpLen = totpLen;
        r.instruction = describe(r);
        return r;
    }

    private List<Integer> validMValues(int tswLength) {
        return RuleSpaceCalculator.validMValues(props.getMValues(), tswLength);
    }

    private String describe(ChallengeRule r) {
        String tswText = "TSW chars at positions " + idxList(r.tswIdx);
        String totpText = "TOTP digits at positions " + idxList(r.totpIdx);
        return r.tswFirst ? tswText + " AND THEN " + totpText
                          : totpText + " AND THEN " + tswText;
    }

    private static String idxList(int[] idx) {
        // human-facing 1-based positions
        return java.util.Arrays.stream(idx).mapToObj(i -> String.valueOf(i + 1))
                .collect(Collectors.joining(","));
    }

    // ----- verification (checks current, -30s, +30s TOTP windows) -----

    public boolean verifyChallenge(User user, ChallengeRule rule, String userResponse) {
        if (rule == null || userResponse == null) return false;

        String tsw = encryptionService.decrypt(user.getTswEncrypted());
        String totpSecret = encryptionService.decrypt(user.getTotpSecretEncrypted());

        for (int idx : rule.tswIdx) {
            if (idx < 0 || idx >= tsw.length()) return false; // TSW length mismatch guard
        }
        String tswPart = pick(tsw, rule.tswIdx);

        long currentTime = System.currentTimeMillis() / 30000;
        long[] windows = { currentTime, currentTime - 1, currentTime + 1 };

        for (long timeWindow : windows) {
            int code = gAuth.getTotpPassword(totpSecret, timeWindow * 30000);
            String totp = String.format("%06d", code);
            String totpPart = pick(totp, rule.totpIdx);
            String expected = rule.tswFirst ? tswPart + totpPart : totpPart + tswPart;
            if (expected.equals(userResponse)) return true;
        }
        return false;
    }

    private static String pick(String s, int[] idx) {
        StringBuilder b = new StringBuilder(idx.length);
        for (int i : idx) b.append(s.charAt(i));
        return b.toString();
    }

    // ----- realized rule space |Omega| (server-computed) -----

    /** |Omega| for the ACTIVE configuration. */
    public long realizedRuleSpaceSize() {
        return ruleSpace.omega(props.getSegmentPolicy(),
                validMValues(props.getTswLength()), props.getTswLength());
    }

    @PostConstruct
    void logActiveRuleSpace() {
        log.info("DCAS active config: segmentPolicy={}, m={}, tswLength={}, alphabet={}, rngMode={}, "
                 + "defenseMode={} -> realized |Omega| = {}",
                props.getSegmentPolicy(), props.getMValues(), props.getTswLength(),
                props.getTswAlphabet(), props.getRngMode(), props.getDefenseMode(),
                realizedRuleSpaceSize());
    }

    public String generateSecretKey() { return gAuth.createCredentials().getKey(); }
}
