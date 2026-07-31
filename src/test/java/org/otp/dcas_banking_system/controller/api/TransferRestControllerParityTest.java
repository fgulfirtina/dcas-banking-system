package org.otp.dcas_banking_system.controller.api;

import org.junit.jupiter.api.Test;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;
import org.otp.dcas_banking_system.config.DcasExperimentProperties.DefenseMode;
import org.otp.dcas_banking_system.dto.ChallengeVerifyRequest;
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

import java.math.BigDecimal;
import java.time.LocalDateTime;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

/**
 * Regression tests for FIX 3 (REST channel parity). POST /api/transfer must NOT
 * move money when DCAS risk rules require a challenge; it must issue one, to be
 * completed via POST /api/transfer/verify.
 */
class TransferRestControllerParityTest {

    private final TransferService transferService = mock(TransferService.class);
    private final DcasService dcasService = mock(DcasService.class);
    private final AuthService authService = mock(AuthService.class);
    private final EmailService emailService = mock(EmailService.class);
    private final EncryptionService encryptionService = mock(EncryptionService.class);
    private final RestChallengeStore challengeStore = mock(RestChallengeStore.class);
    private final ChallengeIssuanceTracker issuanceTracker = mock(ChallengeIssuanceTracker.class);
    private final TswRotationService rotationService = mock(TswRotationService.class);
    private final DcasExperimentProperties props = new DcasExperimentProperties(); // defenseMode=NONE

    private final TransferRestController controller = new TransferRestController(
            transferService, dcasService, authService, emailService, encryptionService,
            challengeStore, issuanceTracker, rotationService, props);

    private final Authentication auth = mock(Authentication.class);

    private User sender() {
        User u = mock(User.class);
        when(u.getUsername()).thenReturn("sender@test.local");
        when(u.isAccountLocked()).thenReturn(false);
        when(u.getApwEncrypted()).thenReturn("enc");
        when(auth.getName()).thenReturn("sender@test.local");
        when(transferService.loadSender("sender@test.local")).thenReturn(u);
        return u;
    }

    private TransferRequest req() {
        return new TransferRequest("TR123456789", "Receiver", new BigDecimal("500.00"), "d", null);
    }

    @Test
    void belowRiskRules_executesImmediately() {
        sender();
        when(transferService.requiresChallenge(any(), any())).thenReturn(false);
        when(transferService.executeTransfer(anyString(), anyString(), any(), any()))
                .thenReturn(mock(Transaction.class));

        ResponseEntity<?> resp = controller.transfer(req(), auth);

        assertEquals(HttpStatus.OK, resp.getStatusCode());
        verify(transferService).executeTransfer(eq("sender@test.local"), eq("TR123456789"), any(), any());
    }

    @Test
    void aboveRiskRules_doesNotMoveMoney_issuesChallenge() {
        sender();
        when(transferService.requiresChallenge(any(), any())).thenReturn(true);
        when(issuanceTracker.tryIssue("sender@test.local")).thenReturn(true);
        DcasService.ChallengeRule rule = new DcasService.ChallengeRule();
        rule.instruction = "TSW chars at positions 1,2 AND THEN TOTP digits at positions 3,4,5,6";
        when(dcasService.generateChallengeRule(any())).thenReturn(rule);
        when(encryptionService.decrypt("enc")).thenReturn("APW");
        when(challengeStore.newChallengeId()).thenReturn("challenge-id-1");

        ResponseEntity<?> resp = controller.transfer(req(), auth);

        assertEquals(HttpStatus.ACCEPTED, resp.getStatusCode());
        assertInstanceOf(TransferChallengeResponse.class, resp.getBody());
        assertEquals("CHALLENGE_REQUIRED", ((TransferChallengeResponse) resp.getBody()).status());
        verify(transferService, never()).executeTransfer(anyString(), anyString(), any(), any());
        verify(challengeStore).put(any());
        verify(emailService).sendDcasChallenge(any(), any(), eq("APW"), eq(rule.instruction));
    }

    @Test
    void budgetExceeded_returns429_noRuleMinted() {
        sender();
        props.setDefenseMode(DefenseMode.M1_BUDGET);
        when(transferService.requiresChallenge(any(), any())).thenReturn(true);
        when(issuanceTracker.tryIssue("sender@test.local")).thenReturn(false); // over budget

        ResponseEntity<?> resp = controller.transfer(req(), auth);

        assertEquals(HttpStatus.TOO_MANY_REQUESTS, resp.getStatusCode());
        verify(dcasService, never()).generateChallengeRule(any());
        verify(challengeStore, never()).put(any());
        props.setDefenseMode(DefenseMode.NONE);
    }

    @Test
    void idempotentMode_sameTransaction_returnsExistingChallenge() {
        User u = sender();
        props.setDefenseMode(DefenseMode.M1P_IDEMPOTENT);
        when(transferService.requiresChallenge(any(), any())).thenReturn(true);
        RestChallengeStore.Pending existing = new RestChallengeStore.Pending(
                "existing-id", "sender@test.local", new DcasService.ChallengeRule(),
                "TR123456789", new BigDecimal("500.00"), "d",
                "500|TR123456789|", LocalDateTime.now());
        when(challengeStore.findByTxKey(eq("sender@test.local"), anyString())).thenReturn(existing);

        ResponseEntity<?> resp = controller.transfer(req(), auth);

        assertEquals(HttpStatus.ACCEPTED, resp.getStatusCode());
        assertEquals("existing-id", ((TransferChallengeResponse) resp.getBody()).challengeId());
        // idempotent hit: NO fresh rule, NO new issuance recorded
        verify(dcasService, never()).generateChallengeRule(any());
        verify(issuanceTracker, never()).tryIssue(anyString());
        props.setDefenseMode(DefenseMode.NONE);
    }

    @Test
    void verifyWithCorrectAnswer_executesTransfer_andRecordsCompletion() {
        User u = sender();
        RestChallengeStore.Pending pending = new RestChallengeStore.Pending(
                "cid", "sender@test.local", new DcasService.ChallengeRule(),
                "TR123456789", new BigDecimal("500.00"), "d", null, LocalDateTime.now());
        when(challengeStore.get("cid")).thenReturn(pending);
        when(challengeStore.isExpired(pending)).thenReturn(false);
        when(dcasService.verifyChallenge(eq(u), any(), eq("ABC123"))).thenReturn(true);
        when(transferService.executeTransfer(anyString(), anyString(), any(), any()))
                .thenReturn(mock(Transaction.class));

        ResponseEntity<?> resp = controller.verify(new ChallengeVerifyRequest("cid", "ABC123"), auth);

        assertEquals(HttpStatus.OK, resp.getStatusCode());
        verify(transferService).executeTransfer(eq("sender@test.local"), eq("TR123456789"), any(), any());
        verify(challengeStore).remove("cid");
        verify(issuanceTracker).recordCompletion("sender@test.local");
    }

    @Test
    void verifyWithWrongAnswer_countsFailure_doesNotExecute() {
        User u = sender();
        RestChallengeStore.Pending pending = new RestChallengeStore.Pending(
                "cid", "sender@test.local", new DcasService.ChallengeRule(),
                "TR123456789", new BigDecimal("500.00"), "d", null, LocalDateTime.now());
        when(challengeStore.get("cid")).thenReturn(pending);
        when(challengeStore.isExpired(pending)).thenReturn(false);
        when(dcasService.verifyChallenge(eq(u), any(), anyString())).thenReturn(false);
        when(authService.registerFailedAttempt(u)).thenReturn(false);

        ResponseEntity<?> resp = controller.verify(new ChallengeVerifyRequest("cid", "WRONG1"), auth);

        assertEquals(HttpStatus.UNAUTHORIZED, resp.getStatusCode());
        verify(authService).registerFailedAttempt(u);
        verify(transferService, never()).executeTransfer(anyString(), anyString(), any(), any());
    }
}
