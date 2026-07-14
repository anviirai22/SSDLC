

--- US-01: User Registration ---



# Security Analysis: User Registration (US-01)

## 1. STRIDE Threats

### Spoofing
- **S-01**: Attacker registers using another person's email address to create fraudulent wallet accounts
- **S-02**: Attacker intercepts registration session to hijack newly created accounts
- **S-03**: System accepts registration requests without verifying the requester's identity

### Tampering
- **T-01**: Attacker modifies registration form data in transit (man-in-the-middle attack)
- **T-02**: Attacker injects malicious payloads into input fields (SQL injection, XSS)
- **T-03**: Attacker manipulates validation logic to bypass security controls

### Repudiation
- **R-01**: User denies creating an account; no audit trail exists to prove registration
- **R-02**: System does not log registration attempts with sufficient detail
- **R-03**: No email verification confirmation sent, allowing users to claim they never registered

### Information Disclosure
- **I-01**: System reveals whether an email is already registered (user enumeration)
- **I-02**: Password policy information disclosed to attackers, aiding credential attacks
- **I-03**: Error messages reveal internal system details (stack traces, database structure)
- **I-04**: Timing attacks reveal information about email existence in the system

### Denial of Service
- **D-01**: Automated mass registration attacks overwhelm the system
- **D-02**: Resource exhaustion through repeated registration attempts with complex passwords
- **D-03**: Email bombing via registration verification emails

### Elevation of Privilege
- **E-01**: Attacker exploits registration process to create admin-level accounts
- **E-02**: Input validation bypass allows execution of privileged operations
- **E-03**: Registration process creates accounts with excessive permissions by default

---

## 2. Security Requirements

| ID | Requirement |
|----|-------------|
| **SR-01-01** | The system SHALL hash all passwords using bcrypt with a cost factor of at least 12 before storage. |
| **SR-01-02** | The system SHALL validate email format using RFC 5322 compliant regex and verify domain MX records. |
| **SR-01-03** | The system SHALL enforce a minimum password length of 12 characters with at least 1 uppercase, 1 lowercase, 1 number, and 1 special character. |
| **SR-01-04** | The system SHALL implement rate limiting of 5 registration attempts per IP address per hour. |
| **SR-01-05** | The system SHALL send a verification email with a time-limited (24-hour) token to confirm email ownership. |
| **SR-01-06** | The system SHALL log all registration attempts with timestamp, IP address, email (masked), and success/failure status. |
| **SR-01-07** | The system SHALL return generic error messages that do not reveal whether an email is already registered. |
| **SR-01-08** | The system SHALL validate all input fields against a whitelist of allowed characters and maximum lengths. |
| **SR-01-09** | The system SHALL implement CSRF protection on the registration form. |
| **SR-01-10** | The system SHALL require HTTPS for all registration traffic and set Secure and HttpOnly flags on session cookies. |
| **SR-01-11** | The system SHALL implement account lockout after 10 failed verification attempts, locking for 30 minutes. |
| **SR-01-12** | The system SHALL store only the email verification token hash, not the token itself. |

---

## 3. Abuse Cases

| ID | Abuse Case Description |
|----|------------------------|
| **AC-01-01** | **Email Takeover via Registration**: Attacker registers with a victim's email address, then intercepts or social-enginees the victim into clicking the verification link to gain control of the wallet account. |
| **AC-01-02** | **Automated Account Creation**: Attacker uses bots to mass-register accounts for spam, cryptocurrency fraud, or to abuse promotional offers. |
| **AC-01-03** | **User Enumeration Attack**: Attacker submits registration forms with various emails to determine which are already registered in the system. |
| **AC-01-04** | **SQL Injection via Registration**: Attacker inputs SQL meta-characters in form fields to manipulate database queries and potentially extract or modify data. |
| **AC-01-05** | **XSS via Registration**: Attacker inputs malicious scripts in name/email fields that execute when viewed by administrators in the user management dashboard. |
| **AC-01-06** | **Weak Password Exploitation**: System allows registration with weak passwords (e.g., "Password123!"), enabling credential stuffing attacks to succeed. |
| **AC-01-07** | **Timing Attack for Email Existence**: Attacker measures response times for registered vs. unregistered emails to enumerate valid users. |
| **AC-01-08** | **Man-in-the-Middle Registration Hijacking**: Attacker intercepts registration data in transit to capture credentials or inject malicious content. |

---

## 4. Validation Test Cases

| ID | Test Case Description | Expected Result |
|----|----------------------|-----------------|
| **TC-01-01** | Submit registration with valid name, unique email, and compliant password | Registration succeeds; verification email sent |
| **TC-01-02** | Submit registration with email already in use | Registration fails; generic error message displayed |
| **TC-01-03** | Submit registration with password "weakpass" | Registration fails; password policy error displayed |
| **TC-01-04** | Submit registration with password "Str0ng!Passw0rd123" | Registration succeeds |
| **TC-01-05** | Submit registration with missing email field | Registration fails; validation error for required field |
| **TC-01-06** | Submit registration with invalid email format (e.g., "test@") | Registration fails; email format error displayed |
| **TC-01-07** | Submit registration with SQL injection payload in name field (e.g., "'; DROP TABLE users;--") | Registration fails; input sanitized; no database impact |
| **TC-01-08** | Submit registration with XSS payload in name field (e.g., "<script>alert(1)</script>") | Registration fails or input sanitized; script not stored/executed |
| **TC-01-09** | Submit 100 rapid registration requests from same IP | First 5 succeed; subsequent requests rate-limited with 429 response |
| **TC-01-10** | Submit registration, then access verification link after 25 hours | Verification fails; token expired error displayed |
| **TC-01-11** | Submit registration, then access valid verification link | Account activated; user can log in |
| **TC-01-12** | Submit registration with email containing Unicode characters (e.g., "test@exämple.com") | Registration fails or email normalized; punycode conversion attempted |
| **TC-01-13** | Intercept registration request and modify password parameter | Request rejected or tampered data detected; integrity check fails |
| **TC-01-14** | Submit registration without CSRF token | Registration fails; CSRF validation error displayed |
| **TC-01-15** | Submit registration with name exceeding 255 characters | Registration fails; maximum length validation error |

---

## 5. Sprint Security Backlog Items

| ID | Backlog Item | Priority | Estimate |
|----|--------------|----------|----------|
| **SB-01-01** | Implement password hashing using bcrypt (cost factor 12) with salt generation | High | 4 hours |
| **SB-01-02** | Add comprehensive input validation (whitelist, length limits, format checks) for all registration fields | High | 6 hours |
| **SB-01-03** | Implement email uniqueness check with timing-attack-resistant comparison | High | 2 hours |
| **SB-01-04** | Create email verification flow with secure token generation (256-bit random) and 24-hour expiration | High | 8 hours |
| **SB-01-05** | Implement rate limiting (5 requests/hour/IP) using Redis or in-memory store | High | 4 hours |
| **SB-01-06** | Add structured logging for registration events (timestamp, IP, masked email, result) | Medium | 3 hours |
| **SB-01-07** | Implement generic error messages to prevent user enumeration | Medium | 2 hours |
| **SB-01-08** | Add CSRF token generation and validation to registration form | Medium | 3 hours |
| **SB-01-09** | Implement account lockout mechanism (10 failures = 30-minute lock) | Medium | 4 hours |
| **SB-01-10** | Add CAPTCHA integration (e.g., reCAPTCHA) to prevent automated attacks | Medium | 4 hours |
| **SB-01-11** | Configure HTTPS enforcement and secure cookie flags | High | 2 hours |
| **SB-01-12** | Add security headers (X-Content-Type-Options, X-XSS-Protection, Content-Security-Policy) | Medium | 2 hours |
| **SB-01-13** | Create unit tests for input validation and sanitization functions | Medium | 4 hours |
| **SB-01-14** | Perform security code review of registration endpoint | Low | 4 hours |
| **SB-01-15** | Add integration tests for email verification flow | Medium | 3 hours |

---

## Summary

This analysis identifies **18 STRIDE threats**, **12 security requirements**, **8 abuse cases**, **15 test cases**, and **15 sprint backlog items** for the user registration feature. The highest-priority items address password hashing, input validation, rate limiting, and email verification to mitigate the most critical risks of credential theft, automated attacks, and user enumeration.


--- US-02: User Login ---

None


--- US-03: View Balance ---



Below is a structured STRIDE threat modeling analysis for **User Story US-03: View Balance**. The output is organized into five sections with clear headings and formatted identifiers.

---

## 1. STRIDE Threats

### Spoofing (S)
- **S-01**: An attacker impersonates a legitimate user by stealing or guessing session credentials to view another user’s balance.
- **S-02**: An attacker intercepts an active session (e.g., via session hijacking) to access the balance display functionality.
- **S-03**: An attacker performs a man-in-the-middle attack to intercept authentication tokens and view balance data.

### Tampering (T)
- **T-01**: An attacker modifies request parameters (e.g., account ID) to view another user’s balance (IDOR vulnerability).
- **T-02**: An attacker alters the balance response on the client side (e.g., via DOM manipulation) to display a falsified amount.
- **T-03**: An attacker tampers with logs to remove evidence of unauthorized balance access.

### Repudiation (R)
- **R-01**: A user denies viewing a balance, and the system lacks sufficient logs to prove or disprove the action.
-


--- US-04: Transfer Money ---



### 1. STRIDE Threats  
**Spoofing**  
- T-04-01: An attacker impersonates a legitimate user by stealing session credentials to initiate an unauthorized transfer.  
- T-04-02: An attacker spoofs the server to intercept and manipulate transfer requests in transit.  

**Tampering**  
- T-04-03: An attacker modifies transfer request parameters (e.g., amount, recipient) to divert funds.  
- T-04-04: An attacker alters transaction records to hide fraudulent activity.  

**Repudiation**  
- T-04-05: A user denies initiating a transfer, claiming it was unauthorized.  
- T-04-06: A system administrator denies performing a configuration change that affected transfers.  

**Information Disclosure**  
- T-04-07: Sensitive data (e.g., account balances, personal information) is exposed to unauthorized parties via logs or responses.  
- T-04-08: Transfer details are leaked through insecure channels or storage.  

**Denial of Service**  
- T-04-09: An attacker floods the transfer API to prevent legitimate users from processing transfers.  
- T-04-10: A bug or overload causes the transfer service to crash, making it unavailable.  

**Elevation of Privilege**  
- T-04-11: An attacker exploits a vulnerability to transfer money from another user’s account without authorization.  
- T-04-12: A user gains administrative privileges to bypass transfer limits or modify settings.  

---

### 2. Security Requirements  
- **SR-04-01**: The system must authenticate users via secure credentials (e.g., password + MFA) before allowing any transfer operation.  
- **SR-04-02**: All transfer requests must be transmitted over TLS 1.2+ encrypted channels to prevent interception.  
- **SR-04-03**: The system must validate that the transfer amount is positive, numeric, and within defined limits (e.g., daily cap).  
- **SR-04-04**: The system must verify that the sender has sufficient balance before processing the transfer.  
- **SR-04-05**: Every transfer must create an immutable transaction record with timestamp, sender ID, receiver ID, amount, and a cryptographic hash.  
- **SR-04-06**: The system must log all transfer-related events (initiation, success, failure) with user ID, timestamp, and action for auditability.  
- **SR-04-07**: Sensitive data (e.g., account numbers, balances) must be encrypted at rest (AES-256) and in transit.  
- **SR-04-08**: The system must implement rate limiting (e.g., max 10 transfers/minute per user) and anomaly detection to mitigate abuse.  
- **SR-04-09**: The system must enforce access controls ensuring users can only initiate transfers from their own authenticated session.  
- **SR-04-10**: The system must implement velocity checks (e.g., flag transfers > $5,000 or >5 transfers in 10 minutes) and block suspicious activity.  

---

### 3. Abuse Cases  
- **AC-04-01**: **Session Hijacking** – An attacker steals a user’s session token via phishing to initiate a transfer to an attacker-controlled account.  
- **AC-04-02**: **Man-in-the-Middle Attack** – An attacker intercepts a transfer request over unencrypted HTTP and modifies the recipient account details.  
- **AC-04-03**: **Repudiation by User** – A user claims they did not initiate a transfer, disputing the transaction record.  
- **AC-04-04**: **Information Leakage** – An attacker exploits an insecure API endpoint to retrieve other users’ account balances.  
- **AC-04-05**: **Denial of Service** – An attacker sends thousands of transfer requests to overwhelm the system, preventing legitimate transfers.  
- **AC-04-06**: **Unauthorized Transfer** – An attacker exploits an IDOR vulnerability to transfer money from another user’s account.  

---

### 4. Validation Test Cases  
- **TC-04-01** (Positive): A logged-in user with sufficient balance successfully transfers $100 to another user; transaction record is created.  
- **TC-04-02** (Negative): An unauthenticated user attempts to call the transfer API; request is rejected with 401 Unauthorized.  
- **TC-04-03** (Negative): A user attempts to transfer a negative amount (-$50); request is rejected with validation error.  
- **TC-04-04** (Negative): A user attempts to transfer $10,000 with a balance of $500; request is rejected with insufficient funds error.  
- **TC-04-05** (Positive): After a transfer, the transaction record is immutable and includes a cryptographic hash.  
- **TC-04-06** (Negative): An attacker attempts to modify transfer parameters in transit (e.g., via proxy); TLS encryption prevents tampering.  
- **TC-04-07** (Negative): A user exceeds the rate limit (11 transfers/minute); 10th request succeeds, 11th is blocked with 429 Too Many Requests.  
- **TC-04-08** (Negative): A user attempts to transfer from another user’s account via IDOR; request is rejected with 403 Forbidden.  

---

### 5. Sprint Security Backlog Items  
- **SB-04-01**: Implement multi-factor authentication (MFA) for user login.  
- **SB-04-02**: Enforce TLS 1.2+ for all transfer API endpoints.  
- **SB-04-03**: Add server-side input validation for transfer amount (positive, numeric, within limits) and recipient ID.  
- **SB-04-04**: Implement balance verification logic before debit operation.  
- **SB-04-05**: Design and implement immutable transaction records with cryptographic hashing (e.g., SHA-256).  
- **SB-04-06**: Configure audit logging for all transfer events (initiation, success, failure) with user ID and timestamp.  
- **SB-04-07**: Encrypt sensitive data at rest using AES-256 for account balances and personal information.  
- **SB-04-08**: Implement rate limiting (e.g., 10 requests/minute per user) and basic anomaly detection (e.g., flag unusual amounts).  
- **SB-04-09**: Apply session-based access controls to ensure users can only transfer from their own accounts.  
- **SB-04-10**: Add velocity checks to flag or block high-frequency or high-value transfers (e.g., >5 transfers in 10 minutes or >$5,000).


--- US-05: View Transaction History ---

❌ Error: Connection error.