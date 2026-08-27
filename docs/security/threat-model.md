# Threat Model (Baseline)

This is a living document. Updated as the system evolves.

## Threats

### T1 — Sensitive Data Leakage
**Description:** Detector misses sensitive information; raw data reaches
the external provider.
**Severity:** CRITICAL
**Mitigation:** High-recall detection, fail-closed defaults, evaluation
corpus with adversarial inputs.

### T2 — Mapping Vault Compromise
**Description:** Attacker obtains the fake-to-real mapping, defeating
pseudonymization.
**Severity:** HIGH
**Mitigation:** In-memory storage, encryption at rest (future), access
controls, short TTLs.

### T3 — Logging Leakage
**Description:** The system accidentally logs original sensitive data in
application logs, debug output, or error messages.
**Severity:** HIGH
**Mitigation:** Log sanitization pipeline, security invariant #3.

### T4 — Response Leakage
**Description:** External AI reconstructs or echoes back sensitive
information in its response.
**Severity:** MEDIUM
**Mitigation:** Response inspection, restoration-only mode.

### T5 — Unauthorized Restoration
**Description:** A user or process gains access to mappings they should
not have, re-identifying pseudonymized data.
**Severity:** HIGH
**Mitigation:** Authorization checks, context-bound restoration.

### T6 — Configuration Failure
**Description:** Bad policy causes sensitive data to be allowed through
without transformation.
**Severity:** HIGH
**Mitigation:** Policy validation, default-deny, audit logging.

### T7 — Prompt Manipulation
**Description:** A malicious request attempts to bypass Kavach controls
through encoding, obfuscation, or adversarial prompting.
**Severity:** MEDIUM
**Mitigation:** Input normalization, adversarial test corpus.

### T8 — Provider Compromise
**Description:** External provider receives more information than intended
due to a Kavach bug or misconfiguration.
**Severity:** CRITICAL
**Mitigation:** Defense in depth, security invariants, fail-closed.
