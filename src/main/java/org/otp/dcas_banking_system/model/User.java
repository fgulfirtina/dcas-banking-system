package org.otp.dcas_banking_system.model;

import jakarta.persistence.*;
import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
@Data
@Table(name = "users")
public class User {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, nullable = false)
    private String username;

    @Column(nullable = false)
    private String fullName;

    @Column(unique = true, nullable = false)
    private String email;

    @Column(nullable = false)
    private String password;

    // Encrypted security fields
    private String tswEncrypted;
    private String apwEncrypted;
    private String totpSecretEncrypted;

    // Banking
    private BigDecimal balance = new BigDecimal("10000.00");
    @Column(unique = true)
    private String accountNumber; // IBAN (TR...)

    // User settings
    private BigDecimal dcasTransactionLimit = BigDecimal.ZERO;
    private boolean loginSecurityEnabled = false;
    private boolean transferSecurityEnabled = true;

    // Locking mechanism
    private int failedAttempts = 0;
    private boolean accountLocked = false;
    private LocalDateTime lockTime;
    private String unlockToken;
    private String recoveryToken;
}