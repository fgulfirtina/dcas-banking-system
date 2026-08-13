package org.otp.dcas_banking_system.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.util.List;

/**
 * Runtime-configurable DCAS experiment parameters (Phase 1).
 *
 * Everything the parameter sweep varies lives here and is read at runtime; the
 * server computes the realized rule space |Omega| from these values itself
 * (see {@link org.otp.dcas_banking_system.service.RuleSpaceCalculator}) — no
 * hand-written constants.
 *
 * Bound from {@code dcas.experiment.*} (application.yml).
 */
@ConfigurationProperties(prefix = "dcas.experiment")
public class DcasExperimentProperties {

    /** How the TSW / TOTP sub-segments are selected. */
    public enum SegmentPolicy { PREFIX_SUFFIX, CONTIGUOUS, ARBITRARY }

    /** Alphabet the TSW is drawn from — affects answer entropy, not the rule count. */
    public enum TswAlphabet {
        NUMERIC(10), ALNUM(36), MIXED(62);
        private final int size;
        TswAlphabet(int size) { this.size = size; }
        public int size() { return size; }
    }

    /** Challenge RNG source. SECURE_RANDOM is the fixed baseline (F2 fix). */
    public enum RngMode { JAVA_UTIL_RANDOM, SECURE_RANDOM, SEEDED_TEST }

    /** Threat-model knob: whether the attacker harness can observe the issued rule Q. */
    public enum QVisibility { BLIND, MAILBOX, ORACLE }

    /** Which issuance-side defenses are active. */
    public enum DefenseMode { NONE, M1_BUDGET, M1P_IDEMPOTENT, BOTH }

    // --- challenge composition ---
    /** TSW-character counts m the generator may draw (6-m TOTP digits complete the 6). */
    private List<Integer> mValues = List.of(2, 3, 4);
    private SegmentPolicy segmentPolicy = SegmentPolicy.PREFIX_SUFFIX;
    private int tswLength = 6;
    private TswAlphabet tswAlphabet = TswAlphabet.MIXED;

    // --- RNG / threat model ---
    private RngMode rngMode = RngMode.SECURE_RANDOM;
    private long seed = 0L; // only used when rngMode=SEEDED_TEST (never in reported numbers)
    private QVisibility attackerQVisibility = QVisibility.BLIND;
    /** A2 modeled as A3 + delay: ORACLE waits this long before replying, emulating
     *  email-delivery latency. Set from the measured email send latency. */
    private long oracleDelayMs = 0L;
    /** EXPERIMENT C / D2: artificial synchronous delay injected into the mail send
     *  call (server-side, inside {@code javaMailSender.send()} in the request path),
     *  emulating the blocking latency of a public SMTP submission on a LOCAL sink.
     *  This is a CALIBRATED SUBSTITUTE for a real public-SMTP measurement, used only
     *  because the public relay imposes a daily quota (deviations.md D2). The
     *  mechanism (synchronous block in the POST path, timed by the DCAS_EMAIL_SEND_MS
     *  marker) is identical to the real path; only the SOURCE of the latency is
     *  simulated. 0 = disabled (no injection). Set to 2131 to emulate the Phase-2
     *  public-SMTP p50 = 2.131 s. */
    private long mailSendDelayMs = 0L;

    // --- defenses (Phase 2 semantics, wired in Phase 1) ---
    private DefenseMode defenseMode = DefenseMode.NONE;
    /** M1: max issued-but-uncompleted challenges per user within the window. -1 = UNLIMITED. */
    private int challengeBudget = -1;
    /** M1 counting window, minutes. */
    private long challengeBudgetWindowMinutes = 10;
    /** M2: force TSW rotation after r successful uses. 0 = disabled. */
    private int tswRotationPeriod = 0;

    /** Log the full |Omega| grid (all policies x tswLengths) at startup. */
    private boolean logOmegaGridAtStartup = true;

    // getters / setters
    public List<Integer> getMValues() { return mValues; }
    public void setMValues(List<Integer> mValues) { this.mValues = mValues; }
    public SegmentPolicy getSegmentPolicy() { return segmentPolicy; }
    public void setSegmentPolicy(SegmentPolicy segmentPolicy) { this.segmentPolicy = segmentPolicy; }
    public int getTswLength() { return tswLength; }
    public void setTswLength(int tswLength) { this.tswLength = tswLength; }
    public TswAlphabet getTswAlphabet() { return tswAlphabet; }
    public void setTswAlphabet(TswAlphabet tswAlphabet) { this.tswAlphabet = tswAlphabet; }
    public RngMode getRngMode() { return rngMode; }
    public void setRngMode(RngMode rngMode) { this.rngMode = rngMode; }
    public long getSeed() { return seed; }
    public void setSeed(long seed) { this.seed = seed; }
    public QVisibility getAttackerQVisibility() { return attackerQVisibility; }
    public void setAttackerQVisibility(QVisibility attackerQVisibility) { this.attackerQVisibility = attackerQVisibility; }
    public long getOracleDelayMs() { return oracleDelayMs; }
    public void setOracleDelayMs(long oracleDelayMs) { this.oracleDelayMs = oracleDelayMs; }
    public long getMailSendDelayMs() { return mailSendDelayMs; }
    public void setMailSendDelayMs(long mailSendDelayMs) { this.mailSendDelayMs = mailSendDelayMs; }
    public DefenseMode getDefenseMode() { return defenseMode; }
    public void setDefenseMode(DefenseMode defenseMode) { this.defenseMode = defenseMode; }
    public int getChallengeBudget() { return challengeBudget; }
    public void setChallengeBudget(int challengeBudget) { this.challengeBudget = challengeBudget; }
    public long getChallengeBudgetWindowMinutes() { return challengeBudgetWindowMinutes; }
    public void setChallengeBudgetWindowMinutes(long m) { this.challengeBudgetWindowMinutes = m; }
    public int getTswRotationPeriod() { return tswRotationPeriod; }
    public void setTswRotationPeriod(int tswRotationPeriod) { this.tswRotationPeriod = tswRotationPeriod; }
    public boolean isLogOmegaGridAtStartup() { return logOmegaGridAtStartup; }
    public void setLogOmegaGridAtStartup(boolean v) { this.logOmegaGridAtStartup = v; }
}
