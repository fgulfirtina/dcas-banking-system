package org.otp.dcas_banking_system.controller.api;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.DefenseMode;
import org.otp.dcas_banking_system.dto.ChallengeVerifyRequest;
import org.otp.dcas_banking_system.dto.TransactionResponse;
import org.otp.dcas_banking_system.dto.TransferChallengeResponse;
import org.otp.dcas_banking_system.dto.TransferRequest;
import org.otp.dcas_banking_system.model.Transaction;
import org.otp.dcas_banking_system.model.User;
import org.otp.dcas_banking_system.service.AuthService;
import org.otp.dcas_banking_system.service.ChallengeIssuanceTracker;
import org.otp.dcas_banking_system.service.DcasService;
import org.otp.dcas_banking_system.service.EmailService;
import org.otp.dcas_banking_system.service.EncryptionService;
import org.otp.dcas_banking_system.service.RestChallengeStore;
import org.otp.dcas_banking_system.service.TransferService;
import org.otp.dcas_banking_system.service.TswRotationService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.util.Map;

/**
 * REST transfer endpoint with DCAS channel parity (F1 fix) plus the Phase 1
 * issuance-side defenses:
 *   - M1  (challenge issuance budget): every issuance goes through the shared
 *     {@link ChallengeIssuanceTracker}; over budget => 429 (no rule minted).
 *   - M1' (idempotent issuance): in M1P_IDEMPOTENT/BOTH the rule is bound to the
 *     pending TRANSACTION (amount+receiver+nonce), so repeat requests return the
 *     SAME challenge instead of a fresh rule.
 */
@Slf4j
@RestController
@RequestMapping("/api/transfer")
@RequiredArgsConstructor
public class TransferRestController {

    private final TransferService transferService;
    private final DcasService dcasService;
    private final AuthService authService;
    private final EmailService emailService;
    private final EncryptionService encryptionService;
    private final RestChallengeStore challengeStore;
    private final ChallengeIssuanceTracker issuanceTracker;
    private final TswRotationService rotationService;
    private final DcasExperimentProperties props;

    @PostMapping
    public ResponseEntity<?> transfer(@Valid @RequestBody TransferRequest req, Authentication auth) {
        User sender = transferService.loadSender(auth.getName());
        if (sender.isAccountLocked()) {
            return ResponseEntity.status(HttpStatus.LOCKED).body(Map.of("error", "Account locked"));
        }
        if (rotationService.isRotationRequired(sender)) {
            return ResponseEntity.status(HttpStatus.CONFLICT).body(Map.of(
                    "error", "TSW rotation required (M2)", "action", "POST /api/tsw/rotate"));
        }

        transferService.validateReceiver(req.receiverAccount(), req.receiverName());
        transferService.checkBalance(sender, req.amount());

        // Channel parity: identical risk decision as web /init-transfer.
        if (!transferService.requiresChallenge(sender, req.amount())) {
            Transaction tx = transferService.executeTransfer(
                    auth.getName(), req.receiverAccount(), req.amount(), req.description());
            return ResponseEntity.ok(TransactionResponse.from(tx));
        }

        boolean idempotent = props.getDefenseMode() == DefenseMode.M1P_IDEMPOTENT
                || props.getDefenseMode() == DefenseMode.BOTH;
        String txKey = idempotent ? txKey(req) : null;

        // M1': same pending transaction -> same challenge, no fresh rule, no new count.
        if (idempotent) {
            RestChallengeStore.Pending existing = challengeStore.findByTxKey(sender.getUsername(), txKey);
            if (existing != null) {
                return ResponseEntity.status(HttpStatus.ACCEPTED).body(new TransferChallengeResponse(
                        existing.challengeId(), "CHALLENGE_REQUIRED",
                        "Existing DCAS challenge for this pending transaction (idempotent)."));
            }
        }

        // M1: issuance budget across all channels.
        if (!issuanceTracker.tryIssue(sender.getUsername())) {
            return ResponseEntity.status(HttpStatus.TOO_MANY_REQUESTS).body(Map.of(
                    "error", "Challenge issuance budget exceeded (M1)",
                    "budget", props.getChallengeBudget(),
                    "windowMinutes", props.getChallengeBudgetWindowMinutes()));
        }

        DcasService.ChallengeRule rule = dcasService.generateChallengeRule(sender);
        String challengeId = challengeStore.newChallengeId();
        challengeStore.put(new RestChallengeStore.Pending(
                challengeId, sender.getUsername(), rule, req.receiverAccount(), req.amount(),
                req.description(), txKey, LocalDateTime.now()));

        String apw = encryptionService.decrypt(sender.getApwEncrypted());
        long t0 = System.nanoTime();
        emailService.sendDcasChallenge(sender.getEmail(), sender.getFullName(), apw, rule.instruction);
        long emailMs = (System.nanoTime() - t0) / 1_000_000L;
        log.info("DCAS_EMAIL_SEND_MS {}", emailMs); // A2 latency measurement marker

        log.info("REST transfer requires DCAS challenge: from={}, amount={}, challengeId={}, idempotent={}",
                auth.getName(), req.amount(), challengeId, idempotent);
        return ResponseEntity.status(HttpStatus.ACCEPTED).body(new TransferChallengeResponse(
                challengeId, "CHALLENGE_REQUIRED",
                "DCAS challenge required. Instruction sent to the registered channel; "
                + "answer via POST /api/transfer/verify."));
    }

    @PostMapping("/verify")
    public ResponseEntity<?> verify(@Valid @RequestBody ChallengeVerifyRequest req, Authentication auth) {
        User sender = transferService.loadSender(auth.getName());
        if (sender.isAccountLocked()) {
            return ResponseEntity.status(HttpStatus.LOCKED).body(Map.of("error", "Account locked"));
        }

        RestChallengeStore.Pending pending = challengeStore.get(req.challengeId());
        if (pending == null || !pending.username().equals(sender.getUsername())) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body(Map.of("error", "Unknown or foreign challengeId"));
        }
        if (challengeStore.isExpired(pending)) {
            challengeStore.remove(req.challengeId());
            return ResponseEntity.status(HttpStatus.GONE).body(Map.of("error", "Challenge expired"));
        }

        if (dcasService.verifyChallenge(sender, pending.rule(), req.userResponse())) {
            challengeStore.remove(req.challengeId());
            issuanceTracker.recordCompletion(sender.getUsername());
            Transaction tx = transferService.executeTransfer(
                    sender.getUsername(), pending.receiverAccount(), pending.amount(), pending.description());
            rotationService.recordSuccessfulUse(sender.getUsername()); // M2
            return ResponseEntity.ok(TransactionResponse.from(tx));
        }

        boolean locked = authService.registerFailedAttempt(sender);
        if (locked) {
            challengeStore.remove(req.challengeId());
            return ResponseEntity.status(HttpStatus.LOCKED).body(Map.of("error", "Account locked"));
        }
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED).body(Map.of(
                "error", "Incorrect code",
                "attemptsLeft", 3 - sender.getFailedAttempts()));
    }

    private static String txKey(TransferRequest req) {
        String nonce = req.nonce() == null ? "" : req.nonce();
        return req.amount().toPlainString() + "|" + req.receiverAccount() + "|" + nonce;
    }
}
