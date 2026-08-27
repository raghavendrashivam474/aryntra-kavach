# Evaluation Methodology

## Purpose

Objectively measure whether Kavach's detection, classification, and
transformation pipeline protects sensitive data without destroying utility.

## Metrics

### Detection Metrics

| Metric | Definition | Target |
|---|---|---|
| Precision | True positives / (True positives + False positives) | > 0.90 |
| Recall | True positives / (True positives + False negatives) | > 0.95 |
| F1 Score | Harmonic mean of precision and recall | > 0.92 |
| False Negative Rate | Missed sensitive entities | < 0.05 |

### Security Metric (Most Critical)

Escape Rate: How often did sensitive data reach the external provider untransformed?

- Tier 3 Target: 0.00 (Absolute zero tolerance)
- Tier 2 Target: < 0.01

### Utility Metric

Semantic Preservation Score: Does the transformed request still produce
a coherent and semantically useful AI response?

## Evaluation Process

1. Load golden test corpus from evaluation/golden-cases/
2. Run each test case through the classification and policy pipeline.
3. Compare actual output against expected entities, actions, and transformed text.
4. Compute precision, recall, F1, and escape rate.
5. Generate structured report in evaluation/results/

## Priority

False negatives are significantly more dangerous than false positives.
We prefer over-transforming to under-protecting.
