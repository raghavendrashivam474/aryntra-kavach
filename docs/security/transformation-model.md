# Transformation Model

## Decision Tree

                Data
                 |
       +---------+---------+
       |         |         |
     Allow     Transform   Block
                 |
       +---------+---------+
       |         |         |
     Mask     Redact    Pseudonymize
                          |
                       Tokenize

## Transformation Types

| Type | Example | Reversible? | Utility Preserved? |
|---|---|---|---|
| Mask | john@example.com -> [EMAIL] | No | Low |
| Redact | SSN: 123-45-6789 -> SSN: *** | No | None |
| Pseudonymize | John Smith -> Alex Carter | Yes (vault) | High |
| Tokenize | 4111-1111-1111 -> TOK_abc123 | Yes (vault) | Medium |

## Core Design Principle

The least destructive transformation that satisfies the security
policy should be preferred.

### Example 1 — Mask is sufficient

    Input:  "Email me at john@example.com"
    Mask:   "Email me at [EMAIL]"           <- sufficient, low cost
    Pseudo: "Email me at alex@domain.com"   <- overkill for this policy

### Example 2 — Pseudonymize preserves semantics

    Input:  "John Smith is the account manager for Acme Corp"
    Mask:   "[NAME] is the account manager for [ORG]"  <- loses too much
    Pseudo: "Alex Carter is the account manager for Zenith Ltd" <- preserves semantics

## Default Mapping by Tier

| Tier | Default Transformation |
|---|---|
| Tier 0 | None (ALLOW) |
| Tier 1 | None (ALLOW + log) |
| Tier 2 | Pseudonymize or Mask |
| Tier 3 | BLOCK |
