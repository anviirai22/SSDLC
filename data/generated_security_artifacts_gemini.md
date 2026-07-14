This analysis provides a structured threat model for the given user stories, translating potential security weaknesses into actionable requirements, abuse cases, validation tests, and development backlog items, with a focus on where static analysis tools like SonarQube can contribute.

---

### Secure SDLC Analysis: Wallet Application User Stories

This section presents a STRIDE threat modeling analysis for the provided Agile user stories. Each user story is examined for potential threats, leading to a set of security requirements, abuse cases, validation test cases, sprint backlog items, and applicable SonarQube SAST validation points.

---

### **US-01: User Registration**

*   **Story:** As a new customer, I want to register using my name, email, and password so that I can create a wallet account.
*   **Acceptance Criteria:**
    *   The email address must be unique.
    *   The password must not be stored in plaintext.
    *   The system must validate required fields.

---

1.  **STRIDE Threats:**
    *   **S - Spoofing:** An attacker could attempt to register using a stolen identity or compromise the origin of the registration request (CSRF).
    *   **T - Tampering:** An attacker could modify registration data (e.g., inject malicious scripts into name/email, bypass client-side validation, or tamper with password hashing parameters if backend access is gained).
    *   **R - Repudiation:** A user could deny having registered an account if no proper audit trail is kept.
    *   **I - Information Disclosure:** Error messages could reveal existing email addresses (username enumeration) or internal system details. Passwords stored insecurely could be exposed upon data breach.
    *   **D - Denial of Service:** An attacker could flood the registration endpoint to exhaust server resources or fill the database with junk accounts, preventing legitimate registrations.
    *   **E - Elevation of Privilege:** An attacker could potentially inject malicious data that later leads to privilege escalation (e.g., XSS in name field affecting an admin viewing user details).

2.  **Security Requirements:**
    *   **SR-01.01:** The system SHALL securely hash and salt user passwords using a robust, industry-standard algorithm (e.g., Argon2, bcrypt, scrypt) before storage.
    *   **SR-01.02:** The system SHALL enforce strong password policies (e.g., minimum length, complexity) at registration.
    *   **SR-01.03:** The system SHALL perform comprehensive server-side input validation and sanitization for all registration fields (name, email, password) to prevent injection attacks (e.g., XSS, SQL Injection).
    *   **SR-01.04:** The system SHALL implement anti-automation and rate-limiting mechanisms on the registration endpoint.
    *   **SR-01.05:** The system SHALL ensure registration error messages are generic and do not disclose information about the existence of email addresses or internal system details.
    *   **SR-01.06:** The system SHALL protect the registration process against Cross-Site Request Forgery (CSRF) attacks.
    *   **SR-01.07:** The system SHALL maintain an audit log for all successful and failed registration attempts, including relevant timestamps and IP addresses.

3.  **Abuse Cases:**
    *   **AC-01.01 (Weak Password Exploitation):** An attacker registers with a common or easily guessable password, increasing the risk of account compromise.
    *   **AC-01.02 (Injection Attack):** An attacker submits registration data containing XSS payloads in the name field, which could execute when an administrator views user details. Or SQL injection in email/password fields.
    *   **AC-01.03 (Account Enumeration):** An attacker attempts to register with various email addresses, observing error messages to determine which emails are already associated with accounts.
    *   **AC-01.04 (Denial of Service - Resource Exhaustion):** An attacker uses automated scripts to flood the registration endpoint, consuming server resources or filling the database with dummy accounts.
    *   **AC-01.05 (CSRF Registration):** An attacker tricks a user into inadvertently submitting a registration request on a malicious site, creating an unwanted account.

4.  **Validation Test Cases:**
    *   **TC-01.01:** Verify that registering with an email address already in the system yields a generic error message, not indicating email existence.
    *   **TC-01.02:** Inspect the database to confirm that stored passwords are cryptographically hashed and salted, not in plaintext.
    *   **TC-01.03:** Test registration attempts with empty, missing, and maliciously crafted inputs (e.g., XSS payloads, SQL injection strings); verify server-side validation rejects these requests.
    *   **TC-01.04:** Submit multiple registration requests rapidly from the same IP; verify rate-limiting or CAPTCHA mechanisms activate.
    *   **TC-01.05:** Attempt to submit a registration request without a valid CSRF token; verify the request is rejected.
    *   **TC-01.06:** Verify that audit logs contain records of both successful and failed registration attempts with sufficient detail.

5.  **Sprint Security Backlog Items:**
    *   **SB-01.01:** Implement server-side input validation and sanitization for all user registration fields (name, email, password).
    *   **SB-01.02:** Integrate and configure a strong password hashing library (e.g., bcrypt) with automatic salting for password storage.
    *   **SB-01.03:** Configure and enable rate limiting and anti-bot measures (e.g., CAPTCHA) on the `/register` endpoint.
    *   **SB-01.04:** Implement CSRF protection (e.g., anti-CSRF tokens) for the registration form.
    *   **SB-01.05:** Refactor registration error messages to be generic and non-informative.
    *   **SB-01.06:** Add comprehensive logging for all registration attempts, including success/failure, IP address, and timestamp.
    *   **SB-01.07:** Define and enforce strong password policies during registration.

6.  **Where SonarQube SAST Can Help Validate:**
    *   **SR-01.01 (Secure Password Hashing):** Detects insecure hashing algorithms (e.g., MD5, SHA-1 for passwords), absence of salting, or plaintext password storage.
    *   **SR-01.03 (Input Validation/Sanitization):** Identifies potential Injection Flaws (SQL Injection, XSS) by detecting unsanitized user input passed to database queries, HTML outputs, or OS commands.
    *   **SR-01.06 (CSRF Protection):** Can detect missing CSRF token validation if framework-specific rules are configured.
    *   **General:** Flags hardcoded secrets, insecure random number generation (if used for account creation), and improper error handling potentially revealing system details.

---

### **US-02: User Login**

*   **Story:** As a registered customer, I want to log in using my email and password so that I can access my wallet.
*   **Acceptance Criteria:**
    *   Only valid credentials should allow login.
    *   Failed login messages must not reveal whether the email exists.
    *   The system must create a secure session after login.

---

1.  **STRIDE Threats:**
    *   **S - Spoofing:** An attacker could attempt to impersonate a legitimate user by guessing credentials (brute force) or hijacking their session.
    *   **T - Tampering:** An attacker could tamper with login request parameters or session cookies to gain unauthorized access or elevate privileges (session hijacking, session fixation).
    *   **R - Repudiation:** A user could deny having logged in if robust audit trails are not maintained.
    *   **I - Information Disclosure:** Failed login messages could reveal whether an email exists in the system (username enumeration). Session tokens might be exposed if not handled securely (e.g., over HTTP, missing cookie flags).
    *   **D - Denial of Service:** An attacker could flood the login endpoint with brute-force or credential-stuffing attempts, leading to account lockouts for legitimate users or resource exhaustion.
    *   **E - Elevation of Privilege:** A flawed login process could allow an attacker to bypass authentication, gaining access as another user, potentially an administrator. Session fixation could lead to an attacker controlling a legitimate user's session.

2.  **Security Requirements:**
    *   **SR-02.01:** The system SHALL securely verify user credentials against stored hashed passwords.
    *   **SR-02.02:** The system SHALL implement rate-limiting and account lockout mechanisms to prevent brute-force and credential stuffing attacks.
    *   **SR-02.03:** The system SHALL provide generic error messages for failed login attempts to prevent username enumeration.
    *   **SR-02.04:** The system SHALL generate a new, cryptographically strong session identifier upon successful login and invalidate any pre-existing or old session IDs (to prevent session fixation).
    *   **SR-02.05:** Session cookies SHALL be configured with appropriate security flags (HttpOnly, Secure, SameSite=Lax/Strict).
    *   **SR-02.06:** All communication with the login endpoint and subsequent authenticated sessions SHALL use HTTPS.
    *   **SR-02.07:** The system SHALL log all successful and failed login attempts, including IP address, user agent, and timestamp, for auditing and anomaly detection.

3.  **Abuse Cases:**
    *   **AC-02.01 (Brute-force/Credential Stuffing):** An attacker uses automated tools to guess passwords or tries known breached credentials against user accounts.
    *   **AC-02.02 (Username Enumeration):** An attacker submits login attempts with different emails and observes distinct error responses (e.g., "User not found" vs. "Incorrect password") to identify valid user accounts.
    *   **AC-02.03 (Session Hijacking):** An attacker intercepts a user's session token (e.g., via Man-in-the-Middle if HTTPS is not enforced) and uses it to impersonate the user.
    *   **AC-02.04 (Session Fixation):** An attacker provides a user with a pre-determined session ID, and if the user logs in with this ID, the attacker then uses it to access the authenticated session.
    *   **AC-02.05 (Login Bypass):** An attacker exploits a vulnerability (e.g., SQL Injection in login fields, logic flaw) to gain access without valid credentials.

4.  **Validation Test Cases:**
    *   **TC-02.01:** Attempt login with valid credentials; verify successful login and a new secure session token is issued with correct flags.
    *   **TC-02.02:** Attempt login with an invalid email and a valid email with an incorrect password; verify both attempts return the same generic error message.
    *   **TC-02.03:** Perform multiple failed login attempts for a single account; verify account lockout or temporary IP blocking activates after a defined threshold.
    *   **TC-02.04:** Verify that session cookies are marked with `HttpOnly`, `Secure`, and `SameSite` attributes.
    *   **TC-02.05:** Test if the session ID changes after a successful login (to prevent session fixation).
    *   **TC-02.06:** Attempt to log in via HTTP instead of HTTPS; verify rejection or automatic redirection to HTTPS.
    *   **TC-02.07:** Verify that audit logs accurately record all successful and failed login attempts with necessary details.

5.  **Sprint Security Backlog Items:**
    *   **SB-02.01:** Implement server-side rate limiting and account lockout logic for the login endpoint.
    *   **SB-02.02:** Refactor login error messages to be generic and consistent, preventing username enumeration.
    *   **SB-02.03:** Implement secure session management: regenerate session ID on login, configure `HttpOnly`, `Secure`, and `SameSite` attributes for session cookies.
    *   **SB-02.04:** Ensure all authentication-related endpoints strictly enforce HTTPS.
    *   **SB-02.05:** Implement comprehensive logging for successful and failed login attempts, including IP, timestamp, and user ID (if successful).
    *   **SB-02.06:** Conduct a security review of the authentication logic to prevent bypass vulnerabilities.
    *   **SB-02.07:** Add server-side input validation for email and password fields on login.

6.  **Where SonarQube SAST Can Help Validate:**
    *   **SR-02.01 (Secure Verification):** Detects insecure password comparison functions or direct comparison of user input with hashed passwords without proper hashing/salting during verification.
    *   **SR-02.03 (Generic Error Messages):** Can flag specific string literals in error messages if custom rules are defined, or identify improper exception handling.
    *   **SR-02.05 (Session Cookie Flags):** Detects if `HttpOnly`, `Secure`, or `SameSite` flags are missing when setting cookies.
    *   **General:** Flags SQL Injection vulnerabilities in authentication queries, hardcoded secrets, cryptographic weaknesses in session ID generation, and insecure redirects.

---

### **US-03: View Balance**

*   **Story:** As a logged-in customer, I want to view my wallet balance so that I can know how much money I have.
*   **Acceptance Criteria:**
    *   The user must be authenticated.
    *   The user must only see their own balance.
    *   Unauthorized balance access must be rejected.

---

1.  **STRIDE Threats:**
    *   **S - Spoofing:** An attacker could spoof a legitimate user's session to view their balance.
    *   **T - Tampering:** An attacker could tamper with request parameters (e.g., `user_id`, `account_id`) to view another user's balance (Broken Access Control/IDOR).
    *   **R - Repudiation:** Less critical for a viewing action.
    *   **I - Information Disclosure:** An attacker could view another user's balance due to insufficient authorization checks (IDOR). Error messages could expose sensitive system details.
    *   **D - Denial of Service:** An attacker could flood the balance viewing endpoint to exhaust server resources.
    *   **E - Elevation of Privilege:** An attacker might exploit an authorization flaw to view balances of other users or even administrative financial data.

2.  **Security Requirements:**
    *   **SR-03.01:** The system SHALL enforce strict authentication for accessing the balance viewing endpoint.
    *   **SR-03.02:** The system SHALL enforce robust authorization checks to ensure a user can only view their own wallet balance and not that of other users (prevent Insecure Direct Object References - IDOR).
    *   **SR-03.03:** The system SHALL validate all input parameters for the balance viewing request on the server-side to prevent malicious input.
    *   **SR-03.04:** The system SHALL sanitize and properly encode any balance data and associated display text before rendering to prevent XSS.
    *   **SR-03.05:** All communication for viewing balance SHALL use HTTPS.
    *   **SR-03.06:** The system SHALL log all attempts to access balances, particularly failed unauthorized attempts.

3.  **Abuse Cases:**
    *   **AC-03.01 (IDOR/Broken Access Control):** An attacker, authenticated as User A, modifies a `walletId` or `userId` parameter in the API request or URL to retrieve User B's balance.
    *   **AC-03.02 (Bypassing Authentication):** An unauthenticated attacker attempts to directly access the balance viewing endpoint.
    *   **AC-03.03 (Information Disclosure in Error Messages):** An attacker sends malformed requests, causing the system to return verbose error messages containing sensitive system or database information.
    *   **AC-03.04 (XSS via Displayed Data):** (If associated meta-data is displayed) An attacker injects malicious scripts into their own user profile data (e.g., name) during registration, which then executes when viewed alongside the balance.

4.  **Validation Test Cases:**
    *   **TC-03.01:** Log in as User A, then attempt to access User B's balance by manipulating request parameters (e.g., changing IDs in URL, JSON body, or cookies); verify access is denied with a generic error.
    *   **TC-03.02:** Attempt to access the balance viewing endpoint without being authenticated; verify redirection to login or explicit access denied.
    *   **TC-03.03:** Verify that the balance displayed for User A is indeed User A's correct balance and no other user's data is visible.
    *   **TC-03.04:** Check network traffic to ensure balance data is transmitted exclusively over HTTPS.
    *   **TC-03.05:** Verify that any errors during balance retrieval (e.g., invalid parameters) result in generic error messages, not system internals.
    *   **TC-03.06:** Verify that audit logs record unauthorized attempts to view balances, including source IP and attempted ID.

5.  **Sprint Security Backlog Items:**
    *   **SB-03.01:** Implement server-side authorization checks on the `/balance` endpoint to ensure only the authenticated owner can view their balance.
    *   **SB-03.02:** Ensure all API endpoints related to financial data (e.g., balance) enforce user authentication.
    *   **SB-03.03:** Add logging for unauthorized access attempts to the balance endpoint.
    *   **SB-03.04:** Review and ensure all data displayed on the balance page is properly escaped/encoded to prevent XSS.
    *   **SB-03.05:** Define and implement proper error handling for balance-related queries to prevent information leakage.

6.  **Where SonarQube SAST Can Help Validate:**
    *   **SR-03.02 (Authorization/IDOR):** Can detect potential IDOR if user-supplied IDs are used in database queries without being validated against the authenticated user's context (e.g., checking ownership).
    *   **SR-03.03 (Input Validation):** Detects potential SQL Injection vulnerabilities if user-supplied parameters are used in database queries without sanitization.
    *   **SR-03.04 (XSS):** Identifies potential Cross-Site Scripting vulnerabilities by flagging unsanitized data being rendered into HTML outputs.
    *   **SR-03.05 (HTTPS):** Can detect insecure communication protocols (e.g., `http://` calls instead of `https://`).

---

### **US-04: Transfer Money**

*   **Story:** As a logged-in customer, I want to transfer money to another customer so that I can make payments.
*   **Acceptance Criteria:**
    *   The user must be authenticated.
    *   The transfer amount must be positive.
    *   The sender must have sufficient balance.
    *   Every transfer must create a transaction record.

---

1.  **STRIDE Threats:**
    *   **S - Spoofing:** An attacker could spoof a legitimate user's session to initiate unauthorized transfers (session hijacking) or spoof the transfer request's origin (CSRF).
    *   **T - Tampering:** An attacker could tamper with transfer parameters (e.g., change amount to negative, modify recipient ID, bypass balance checks via race conditions, replay requests).
    *   **R - Repudiation:** A user could deny having initiated a transfer if strong authentication, non-repudiation mechanisms, or an immutable audit trail are missing.
    *   **I - Information Disclosure:** Error messages could reveal sensitive system or user data. Transaction records could inadvertently leak private data.
    *   **D - Denial of Service:** An attacker could flood the transfer endpoint, exhausting resources, causing account lockouts, or preventing legitimate transfers.
    *   **E - Elevation of Privilege:** An attacker could exploit a logic flaw to transfer money from another user's account without authorization, or bypass authentication to perform transfers.

2.  **Security Requirements:**
    *   **SR-04.01:** The system SHALL enforce strict authentication and authorization for all transfer requests, ensuring the authenticated user is the legitimate sender.
    *   **SR-04.02:** The system SHALL implement robust server-side validation for all transfer parameters: amount (positive, non-zero, within limits), recipient ID (valid and existing).
    *   **SR-04.03:** The system SHALL implement safeguards against race conditions during balance deduction and crediting by using atomic transactions.
    *   **SR-04.04:** The system SHALL protect the transfer process against Cross-Site Request Forgery (CSRF) attacks.
    *   **SR-04.05:** All financial transactions, including transfers, SHALL be recorded with an immutable and detailed audit trail for non-repudiation.
    *   **SR-04.06:** The system SHALL provide generic error messages for failed transfers to avoid information disclosure.
    *   **SR-04.07:** All communication with the transfer endpoint SHALL use HTTPS.
    *   **SR-04.08:** The system SHALL implement idempotency for transfer requests to prevent duplicate transactions if a request is replayed.

3.  **Abuse Cases:**
    *   **AC-04.01 (Race Condition/Insufficient Funds Bypass):** An attacker initiates multiple transfers exceeding their balance concurrently, exploiting a race condition in the balance check and deduction to transfer more money than they possess.
    *   **AC-04.02 (Negative/Zero Amount Transfer):** An attacker attempts to transfer a negative or zero amount, hoping to credit their own account or cause unexpected system behavior.
    *   **AC-04.03 (IDOR - Transfer from Other Account):** An attacker, authenticated as User A, manipulates the sender's account ID in the request to transfer money from User B's account.
    *   **AC-04.04 (CSRF Transfer):** An attacker tricks a logged-in user into clicking a malicious link that submits an unauthorized money transfer request to an attacker-controlled account.
    *   **AC-04.05 (Replay Attack):** An attacker captures a legitimate transfer request and replays it multiple times, causing duplicate transactions.
    *   **AC-04.06 (Parameter Tampering):** An attacker modifies the recipient ID or transfer amount after client-side validation but before server-side processing.

4.  **Validation Test Cases:**
    *   **TC-04.01:** Logged in as User A, attempt to transfer money:
        *   With a positive amount less than A's balance; verify success, correct balance update, and transaction record.
        *   With an amount greater than A's balance; verify rejection with a generic "Insufficient Funds" error.
        *   With a negative or zero amount; verify rejection.
    *   **TC-04.02:** Perform concurrent transfer requests from the same user close to their balance limit; verify race conditions are prevented and the final balance is correct.
    *   **TC-04.03:** Attempt to transfer money from an unauthenticated session; verify rejection.
    *   **TC-04.04:** Attempt to modify the sender's account ID in the transfer request to transfer from another user's account; verify rejection.
    *   **TC-04.05:** Attempt to submit a transfer request without a valid CSRF token; verify rejection.
    *   **TC-04.06:** Verify that successful and failed transfer attempts are logged with sufficient detail for auditing and non-repudiation.
    *   **TC-04.07:** Capture a legitimate transfer request and attempt to replay it; verify duplicate transfers are prevented (idempotency).
    *   **TC-04.08:** Verify the application correctly handles large numerical values for transfer amounts without overflow errors.

5.  **Sprint Security Backlog Items:**
    *   **SB-04.01:** Implement robust server-side validation for transfer amount (positive, non-zero, numerical, within configurable limits) and recipient ID.
    *   **SB-04.02:** Develop and implement transactional logic (e.g., database transactions) to ensure atomicity of balance checks and deductions, preventing race conditions.
    *   **SB-04.03:** Implement CSRF protection for the money transfer endpoint.
    *   **SB-04.04:** Enhance logging for all transfer requests (success/failure, sender, recipient, amount, timestamp, IP) to support non-repudiation.
    *   **SB-04.05:** Implement an idempotency key mechanism for transfer requests to prevent replay attacks.
    *   **SB-04.06:** Strengthen authorization checks to explicitly confirm the authenticated user is the legitimate sender for the specified account.
    *   **SB-04.07:** Review numeric handling in transfer logic to prevent overflow/underflow issues.

6.  **Where SonarQube SAST Can Help Validate:**
    *   **SR-04.02 (Input Validation):** Detects potential SQL Injection if transfer parameters are used unsafely in database queries.
    *   **SR-04.03 (Race Conditions):** Can identify potential concurrency issues if shared mutable state (like user balances) is accessed without proper synchronization mechanisms (though direct financial logic race conditions are complex for SAST).
    *   **SR-04.04 (CSRF Protection):** Detects missing CSRF token validation.
    *   **SR-04.07 (HTTPS):** Flags insecure communication protocols (e.g., `http://` calls for sensitive operations).
    *   **General:** Detects integer overflows/underflows in financial calculations, insecure random number generation (if used for transaction IDs), and improper error handling.

---

### **US-05: View Transaction History**

*   **Story:** As a logged-in customer, I want to view my transaction history so that I can track my wallet activity.
*   **Acceptance Criteria:**
    *   The user must be authenticated.
    *   The user must only see their own transactions.
    *   Transaction details must not expose another user's private data.

---

1.  **STRIDE Threats:**
    *   **S - Spoofing:** An attacker could spoof a legitimate user's session to view their transaction history.
    *   **T - Tampering:** An attacker could tamper with request parameters (e.g., `user_id`, `transaction_id`, filter criteria) to view another user's transaction history or details (IDOR).
    *   **R - Repudiation:** Less critical for a viewing action.
    *   **I - Information Disclosure:** An attacker could view another user's transaction history or details due to insufficient authorization checks (IDOR). Transaction details might inadvertently expose private data of other users (e.g., unmasked recipient names/emails). Error messages could leak internal system details.
    *   **D - Denial of Service:** An attacker could make overly broad or complex queries to exhaust server resources or database capacity.
    *   **E - Elevation of Privilege:** An attacker might exploit a vulnerability (e.g., SQL injection in search parameters) to gain access to all transaction records, including those of administrators or other users.

2.  **Security Requirements:**
    *   **SR-05.01:** The system SHALL enforce strict authentication for accessing transaction history.
    *   **SR-05.02:** The system SHALL enforce robust authorization checks to ensure a user can only view their own transaction history and details (prevent IDOR).
    *   **SR-05.03:** The system SHALL implement server-side validation and sanitization for all input parameters (e.g., date ranges, filters, sort order, pagination).
    *   **SR-05.04:** Transaction details displayed to the user SHALL be carefully curated to only show information relevant to the user and SHALL NOT expose private data of other users (e.g., mask sensitive recipient information).
    *   **SR-05.05:** The system SHALL sanitize and properly encode all transaction data before display to prevent XSS.
    *   **SR-05.06:** All communication for viewing transaction history SHALL use HTTPS.
    *   **SR-05.07:** The system SHALL log unauthorized attempts to access transaction history.
    *   **SR-05.08:** The system SHALL implement pagination and query limits (e.g., maximum results, default date range) to prevent resource exhaustion from overly broad queries.

3.  **Abuse Cases:**
    *   **AC-05.01 (IDOR/Broken Access Control):** An attacker, authenticated as User A, modifies a `userId` or `transactionId` parameter in the API request or URL to view User B's transaction history or specific transaction details.
    *   **AC-05.02 (SQL Injection in Filters):** An attacker injects malicious SQL into search/filter fields (e.g., date range, recipient name) to bypass authorization or extract arbitrary data from the database.
    *   **AC-05.03 (XSS via Transaction Details):** An attacker injects scripts into transaction notes or recipient names (during money transfer) which then execute in the browser of users viewing the history.
    *   **AC-05.04 (Information Disclosure in Error Messages):** An attacker sends malformed requests to trigger detailed error messages revealing database structure or internal application logic.
    *   **AC-05.05 (Denial of Service - Resource Exhaustion):** An attacker crafts an overly complex or unfiltered query (e.g., requesting all transactions from the beginning of time without limits) to overload the database or application server.

4.  **Validation Test Cases:**
    *   **TC-05.01:** Logged in as User A, attempt to view User B's transaction history by manipulating request parameters; verify access is denied with a generic error.
    *   **TC-05.02:** Attempt to access the transaction history endpoint without being authenticated; verify redirection to login or explicit access denied.
    *   **TC-05.03:** Verify that the transaction history displayed for User A only includes transactions where User A is a participant and does not show sensitive details of other users not directly involved (e.g., mask recipient email).
    *   **TC-05.04:** Submit search queries with common SQL injection payloads into filter fields; verify rejection or proper sanitization.
    *   **TC-05.05:** Verify that all transaction data (e.g., notes, recipient names) displayed on the page is properly sanitized and HTML-encoded to prevent XSS.
    *   **TC-05.06:** Check network traffic to ensure transaction history data is transmitted exclusively over HTTPS.
    *   **TC-05.07:** Test pagination and verify that only the requested number of transactions per page are returned, and subsequent pages load correctly without exposing additional data.
    *   **TC-05.08:** Verify that audit logs record unauthorized attempts to view transaction history.

5.  **Sprint Security Backlog Items:**
    *   **SB-05.01:** Implement robust server-side authorization checks on the `/transactions` endpoint to ensure users only access their own history.
    *   **SB-05.02:** Ensure all API endpoints related to transaction history enforce user authentication.
    *   **SB-05.03:** Implement server-side input validation and sanitization for all transaction history filter/search/pagination parameters.
    *   **SB-05.04:** Review and refine the data returned for transaction history to ensure no unintended disclosure of other users' private data (e.g., implement data masking for non-participating parties).
    *   **SB-05.05:** Ensure all transaction details displayed are properly escaped/encoded to prevent XSS.
    *   **SB-05.06:** Add comprehensive logging for unauthorized access attempts to the transaction history endpoint.
    *   **SB-05.07:** Implement pagination and default query limits for transaction history queries to prevent large data fetches and manage resource usage.

6.  **Where SonarQube SAST Can Help Validate:**
    *   **SR-05.02 (Authorization/IDOR):** Can detect potential IDOR if user-supplied IDs are used in database queries without validation against the authenticated user's context.
    *   **SR-05.03 (Input Validation/Sanitization):** Identifies potential SQL Injection vulnerabilities if filter parameters are used unsafely in database queries.
    *   **SR-05.05 (XSS):** Flags potential Cross-Site Scripting vulnerabilities by detecting unsanitized data being rendered into HTML.
    *   **SR-05.06 (HTTPS):** Can detect insecure communication protocols (e.g., `http://` calls).
    *   **General:** Flags improper error handling that might reveal sensitive information, and insecure pagination/query construction that could lead to data leakage.