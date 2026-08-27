# Kavach Roadmap

## Sprint 0 — Foundation (Current)
- Product boundary frozen
- Data taxonomy defined
- Threat model established
- Security invariants documented
- Evaluation framework created
- Golden test corpus assembled
- MVP contract defined
- Sprint 1 scoped

## Sprint 1 — Data Classification Engine
- Reliable entity detection on arbitrary input
- Classification against Kavach taxonomy
- Evaluation against golden corpus
- Target: measurable precision/recall on Tiers 2-3

## Sprint 2 — Transformation Engine
- Mask, redact, pseudonymize, tokenize
- Policy-driven transformation selection
- Least-destructive-transformation principle
- Mapping vault (in-memory, local)

## Sprint 3 — Minimal Proxy
- OpenAI-compatible HTTP proxy
- Request pipeline: detect -> classify -> transform -> forward
- Response pipeline: receive -> restore -> return
- Fail-closed error handling

## Sprint 4+ — Hardening and Validation
- Multi-provider support
- Persistent mapping vault
- Logging and audit trail
- Customer validation loops
