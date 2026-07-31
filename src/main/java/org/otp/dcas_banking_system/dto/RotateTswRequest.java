package org.otp.dcas_banking_system.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record RotateTswRequest(
        @NotBlank(message = "newTsw is required")
        @Size(min = 4, max = 16, message = "TSW must be 4-16 chars")
        String newTsw
) {}
