# Trust Boundaries

## The Fundamental Model

    +------------ ORGANIZATION (Trusted) ------------+
    |                                                |
    |  Application                                   |
    |       |                                        |
    |       v                                        |
    |     Kavach Gateway                             |
    |       |                                        |
    |       |  <-- TRUST BOUNDARY -->                |
    +-------+----------------------------------------+
            |
            |  sanitized request (Tier 2 transformed,
            |  Tier 3 blocked)
            v
    +------------------------------------------------+
    |  External AI Provider (Untrusted)              |
    |                                                |
    |  OpenAI / Anthropic / Gemini / etc.            |
    +------------------------------------------------+

## The Crucial Invariant

The mapping between original sensitive data and its transformed
representation must NEVER cross the external trust boundary.

This means:
- The mapping vault lives inside the organization.
- Pseudonymized values are sent out; originals stay in.
- Restoration happens inside the trust boundary on the response path.

## Trust Zones

| Zone | Trust Level | Contains |
|---|---|---|
| Application | High | Original user data, business logic |
| Kavach Gateway | High | Detection, classification, mapping vault |
| Network (outbound) | Low | Sanitized requests only |
| External AI | None | Transformed data only |
| Network (inbound) | Low | AI responses (may contain pseudonyms) |
| Kavach (response) | High | Restoration, re-injection of originals |

## Data Flow

### Request Path
    App -> [Original Data] -> Kavach -> [Sanitized Data] -> External AI

### Response Path
    External AI -> [Sanitized Response] -> Kavach -> [Restored Data] -> App
