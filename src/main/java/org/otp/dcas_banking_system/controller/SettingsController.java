package org.otp.dcas_banking_system.controller;

import org.otp.dcas_banking_system.model.User;
import org.otp.dcas_banking_system.repository.UserRepository;
import org.otp.dcas_banking_system.service.EmailService;
import org.otp.dcas_banking_system.service.EncryptionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import java.math.BigDecimal;
import java.util.UUID;

@Controller
public class SettingsController {

    @Autowired private UserRepository userRepository;
    @Autowired private EmailService emailService;
    @Autowired private EncryptionService encryptionService;

    @GetMapping("/settings")
    public String showSettings(Authentication auth, Model model) {
        User user = userRepository.findByEmail(auth.getName()).orElseThrow();

        model.addAttribute("currentLimit", user.getDcasTransactionLimit());
        model.addAttribute("loginEnabled", user.isLoginSecurityEnabled());
        model.addAttribute("transferEnabled", user.isTransferSecurityEnabled());

        return "settings";
    }

    @PostMapping("/settings/update")
    public String updateSettings(
            @RequestParam BigDecimal limit,
            @RequestParam(defaultValue = "false") boolean loginEnabled,
            @RequestParam(defaultValue = "false") boolean transferEnabled,
            Authentication auth, Model model) {

        User user = userRepository.findByEmail(auth.getName()).orElseThrow();

        if (limit.compareTo(BigDecimal.ZERO) < 0) limit = BigDecimal.ZERO;

        // Update settings
        user.setDcasTransactionLimit(limit);
        user.setLoginSecurityEnabled(loginEnabled);
        user.setTransferSecurityEnabled(transferEnabled);

        userRepository.save(user);

        model.addAttribute("success", "Security preferences updated successfully!");

        // Print updated values to screen
        model.addAttribute("currentLimit", limit);
        model.addAttribute("loginEnabled", loginEnabled);
        model.addAttribute("transferEnabled", transferEnabled);

        return "settings";
    }


    @PostMapping("/settings/request-qr")
    public String requestQrRecovery(Authentication auth, Model model) {
        User user = userRepository.findByEmail(auth.getName()).orElseThrow();

        // Create and save a token
        String token = UUID.randomUUID().toString();
        user.setRecoveryToken(token);
        userRepository.save(user);

        // Create link
        String recoveryLink = "https://localhost:8443/setup-2fa?token=" + token;

        // Decrypt APW and send email
        String apw = encryptionService.decrypt(user.getApwEncrypted());
        emailService.sendQrRecoveryEmail(user.getEmail(), user.getFullName(), apw, recoveryLink);

        model.addAttribute("message", "A secure link has been sent to your email!");

        // Go back to settings page
        model.addAttribute("currentLimit", user.getDcasTransactionLimit());
        model.addAttribute("loginEnabled", user.isLoginSecurityEnabled());
        model.addAttribute("transferEnabled", user.isTransferSecurityEnabled());

        return "settings";
    }

    @GetMapping("/setup-2fa")
    public String viewQrCode(@RequestParam String token, Model model) {
        // Find user with corresponding token
        User user = userRepository.findAll().stream()
                .filter(u -> token.equals(u.getRecoveryToken()))
                .findFirst()
                .orElse(null);

        if (user == null) {
            return "redirect:/login?error=invalid_token";
        }

        // Delete token for security (one time use)
        user.setRecoveryToken(null);
        userRepository.save(user);

        // Prepare QR code data
        String secret = encryptionService.decrypt(user.getTotpSecretEncrypted());
        String otpAuthUrl = String.format("otpauth://totp/DCAS_Bank:%s?secret=%s&issuer=DCAS_Bank", user.getEmail(), secret);

        model.addAttribute("otpAuthUrl", otpAuthUrl);
        model.addAttribute("secret", secret);

        return "recover_qr";
    }
}