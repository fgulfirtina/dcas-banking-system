package org.otp.dcas_banking_system.service;

import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Node-local store of pending DCAS challenges for the stateless REST channel.
 *
 * The web channel keeps the issued rule in the HttpSession; the REST channel is
 * STATELESS (JWT), so a pending challenge is held here keyed by an opaque
 * challengeId until consumed or expired. TTL mirrors the web flow's 3 minutes.
 *
 * For M1' (idempotent issuance) a challenge can also be indexed by a transaction
 * key (amount + receiver + nonce): repeated requests for the SAME pending
 * transaction resolve to the SAME challenge instead of minting a fresh rule.
 */
@Component
public class RestChallengeStore {

    public record Pending(String challengeId,
                          String username,
                          DcasService.ChallengeRule rule,
                          String receiverAccount,
                          BigDecimal amount,
                          String description,
                          String txKey,       // nullable; set only in idempotent modes
                          LocalDateTime createdAt) {}

    private static final long TTL_MINUTES = 3;
    private final Map<String, Pending> byId = new ConcurrentHashMap<>();
    private final Map<String, String> idByTxKey = new ConcurrentHashMap<>();

    public String newChallengeId() {
        return UUID.randomUUID().toString();
    }

    public String put(Pending pending) {
        byId.put(pending.challengeId(), pending);
        if (pending.txKey() != null) {
            idByTxKey.put(txIndex(pending.username(), pending.txKey()), pending.challengeId());
        }
        return pending.challengeId();
    }

    public Pending get(String id) {
        return id == null ? null : byId.get(id);
    }

    /** Idempotent lookup: existing non-expired pending for this user+transaction, or null. */
    public Pending findByTxKey(String username, String txKey) {
        if (txKey == null) return null;
        String id = idByTxKey.get(txIndex(username, txKey));
        if (id == null) return null;
        Pending p = byId.get(id);
        if (p == null || isExpired(p)) {
            idByTxKey.remove(txIndex(username, txKey));
            if (p != null) byId.remove(id);
            return null;
        }
        return p;
    }

    public void remove(String id) {
        Pending p = byId.remove(id);
        if (p != null && p.txKey() != null) {
            idByTxKey.remove(txIndex(p.username(), p.txKey()));
        }
    }

    public boolean isExpired(Pending pending) {
        return ChronoUnit.MINUTES.between(pending.createdAt(), LocalDateTime.now()) > TTL_MINUTES;
    }

    private static String txIndex(String username, String txKey) {
        return username + "|" + txKey;
    }
}
