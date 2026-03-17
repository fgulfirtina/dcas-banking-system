package org.otp.dcas_banking_system.service;

import jakarta.mail.internet.MimeMessage;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.stereotype.Service;

@Service
public class EmailService {

    @Autowired
    private JavaMailSender javaMailSender;

    @Value("${spring.mail.username}")
    private String senderEmail;

    // Sender name
    private static final String SENDER_NAME = "DCAS Bank Security Team";

    // General notification
    public void sendSecurityAlert(String toEmail, String toName, String subject, String apw, String body) {
        sendEmail(toEmail, toName, subject, apw, body);
    }

    // DCAS Challenge
    public void sendDcasChallenge(String toEmail, String toName, String apw, String instruction) {
        String body = "You initiated a secure transaction.\n\n" +
                "⚠️ INSTRUCTION TO VERIFY: \n" +
                "👉 " + instruction + " 👈\n\n" +
                "Please enter the combined code on the banking screen.";
        sendEmail(toEmail, toName, "Action Required: Complete Your Transaction", apw, body);
    }

    // Locking
    public void sendLockNotification(String toEmail, String toName, String apw, String unlockLink) {
        String body = "Your account has been LOCKED due to 3 consecutive failed attempts.\n\n" +
                "Click the link below to unlock immediately:\n" +
                unlockLink + "\n\n" +
                "If this wasn't you, please contact support immediately.";
        sendEmail(toEmail, toName, "SECURITY ALERT: Account Locked", apw, body);
    }

    // Common method to send mails (MimeMessage)
    private void sendEmail(String to, String toName, String subject, String apw, String body) {
        try {
            MimeMessage message = javaMailSender.createMimeMessage();
            MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");

            // Sender: "DCAS Bank Security Team <mail@gmail.com>"
            helper.setFrom(senderEmail, SENDER_NAME);

            // Recipient: "John Doe <mail@gmail.com>"
            helper.setTo(new jakarta.mail.internet.InternetAddress(to, toName));

            helper.setSubject("DCAS Bank: " + subject);

            String fullMessage = """
                    Dear %s,
                    
                    [ SECURITY WORD: %s ]
                    
                    %s
                    
                    ------------------------------------------------------
                    DCAS Bank Security Team
                    """.formatted(toName, apw, body);

            helper.setText(fullMessage);

            javaMailSender.send(message);
            System.out.println("✅ Email Sent to: " + toName);

        } catch (Exception e) {
            System.err.println("❌ Mail Error: " + e.getMessage());
        }
    }

    // Welcome and security mail to inform user
    public void sendWelcomeEmail(String toEmail, String toName, String apw) {
        String body = """
                Welcome to the DCAS Banking System!
                
                Your account has been successfully created.
                
                🔒 WHAT IS THE "SECURITY WORD" ABOVE?
                As you can see at the top of this email, we have included the Anti-Phishing Word you chose during registration.
                
                ⚠️ CRITICAL SECURITY RULE:
                From now on, EVERY official email from DCAS Bank will contain this specific word.
                
                1. Always check for this word before reading any email from us.
                2. If an email claims to be from DCAS Bank but DOES NOT contain this word, it is a SCAM (Phishing Attack).
                3. Never share your passwords or OTP codes with anyone, even bank staff.
                
                Thank you for banking securely with us.
                """;

        sendEmail(toEmail, toName, "Welcome - Important Security Information", apw, body);
    }

    // QR Code recovery
    public void sendQrRecoveryEmail(String toEmail, String toName, String apw, String recoveryLink) {
        String body = """
                You have requested to view your 2FA QR Code again.
                
                To set up your Google Authenticator, please click the secure link below:
                👉 %s
                
                This link allows you to scan the QR code again. If you did not request this, please change your password immediately.
                """.formatted(recoveryLink);

        sendEmail(toEmail, toName, "Action Required: 2FA Setup Link", apw, body);
    }

    // Login alert
    public void sendLoginNotification(String toEmail, String toName, String apw, String time) {
        String body = """
                New login detected for your DCAS Bank account.
                
                📅 Time: %s
                
                If this was you, no action is needed.
                If you do not recognize this activity, please contact support immediately.
                """.formatted(time);

        sendEmail(toEmail, toName, "Security Alert: New Login Detected", apw, body);
    }
}