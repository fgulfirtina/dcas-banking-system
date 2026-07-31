package org.otp.dcas_banking_system.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.otp.dcas_banking_system.config.DcasExperimentProperties;
import org.otp.dcas_banking_system.model.User;
import org.otp.dcas_banking_system.repository.UserRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * M2 "TSW Rotation" (Phase 2, feature-flagged, default OFF via tswRotationPeriod=0).
 *
 * After r successful DCAS completions the user is forced to rotate the TSW.
 * Rotation replaces the secret, so an attacker's accumulated partial knowledge
 * (CollectorAttacker) becomes stale. r=0 disables the mechanism entirely.
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class TswRotationService {

    private final DcasExperimentProperties props;
    private final UserRepository userRepository;
    private final EncryptionService encryptionService;

    public boolean enabled() {
        return props.getTswRotationPeriod() > 0;
    }

    /** Record one successful DCAS use; flag rotation once the period is reached. */
    @Transactional
    public void recordSuccessfulUse(String username) {
        if (!enabled()) return;
        User user = userRepository.findByUsername(username).orElse(null);
        if (user == null) return;
        int count = user.getTswUseCount() + 1;
        user.setTswUseCount(count);
        if (count >= props.getTswRotationPeriod()) {
            user.setTswRotationRequired(true);
            log.info("M2: TSW rotation now REQUIRED for {} after {} uses (r={})",
                    username, count, props.getTswRotationPeriod());
        }
        userRepository.save(user);
    }

    public boolean isRotationRequired(User user) {
        return enabled() && user.isTswRotationRequired();
    }

    /** Rotate the TSW to a new secret and reset the counter/flag. */
    @Transactional
    public void rotate(String username, String newTsw) {
        User user = userRepository.findByUsername(username).orElseThrow();
        user.setTswEncrypted(encryptionService.encrypt(newTsw));
        user.setTswUseCount(0);
        user.setTswRotationRequired(false);
        userRepository.save(user);
        log.info("M2: TSW rotated for {}", username);
    }
}
