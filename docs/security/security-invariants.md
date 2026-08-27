# Kavach Security Invariants (Never Rules)

These are stronger than ordinary requirements. Violating any of them is
a security incident, not a bug.

## The Invariants

### INV-1: No Raw Leakage
Kavach must NEVER send the original sensitive value to an external
provider when policy requires transformation.

### INV-2: No Unnecessary Plaintext Storage
Kavach must NEVER store plaintext mappings beyond what is strictly
required for active session restoration.

### INV-3: No Raw Logging
Kavach must NEVER log raw sensitive payloads by default. All log
output must pass through a sanitization filter.

### INV-4: No Unauthorized Restoration
Kavach must NEVER restore pseudonymized data to its original form
without proper authorization and context.

### INV-5: No False Security Claims
Kavach must NEVER claim that data is protected merely because
detection succeeded. Detection does not equal Protection.

### INV-6: No Silent Fail-Open
Kavach must NEVER silently fail open when a security-critical
component fails.

    PII detector unavailable
            |
         ERROR
            |
          BLOCK

NOT:

    PII detector unavailable
            |
       shrug
            |
       Send request

## Enforcement

Every pull request that touches the request pipeline must be reviewed
against these invariants. Automated tests should encode each invariant
as a failing test case.
