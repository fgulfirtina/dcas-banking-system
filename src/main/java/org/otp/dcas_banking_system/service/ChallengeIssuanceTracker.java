package org.otp.dcas_banking_system.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.DefenseMode;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * M1 "Challenge Issuance Budget" counter (Phase 1 addition #1).
 *
 * Counts challenges that were ISSUED but not yet COMPLETED, per user, within a
 * sliding window W — across BOTH channels (web init-transfer, web resend-*-code,
 * REST /api/transfer). This is a SEPARATE counter from {@code User.failedAttempts}
 * (which counts wrong ANSWERS); the two never share state.
 *
 * Enforcement only happens when defenseMode includes the budget (M1_BUDGET/BOTH);
 * otherwise the tracker still records (so experiments can observe issuance rates
 * with the defense OFF).
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class ChallengeIssuanceTracker {

    private final DcasExperimentProperties props;

    /** Per-user timestamps of issued-but-uncompleted challenges (FIFO). */
    private final Map<String, Deque<LocalDateTime>> outstanding = new ConcurrentHashMap<>();

    public synchronized void recordIssuance(String username) {
        outstanding.computeIfAbsent(username, k -> new ArrayDeque<>()).addLast(LocalDateTime.now());
    }

    /** A challenge was completed (verified OK) — drop one outstanding entry. */
    public synchronized void recordCompletion(String username) {
        Deque<LocalDateTime> d = outstanding.get(username);
        if (d != null && !d.isEmpty()) d.pollFirst();
    }

    /** Issued-but-uncompleted challenges for this user within the window W. */
    public synchronized long countInWindow(String username) {
        Deque<LocalDateTime> d = outstanding.get(username);
        if (d == null) return 0;
        long w = props.getChallengeBudgetWindowMinutes();
        LocalDateTime cutoff = LocalDateTime.now().minus(w, ChronoUnit.MINUTES);
        d.removeIf(ts -> ts.isBefore(cutoff)); // age out
        return d.size();
    }

    /** True if issuing ANOTHER challenge now would exceed the configured budget B. */
    public boolean budgetEnforced() {
        DefenseMode mode = props.getDefenseMode();
        return (mode == DefenseMode.M1_BUDGET || mode == DefenseMode.BOTH)
                && props.getChallengeBudget() >= 0;
    }

    /** Check-and-record: returns true if the issuance is allowed (and records it). */
    public synchronized boolean tryIssue(String username) {
        if (budgetEnforced() && countInWindow(username) >= props.getChallengeBudget()) {
            log.warn("M1 budget exceeded for {}: outstanding={} >= B={}",
                    username, countInWindow(username), props.getChallengeBudget());
            return false;
        }
        recordIssuance(username);
        return true;
    }
}
