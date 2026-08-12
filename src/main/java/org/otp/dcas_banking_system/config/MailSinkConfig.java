package org.otp.dcas_banking_system.config;

import jakarta.mail.internet.MimeMessage;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Primary;
import org.springframework.context.annotation.Profile;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.JavaMailSenderImpl;

/**
 * Experiment-only mail sink: a no-op JavaMailSender so challenge issuance does NOT
 * block on real SMTP. This decouples the attacker's SAMPLING RATE (fast HTTP) from
 * the email DELIVERY latency. Delivery latency is measured separately (Phase 2,
 * p50=2.131 s) and folded into the A2 arm ANALYTICALLY (P_A2 = 1-(1-p_A3)^N,
 * N=T_window/T_delivery) — never by actually waiting per sample.
 *
 * Active only under @Profile("experiment"); production uses the real Gmail sender.
 */
@Slf4j
@Configuration
@Profile("experiment")
@ConditionalOnProperty(name = "dcas.experiment.mail-sink", havingValue = "true", matchIfMissing = true)
public class MailSinkConfig {

    @Bean
    @Primary
    public JavaMailSender noopMailSender() {
        log.warn("EXPERIMENT PROFILE: using NO-OP mail sender (emails are discarded, not sent).");
        return new JavaMailSenderImpl() {
            @Override public void send(MimeMessage mimeMessage) { /* sink */ }
            @Override public void send(MimeMessage... mimeMessages) { /* sink */ }
        };
    }
}
