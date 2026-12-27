---
department_id: cybersecurity
title: "Cybersecurity and Diagnostics"
target_tools: 2000
registered_tools: 55
verified_tools: 55
tags: [department, cybersecurity]
---

# Cybersecurity and Diagnostics (`cybersecurity`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/cybersecurity`

## Taxonomy Subcategories & Families

### Secret Scanning, SBOM & Supply Chain (`static_secrets` — Target: 750)
Families: `secret_scanner`, `sbom_cyclonedx`, `entropy_analyzer`, `lockfile_audit`

### Permissions, Config & Policy Auditing (`policy_config` — Target: 650)
Families: `permission_audit`, `csp_analyzer`, `password_strength`, `tls_cert_inspect`

### Integrity Hashing, Logs & Threat Modeling (`integrity_logs` — Target: 600)
Families: `merkle_manifest`, `log_anomaly_scan`, `stride_checklist`, `file_integrity_verify`

## Implemented Capabilities

- **`cybersecurity.access.least_privilege_diff`** (VERIFIED, `local_free`) — IAM Permission Escalation & Wildcard Diff Auditor: Compare previous and proposed permission lists to flag newly added privileges and wildcard grants.
- **`cybersecurity.audit.log_chain_verify`** (VERIFIED, `local_free`) — Hash-Chained Audit Log Integrity Verifier: Verify sequential prev_hash -> entry_hash SHA-256 cryptographic chaining across JSONL audit log entries.
- **`cybersecurity.auth.totp_generate_verify`** (VERIFIED, `local_free`) — RFC 6238 TOTP Generator & Verifier: Generate and constant-time verify RFC 6238 6-digit TOTP codes from a Base32 shared secret at a Unix timestamp.
- **`cybersecurity.certs.pem_block_inspect`** (VERIFIED, `local_free`) — PEM Certificate / Key Block Inspector: Inspect PEM blocks locally, classify certificate vs public/private key headers, and compute SHA-256 DER fingerprint.
- **`cybersecurity.crypto.hmac_sign_verify`** (VERIFIED, `local_free`) — Detached HMAC-SHA256 Manifest Signer: Compute or verify a detached HMAC-SHA256 authentication tag over arbitrary UTF-8 content.
- **`cybersecurity.crypto.key_material_bias_audit`** (VERIFIED, `local_free`) — Symmetric Key Hex Entropy, Zero-Byte & Bit-Bias Audit: Audit hex-encoded symmetric key material for minimum bit-length (>=128-bit), repeated zero bytes, and Hamming weight bias.
- **`cybersecurity.crypto.pbkdf2_derive_verify`** (VERIFIED, `local_free`) — PBKDF2-HMAC-SHA256 Key Derivation & Constant-Time Verifier: Derive or verify a PBKDF2-HMAC-SHA256 digest cleanly using configurable iteration count and salt.
- **`cybersecurity.headers.cookie_set_parse`** (VERIFIED, `local_free`) — HTTP Set-Cookie Security Attribute Parser: Parse a raw Set-Cookie response header and report Secure, HttpOnly, SameSite attributes and security gaps.
- **`cybersecurity.headers.security_headers_audit`** (VERIFIED, `local_free`) — HTTP Security Response Header Posture Auditor: Audit HTTP response headers for HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, and CSP.
- **`cybersecurity.integrity.chmod_umask_risk_eval`** (VERIFIED, `local_free`) — POSIX File Permission Octal Mode Security Classifier: Audit octal POSIX permission bits (e.g. '0644', '0777', '0600') against asset sensitivity (public vs secret_key).
- **`cybersecurity.integrity.merkle_manifest`** (VERIFIED, `local_free`) — Directory SHA-256 Merkle Integrity Manifest: Compute SHA-256 hashes of all files in a directory and aggregate them into a deterministic Merkle root hash.
- **`cybersecurity.integrity_logs.audit_log_monotonic_ts`** (VERIFIED, `local_free`) — Security Audit Log Chronological Timestamp Monotonicity Verifier: Verify ordered audit log epochs never regress backward in time (anti-tampering clock regression check).
- **`cybersecurity.integrity_logs.failed_login_bruteforce_scan`** (VERIFIED, `local_free`) — Auth Log Sliding-Window Brute-Force IP Detector: Group failed authentication timestamps by source IP and flag IPs exceeding max_attempts inside window_seconds.
- **`cybersecurity.integrity_logs.nginx_access_status_burst_scan`** (VERIFIED, `local_free`) — HTTP Access Log 401/403/404 Auth & Recon Burst Detector: Aggregate HTTP client request statuses to flag IPs exceeding auth/probe failure thresholds.
- **`cybersecurity.integrity_logs.sha256_manifest_drift_verify`** (VERIFIED, `local_free`) — Read-Only Directory vs Expected SHA-256 Integrity Verifier: Verify files on disk under root_path read-only against expected relative-path SHA-256 checksums.
- **`cybersecurity.jwt.claims_exp_audit`** (VERIFIED, `local_free`) — JWT Claims Lifetime & Algorithm Policy Auditor: Audit decoded JWT header algorithm and claims (exp, nbf, iat, iss) against maximum TTL and weak alg='none' rules.
- **`cybersecurity.logs.http_anomaly_scan`** (VERIFIED, `local_free`) — HTTP Access Log Anomaly Scanner: Analyze HTTP access log lines for 4xx/5xx error spikes, path traversal attempts, and top source IPs.
- **`cybersecurity.logs.sudo_cmd_audit`** (VERIFIED, `local_free`) — Shell Execution & Privilege Audit Command Risk Triage: Inspect shell command audit lines for pipe-to-shell downloads, recursive root wipes, or chmod 777 misuse.
- **`cybersecurity.net.dns_spf_dmarc_lint`** (VERIFIED, `local_free`) — Email DNS SPF & DMARC Policy Linter: Audit SPF and DMARC DNS TXT records for strict '-all' / 'p=reject|quarantine' and DNS lookup limit <= 10.
- **`cybersecurity.net.open_ports_risk_score`** (VERIFIED, `local_free`) — Network Listening Port Exposure Risk Scorer: Assess defensive exposure risk of declared listening TCP ports against plaintext/admin port baselines.
- **`cybersecurity.network.cidr_analyze`** (VERIFIED, `local_free`) — IPv4/IPv6 CIDR Subnet Analyzer: Compute network address, broadcast address, netmask, usable host count, and RFC1918 private status for a CIDR block.
- **`cybersecurity.network.ssrf_url_audit`** (VERIFIED, `local_free`) — URL SSRF & Unsafe Scheme Risk Auditor: Inspect outbound URLs for SSRF risks (loopback, link-local 169.254.169.254 metadata IPs, private RFC1918 IPs, non-HTTPS schemes).
- **`cybersecurity.policy.cors_wildcard_cred_check`** (VERIFIED, `local_free`) — CORS Origin Wildcard + Credentials Misconfiguration Checker: Audit HTTP CORS origin allowlists combined with Allow-Credentials for '*' or 'null' origin vulnerabilities.
- **`cybersecurity.policy.csp_audit`** (VERIFIED, `local_free`) — Content-Security-Policy Header Auditor: Audit a Content-Security-Policy header string for unsafe-inline, unsafe-eval, wildcards, and missing directives.
- **`cybersecurity.policy.hsts_header_audit`** (VERIFIED, `local_free`) — HTTP Strict-Transport-Security (HSTS) Policy Auditor: Parse Strict-Transport-Security header for max-age >= 31536000 (1yr), includeSubDomains, and preload readiness.
- **`cybersecurity.policy.password_entropy`** (VERIFIED, `local_free`) — Password Character-Pool Entropy Evaluator: Evaluate password strength using NIST-aligned length, character-pool bits of entropy, and repetition penalties.
- **`cybersecurity.policy.rbac_matrix_audit`** (VERIFIED, `local_free`) — RBAC Role-Permission Matrix Auditor: Audit Role-Based Access Control (RBAC) mappings for wildcard grants, privileged non-admin roles, and unused permissions.
- **`cybersecurity.policy_config.docker_cap_drop_all_lint`** (VERIFIED, `local_free`) — Container Hardening Cap-Drop ALL & Read-Only RootFS Auditor: Audit container runtime specs for privileged mode, allowPrivilegeEscalation, missing cap_drop ALL, or writable root.
- **`cybersecurity.policy_config.iam_wildcard_action_lint`** (VERIFIED, `local_free`) — Cloud IAM Policy Statement Wildcard Privilege Auditor: Audit IAM policy JSON statements for Allow rules combining wildcard '*' Action or Resource privileges.
- **`cybersecurity.policy_config.jwt_alg_none_weak_audit`** (VERIFIED, `local_free`) — JWT Header Algorithm & Asymmetric Key-Confusion Linter: Audit parsed JWT JOSE header dicts rejecting alg='none', HS256 paired with asymmetric hints, or missing kid.
- **`cybersecurity.policy_config.password_policy_nist_check`** (VERIFIED, `local_free`) — NIST SP 800-63B Authentication Password Policy Auditor: Audit password policy config against NIST SP 800-63B (>=8 char min, breach corpus check, rate-limit, no arbitrary rotation).
- **`cybersecurity.policy_config.s3_bucket_public_acl_lint`** (VERIFIED, `local_free`) — Cloud Object Bucket ACL & Public Wildcard Policy Auditor: Audit bucket security metadata for public wildcard '*' principals, public ACLs, or missing encryption.
- **`cybersecurity.policy_config.ssh_config_hardening_lint`** (VERIFIED, `local_free`) — OpenSSH sshd_config Security Directive Hardening Linter: Audit OpenSSH sshd_config directives against CIS hardening rules (PermitRootLogin no, PasswordAuthentication no, X11Forwarding no).
- **`cybersecurity.policy_config.tls_cipher_suite_lint`** (VERIFIED, `local_free`) — TLS Protocol & Cipher Suite Weak-Crypto Deprecation Linter: Audit configured TLS versions & cipher strings rejecting SSLv3, TLSv1.0, TLSv1.1, RC4, 3DES, CBC, and NULL suites.
- **`cybersecurity.privacy.pii_exposure_scan`** (VERIFIED, `local_free`) — Text PII & Structured Identifier Exposure Scanner: Detect potential unmasked email addresses, SSN-shaped numbers, IPv4 addresses, and credit-card-like patterns.
- **`cybersecurity.sbom.license_copyleft_gate`** (VERIFIED, `local_free`) — SBOM Dependency License Compatibility & Copyleft Gate: Audit package SPDX license tags against permissive allowlists and flag strong copyleft or UNKNOWN entries.
- **`cybersecurity.secrets.scan_text`** (VERIFIED, `local_free`) — Static Secret & Credential Scanner: Scan source code or config text for common credential patterns (AWS keys, GitHub PATs, private key headers, OpenAI keys) without exposing raw secrets.
- **`cybersecurity.secrets.shannon_entropy`** (VERIFIED, `local_free`) — Shannon Entropy Secret Heuristic: Compute Shannon entropy (bits/char) of a string to identify high-entropy cryptographic keys or tokens.
- **`cybersecurity.static.sql_concat_sink_scan`** (VERIFIED, `local_free`) — Python AST Unparameterized SQL String-Format execute() Scanner: Detect Python .execute(f'...') / .execute('...' + var) dynamic SQL string formatting patterns via AST.
- **`cybersecurity.static_secrets.aws_access_key_pattern_scan`** (VERIFIED, `local_free`) — Non-Echoing Cloud Access Key Prefix Pattern Detector: Scan text for AWS AKIA/ASIA access key shapes and GitHub ghp_/gho_ prefixes returning redacted line counts only.
- **`cybersecurity.static_secrets.env_file_secret_exposure_lint`** (VERIFIED, `local_free`) — Dotenv (.env) Template Populated Credential Value Auditor: Scan .env or .env.example files for secret-like keys accidentally assigned non-placeholder live values.
- **`cybersecurity.static_secrets.hardcoded_ip_literal_scan`** (VERIFIED, `local_free`) — Source Code Hardcoded IPv4 Literal Scanner: Scan configuration or source text for hardcoded non-loopback IPv4 address literals.
- **`cybersecurity.static_secrets.private_key_pem_header_scan`** (VERIFIED, `local_free`) — Embedded Private Key PEM Header Secret Scanner: Scan text or config files for embedded unencrypted RSA, EC, DSA, PKCS8, or OpenSSH private key PEM headers.
- **`cybersecurity.static_secrets.private_key_pkcs8_pem_verify`** (VERIFIED, `local_free`) — PEM / PKCS#8 Structural Block Delimiter Symmetry Checker: Verify PEM armor header/footer symmetry and base64 body syntax without exposing raw key material.
- **`cybersecurity.static_secrets.subprocess_shell_true_scan`** (VERIFIED, `local_free`) — Python AST subprocess(shell=True) & os.system Sink Auditor: Scan Python AST calls for command-injection patterns subprocess.*(..., shell=True) and os.system().
- **`cybersecurity.static_secrets.weak_hash_call_ast_scan`** (VERIFIED, `local_free`) — Python AST Weak MD5/SHA1 Hash Call Security Linter: Scan Python code via AST for hashlib.md5/sha1 calls missing usedforsecurity=False.
- **`cybersecurity.static_secrets.yaml_unsafe_load_ast_scan`** (VERIFIED, `local_free`) — Python AST Unsafe yaml.load() Deserialization Scanner: Scan Python AST for yaml.load(...) calls lacking SafeLoader or CSafeLoader.
- **`cybersecurity.supplychain.lockfile_hash_audit`** (VERIFIED, `local_free`) — Supply-Chain Lockfile Cryptographic Hash Verifier: Check pip hash-pinned requirements lines for --hash=sha256 entries to enforce reproducible supply-chain installs.
- **`cybersecurity.supplychain.package_json_pin_audit`** (VERIFIED, `local_free`) — npm package.json Unpinned Range & HTTP Registry Auditor: Inspect package.json dependencies dict for wildcards ('*', 'latest') and insecure git+http:// references.
- **`cybersecurity.supplychain.requirements_pin_audit`** (VERIFIED, `local_free`) — Python Requirements Pinning Auditor: Audit requirements.txt lines for unpinned packages, >= floating ranges, and VCS git+ URLs.
- **`cybersecurity.supplychain.sbom_cyclonedx`** (VERIFIED, `local_free`) — CycloneDX 1.5 SBOM Generator: Generate a CycloneDX 1.5 JSON Software Bill of Materials from pinned dependency specifications.
- **`cybersecurity.supplychain.typosquat_score`** (VERIFIED, `local_free`) — Package Name Supply-Chain Typosquatting Detector: Check candidate package names against trusted canonical package names using Damerau-Levenshtein edit distance.
- **`cybersecurity.threat.stride_checklist`** (VERIFIED, `local_free`) — STRIDE Threat Model Generator: Generate actionable STRIDE threat mitigations tailored to component exposure, auth, storage, and code execution traits.
- **`cybersecurity.tls.cipher_policy_audit`** (VERIFIED, `local_free`) — TLS Protocol & Cipher Suite Deprecation Checker: Flag deprecated TLS protocol versions (TLSv1.0/1.1, SSLv3) and weak cipher algorithms (RC4, 3DES, EXPORT, NULL).
- **`cybersecurity.web.sri_hash_generate`** (VERIFIED, `local_free`) — Subresource Integrity (SRI) Digest Generator: Compute W3C Subresource Integrity (sha256/sha384/sha512) attribute strings for static JS/CSS assets.
