# DCAS Banking System

DCAS (Dynamic Composite Authentication Scheme) Banking is a secure, Spring Boot-based web application designed to simulate a modern online banking environment. It emphasizes extreme account security by implementing multiple layers of protection, including Two-Factor Authentication (2FA), Anti-Phishing protection, and dynamic user challenges for critical transactions.

## Key Features

* **Multi-Layer Security:**
    * **TOTP 2FA:** Integration with Google Authenticator for secure account registration and recovery via email links.
    * **Anti-Phishing Word (APW):** Every email sent by the system includes the user's unique APW to ensure the communication is genuinely from the bank.
    * **DCAS Challenge:** A dynamic verification system that asks users for specific, combined characters from their password during fund transfers (e.g., "Enter the 2nd and 4th characters of your password").
* **Account Protection:**
    * Auto-locking mechanism after 3 failed transaction verification attempts.
    * Real-time email alerts for new logins, account locks, and successful transfers.
* **Core Banking Operations:**
    * Secure money transfers between users with detailed descriptions.
    * Interactive transaction history dashboard with visual indicators for incoming (+) and outgoing (-) funds.
* **Session & Timeout Management:** Time-bound transaction verifications (3-minute expiry) to prevent unattended session exploits.

---

## Security Architecture (How it works)

1.  **Login:** The user authenticates, and an automated security alert is sent to their registered email address.
2.  **Transfer Initiation:** The user requests to send money. The system checks their balance and limits.
3.  **DCAS Challenge:** Instead of a standard OTP, the system emails the user a dynamic instruction (along with their APW to prevent phishing).
4.  **Verification:** The user inputs the requested characters without refreshing the secure session.
5.  **Completion / Lock:** A successful entry completes the transfer. 3 failed attempts instantly lock the account and trigger a recovery email with a secure token.

---

## Tech Stack

* **Backend:** Java 17+, Spring Boot, Spring Security, Spring Data JPA
* **Frontend:** Thymeleaf, HTML5, Bootstrap 5
* **Database:** PostgreSQL (Containerized via Docker)
* **Tools:** Maven, JavaMailSender (SMTP), Google Charts API (QR Codes)

---

## Getting Started

### Prerequisites
* Java Development Kit (JDK) 17 or higher
* Maven installed
* Docker & Docker Compose
* An active SMTP email account (e.g., Gmail with App Passwords enabled)

### Step 1: Database Setup (Docker)
This project uses PostgreSQL. A `docker-compose.yml` file is provided in the root directory. Spin up the database using the following command:

```bash
docker-compose up -d
```

### Step 2: Generate SSL Certificate (HTTPS)
This application strictly enforces HTTPS. For security reasons, the private .p12 keystore is not included in this repository. You must generate a self-signed certificate for local development.

Open your terminal, navigate to the src/main/resources/ directory, and run:

```bash
keytool -genkeypair -alias dcas -keyalg RSA -keysize 2048 -storetype PKCS12 -keystore keystore.p12 -validity 3650 -storepass changeit
```

### Step 3: Application Properties Configuration
Sensitive credentials (like email app passwords) are excluded from version control.

Open the file named application.properties inside src/main/resources/.

Replace the placeholder values (YOUR_EMAIL@gmail.com, YOUR_APP_PASSWORD) with your actual credentials.

### Step 4: Run the Application
Navigate back to the project's root directory and start the Spring Boot application:

```bash
mvn spring-boot:run
```

Access the system in your secure browser at: https://localhost:8443 (Accept the self-signed certificate warning to proceed).

---

## Security Note for Developers

Ensure that your actual application.properties and keystore.p12 files remain listed in your .gitignore to prevent accidental credential leaks.

---

## Authors

Fatmagül Fırtına — Dokuz Eylul University Computer Engineering Student

Emre Akkaya — Dokuz Eylul University Computer Engineering Student
