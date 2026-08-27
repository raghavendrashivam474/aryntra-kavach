# MVP API Contract

See docs/architecture/mvp-contract.md for the full specification.

## Upstream Endpoint (Application -> Kavach)

    POST /v1/chat/completions
    Content-Type: application/json
    Authorization: Bearer <KAVACH_TOKEN>

## Ingress Pipeline

1. Parse JSON body.
2. Normalize text and character encodings.
3. Run classification engine against all message contents.
4. Enforce security invariants:
   - Tier 3 detected -> Immediate 403 Forbidden / Policy Violation response.
   - Tier 2 detected -> Apply configured transform (Pseudonymize / Mask).
   - Tier 1 / Tier 0 detected -> Pass-through.
5. Replace sensitive tokens in payload.
6. Store reversal map in local session vault (if pseudonymized).

## Downstream Endpoint (Kavach -> AI Provider)

    POST https://api.openai.com/v1/chat/completions
    Content-Type: application/json
    Authorization: Bearer <PROVIDER_API_KEY>

## Egress Pipeline (Response)

1. Intercept provider response.
2. Check response payload against mapping vault.
3. Re-inject original values if user session is authorized.
4. Return restored completion object to application.
