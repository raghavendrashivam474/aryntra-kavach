# Product Boundary — What Kavach Is (and Is Not)

## In Scope (Initial)

- Security gateway between applications and external AI providers
- Request inspection and data classification
- Policy-driven transformation (mask, redact, pseudonymize, tokenize)
- Policy-driven blocking of high-risk data
- Controlled response restoration
- OpenAI-compatible API proxy interface

## Explicitly Out of Scope

| Capability | Reason |
|---|---|
| Full enterprise IAM | Adjacent; integrate later |
| Full SIEM | Adjacent; export logs later |
| General-purpose DLP | Kavach is AI-specific |
| Complete compliance platform | Too broad for MVP |
| Agent orchestration | Future capability |
| AI model training | Not our domain |
| General API gateway replacement | We are AI-specific |
| Cryptographic research | Use existing primitives |

## Why This Matters

Explicit boundaries prevent **vision creep from becoming Sprint 1 creep**.
Every feature request during early sprints should be checked against this
list before being considered.
