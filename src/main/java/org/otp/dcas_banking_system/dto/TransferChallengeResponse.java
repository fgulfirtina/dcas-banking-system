package org.otp.dcas_banking_system.dto;

/**
 * Returned by POST /api/transfer when the transfer trips the DCAS risk rules and
 * a challenge must be completed before money moves. The client answers via
 * POST /api/transfer/verify with this challengeId and the composite response.
 */
public record TransferChallengeResponse(String challengeId, String status, String message) {}
