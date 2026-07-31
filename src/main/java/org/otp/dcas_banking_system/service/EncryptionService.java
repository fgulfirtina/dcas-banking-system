package org.otp.dcas_banking_system.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.SecureRandom;
import java.util.Arrays;
import java.util.Base64;

/**
 * Authenticated symmetric encryption for at-rest secrets (TSW, APW, TOTP secret).
 *
 * AES-256-GCM with a fresh random 96-bit IV per record. Stored form is
 * Base64( IV(12B) || ciphertext || GCM-tag(16B) ). GCM provides confidentiality
 * AND integrity, and the per-record IV means identical plaintexts yield distinct
 * ciphertexts (no ECB-style frequency leakage).
 *
 * The key is NEVER hardcoded: it is read from configuration property
 * {@code dcas.encryption.key} (Base64), which is bound from the
 * {@code DCAS_ENCRYPTION_KEY} environment variable. Startup fails fast if unset.
 */
@Service
public class EncryptionService {

    private static final int GCM_IV_BYTES = 12;   // 96-bit nonce, GCM-recommended
    private static final int GCM_TAG_BITS = 128;  // 16-byte auth tag
    private static final String TRANSFORMATION = "AES/GCM/NoPadding";

    private final SecretKeySpec keySpec;
    private final SecureRandom random = new SecureRandom();

    public EncryptionService(@Value("${dcas.encryption.key:}") String base64Key) {
        if (base64Key == null || base64Key.isBlank()) {
            throw new IllegalStateException(
                    "Encryption key not configured. Set the DCAS_ENCRYPTION_KEY environment "
                    + "variable (Base64-encoded 128/192/256-bit AES key).");
        }
        byte[] key;
        try {
            key = Base64.getDecoder().decode(base64Key.trim());
        } catch (IllegalArgumentException e) {
            throw new IllegalStateException("dcas.encryption.key is not valid Base64", e);
        }
        if (key.length != 16 && key.length != 24 && key.length != 32) {
            throw new IllegalStateException(
                    "dcas.encryption.key must decode to 16/24/32 bytes, got " + key.length);
        }
        this.keySpec = new SecretKeySpec(key, "AES");
    }

    public String encrypt(String data) {
        try {
            byte[] iv = new byte[GCM_IV_BYTES];
            random.nextBytes(iv);
            Cipher cipher = Cipher.getInstance(TRANSFORMATION);
            cipher.init(Cipher.ENCRYPT_MODE, keySpec, new GCMParameterSpec(GCM_TAG_BITS, iv));
            byte[] ct = cipher.doFinal(data.getBytes(StandardCharsets.UTF_8));
            byte[] out = ByteBuffer.allocate(iv.length + ct.length).put(iv).put(ct).array();
            return Base64.getEncoder().encodeToString(out);
        } catch (GeneralSecurityException e) {
            throw new RuntimeException("Encryption failed", e);
        }
    }

    public String decrypt(String encryptedData) {
        try {
            byte[] in = Base64.getDecoder().decode(encryptedData);
            if (in.length <= GCM_IV_BYTES) {
                throw new IllegalArgumentException("Ciphertext too short");
            }
            byte[] iv = Arrays.copyOfRange(in, 0, GCM_IV_BYTES);
            byte[] ct = Arrays.copyOfRange(in, GCM_IV_BYTES, in.length);
            Cipher cipher = Cipher.getInstance(TRANSFORMATION);
            cipher.init(Cipher.DECRYPT_MODE, keySpec, new GCMParameterSpec(GCM_TAG_BITS, iv));
            return new String(cipher.doFinal(ct), StandardCharsets.UTF_8);
        } catch (GeneralSecurityException e) {
            throw new RuntimeException("Decryption failed (wrong key or tampered ciphertext)", e);
        }
    }
}
