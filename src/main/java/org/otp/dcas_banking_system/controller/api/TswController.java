package org.otp.dcas_banking_system.controller.api;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.otp.dcas_banking_system.dto.RotateTswRequest;
import org.otp.dcas_banking_system.service.TswRotationService;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/** M2: user-initiated TSW rotation (required after r successful DCAS uses). */
@RestController
@RequestMapping("/api/tsw")
@RequiredArgsConstructor
public class TswController {

    private final TswRotationService rotationService;

    @PostMapping("/rotate")
    public ResponseEntity<?> rotate(@Valid @RequestBody RotateTswRequest req, Authentication auth) {
        rotationService.rotate(auth.getName(), req.newTsw());
        return ResponseEntity.ok(Map.of("status", "ROTATED"));
    }
}
