package org.otp.dcas_banking_system.controller.api;

import lombok.RequiredArgsConstructor;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;
import org.otp.dcas_banking_system.service.DcasService;
import org.otp.dcas_banking_system.service.RestChallengeStore;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * A3 / ORACLE threat-model arm: exposes the issued rule Q for a pending REST
 * challenge as STRUCTURED parameters. HARD-GUARDED by @Profile("experiment") --
 * the bean does not exist under the default profile (endpoint 404s), so this
 * backdoor can never ship. Only the authenticated owner's challenge is revealed.
 */
@RestController
@RequestMapping("/api/test")
@Profile("experiment")
@RequiredArgsConstructor
public class ExperimentOracleController {

    private final RestChallengeStore challengeStore;
    private final DcasExperimentProperties props;

    @GetMapping("/issued-rule")
    public ResponseEntity<?> issuedRule(@RequestParam String challengeId, Authentication auth)
            throws InterruptedException {
        // A2/MAILBOX modeled as A3/ORACLE + measured email-delivery latency.
        long delay = props.getOracleDelayMs();
        if (delay > 0) Thread.sleep(delay);

        RestChallengeStore.Pending p = challengeStore.get(challengeId);
        if (p == null || !p.username().equals(auth.getName())) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body(Map.of("error", "Unknown or foreign challengeId"));
        }
        DcasService.ChallengeRule r = p.rule();
        return ResponseEntity.ok(Map.of(
                "challengeId", challengeId,
                "tswIdx", r.tswIdx,       // 0-based TSW source positions
                "totpIdx", r.totpIdx,     // 0-based TOTP source positions
                "tswFirst", r.tswFirst,
                "tswLen", r.tswLen,
                "totpLen", r.totpLen,
                "instruction", r.instruction));
    }
}
