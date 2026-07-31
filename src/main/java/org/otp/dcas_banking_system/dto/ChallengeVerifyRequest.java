package org.otp.dcas_banking_system.dto;

import jakarta.validation.constraints.NotBlank;

public record ChallengeVerifyRequest(
        @NotBlank(message = "challengeId is required")
        String challengeId,

        @NotBlank(message = "userResponse is required")
        String userResponse
) {}
