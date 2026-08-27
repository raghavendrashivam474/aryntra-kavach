# Sprint 1 — Data Classification Engine

**Status:** Ready to Start
**Depends on:** Sprint 0

## Objective

Given arbitrary input, reliably identify sensitive entities and classify
them according to Kavach taxonomy.

## Scope

### In Scope
- Text input parsing
- Entity detection (regex + NLP hybrid)
- Entity classification against 4-tier taxonomy
- Confidence scoring
- Automated evaluation runner against golden corpus

### Out of Scope
- HTTP proxy
- Transformation engine
- Mapping vault
- Response handling
- Multi-provider support

## Target Metrics

| Metric | Target |
|---|---|
| Tier 3 Recall | > 0.99 |
| Tier 2 Recall | > 0.95 |
| Tier 2 Precision | > 0.85 |
| Escape Rate (Tier 3) | 0.00 |

## Definition of Done

All golden test cases pass through the classification runner and produce
measurable metrics meeting or exceeding targets above.
