package org.otp.dcas_banking_system.service;

import org.junit.jupiter.api.Test;

import java.util.Base64;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * Regression tests for FIX 1: AES/ECB (fixed hardcoded key) -> AES-256-GCM
 * (per-record IV, key from environment).
 */
class EncryptionServiceTest {

    // Test-only key (NOT the production key, which comes from DCAS_ENCRYPTION_KEY).
    private static final String KEY_B64 =
            Base64.getEncoder().encodeToString("0123456789abcdef0123456789abcdef".getBytes());

    private final EncryptionService svc = new EncryptionService(KEY_B64);

    @Test
    void roundTripReturnsOriginalPlaintext() {
        String plain = "GREENtea34";
        assertEquals(plain, svc.decrypt(svc.encrypt(plain)));
    }

    @Test
    void samePlaintextEncryptsToDifferentCiphertext_noEcbLeakage() {
        // With a random per-record IV, identical plaintexts must NOT collide.
        String plain = "SAMEWORD";
        String c1 = svc.encrypt(plain);
        String c2 = svc.encrypt(plain);
        assertNotEquals(c1, c2, "ECB-style deterministic ciphertext must not reappear");
        assertEquals(plain, svc.decrypt(c1));
        assertEquals(plain, svc.decrypt(c2));
    }

    @Test
    void tamperedCiphertextIsRejectedByGcmAuthTag() {
        String c = svc.encrypt("BLUEsky12");
        byte[] raw = Base64.getDecoder().decode(c);
        raw[raw.length - 1] ^= 0x01; // flip a bit in the tag/ciphertext
        String tampered = Base64.getEncoder().encodeToString(raw);
        assertThrows(RuntimeException.class, () -> svc.decrypt(tampered));
    }

    @Test
    void blankKeyFailsFast() {
        assertThrows(IllegalStateException.class, () -> new EncryptionService(""));
        assertThrows(IllegalStateException.class, () -> new EncryptionService(null));
    }

    @Test
    void wrongLengthKeyRejected() {
        String shortKey = Base64.getEncoder().encodeToString("too-short".getBytes());
        assertThrows(IllegalStateException.class, () -> new EncryptionService(shortKey));
    }

    @Test
    void acceptsValid256BitKey() {
        assertDoesNotThrow(() -> new EncryptionService(KEY_B64));
    }
}
