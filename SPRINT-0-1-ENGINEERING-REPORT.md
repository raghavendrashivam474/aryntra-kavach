\---



\# Aryntra Kavach — Sprint 0 \& Sprint 1 Engineering Report



\*\*Project:\*\* Aryntra Kavach (AI Security Gateway)

\*\*Repository:\*\* github.com/raghavendrashivam474/aryntra-kavach

\*\*Date:\*\* 2025

\*\*Status:\*\* Sprint 1 Complete — All Acceptance Criteria Met



\---



\## 1. Executive Summary



Aryntra Kavach is a security gateway designed to sit between an organization's applications and external AI systems (OpenAI, Anthropic, Gemini, etc.), inspecting and controlling sensitive data before it crosses the trust boundary.



Over two sprints, we established the complete product foundation (Sprint 0) and built a production-grade data classification engine (Sprint 1) that achieves \*\*100% accuracy across 22 golden test cases\*\* with \*\*zero critical data escapes\*\*.



The classification engine detects 18 entity types across a 4-tier sensitivity taxonomy, handles adversarial evasion techniques (homoglyph attacks, adversarial spacing, multi-line secret splitting, nested JSON payloads), and enforces fail-closed security policies by default.



\---



\## 2. Sprint 0 — Foundation, Threat Model \& Product Definition



\### 2.1 Objective



Turn the broad Kavach vision into a precise, testable product hypothesis and an engineering foundation that future sprints can build on without repeatedly redefining the problem.



\### 2.2 Deliverables



\*\*Product Definition:\*\*

\- One-paragraph product definition frozen and documented.

\- Explicit in-scope and out-of-scope boundaries established to prevent vision creep. Out-of-scope items include full enterprise IAM, SIEM, general-purpose DLP, compliance platforms, agent orchestration, and AI model training.

\- Core problem formalized: the tension between AI adoption and data exposure.

\- Product hypothesis documented with 8 open validation questions for future customer discovery.



\*\*Data Taxonomy (4 Tiers):\*\*

\- \*\*Tier 0 — Public:\*\* URLs, public documentation, open datasets. Default action: ALLOW.

\- \*\*Tier 1 — Internal:\*\* Project names, internal org names, non-public business information. Default action: ALLOW with logging.

\- \*\*Tier 2 — Sensitive:\*\* Personal names, emails, phone numbers, addresses, financial data, customer information, internal identifiers. Default action: TRANSFORM.

\- \*\*Tier 3 — Critical:\*\* SSNs, credit cards, API keys, passwords, private keys, bank accounts, medical IDs, government identifiers. Default action: BLOCK.



\*\*Transformation Model:\*\*

\- Defined four transformation types: Mask, Redact, Pseudonymize, Tokenize.

\- Established the core design principle: "The least destructive transformation that satisfies the security policy should be preferred."

\- Mapped default transformations to each taxonomy tier.



\*\*Trust Boundaries:\*\*

\- Modeled the organization-to-external-provider trust boundary.

\- Established the crucial invariant: the mapping between original sensitive data and its transformed representation must never cross the external trust boundary.

\- Defined six trust zones with explicit trust levels.



\*\*Threat Model (8 Threat Vectors):\*\*

\- T1: Sensitive data leakage (CRITICAL)

\- T2: Mapping vault compromise (HIGH)

\- T3: Logging leakage (HIGH)

\- T4: Response leakage (MEDIUM)

\- T5: Unauthorized restoration (HIGH)

\- T6: Configuration failure (HIGH)

\- T7: Prompt manipulation (MEDIUM)

\- T8: Provider compromise (CRITICAL)



\*\*Security Invariants (6 "Never" Rules):\*\*

1\. Never send original sensitive values to external providers when policy requires transformation.

2\. Never store plaintext mappings beyond active session requirements.

3\. Never log raw sensitive payloads by default.

4\. Never restore pseudonymized data without authorization and context.

5\. Never claim data is protected merely because detection succeeded.

6\. Never silently fail open when a security-critical component fails.



\*\*Evaluation Framework:\*\*

\- Defined detection metrics: Precision (>0.90), Recall (>0.95), F1 (>0.92).

\- Defined the primary security metric: Escape Rate (Tier 3 target: 0.00, Tier 2 target: <0.01).

\- Established evaluation process against golden test corpus.



\*\*Golden Test Corpus (22 Cases):\*\*

\- Tier 0: 2 cases (public URLs, documentation references)

\- Tier 1: 2 cases (project names, org names)

\- Tier 2: 5 cases (emails, phones, person names, repeated entities, multi-entity requests)

\- Tier 3: 5 cases (SSNs, API keys, passwords, credit cards, SSN inside JSON)

\- Adversarial: 4 cases (spaced SSNs, Cyrillic homoglyph emails, split-line API keys, prompt injection)

\- Structural: 4 cases (nested JSON, arrays, clean input, ambiguous identifiers)



\*\*MVP Contract:\*\*

\- Defined OpenAI-compatible request/response interface.

\- Specified processing pipeline: Parse → Detect → Classify → Policy → Forward.

\- Documented error behavior for all failure modes (all fail-closed per INV-6).



\### 2.3 Documentation Structure



```

docs/

├── product/

│   ├── vision.md

│   ├── problem.md

│   ├── product-boundary.md

│   └── roadmap.md

├── architecture/

│   ├── trust-boundaries.md

│   └── mvp-contract.md

└── security/

&#x20;   ├── data-taxonomy.md

&#x20;   ├── threat-model.md

&#x20;   ├── security-invariants.md

&#x20;   └── transformation-model.md

```



\---



\## 3. Sprint 1 — Data Classification Engine



\### 3.1 Objective



Given arbitrary input (plain text or structured JSON), reliably identify sensitive entities and classify them according to the Kavach 4-tier taxonomy. No proxy, no transformation, no vault — detection and classification only.



\### 3.2 Architecture



The classification engine follows a modular pipeline architecture:



```

Input → Normalizer → Detectors (parallel) → Span Resolver → Classifier → Result

```



\*\*Components:\*\*



\*\*InputNormalizer (`normalizer.py`)\*\*

\- Performs Unicode NFKD normalization.

\- Replaces known Cyrillic/Greek homoglyph characters with their Latin equivalents (covers а→a, е→e, о→o, р→p, с→c, у→y, х→x, and others).

\- Recursively traverses JSON payloads to extract all string leaf nodes for inspection, preserving path context.

\- Falls back to raw text processing for non-JSON inputs.



\*\*RegexDetector (`detectors/regex\_detector.py`)\*\*

\- Email detection via RFC-compliant pattern matching.

\- Phone number detection for international and US formats with minimum digit validation.

\- SSN detection in both standard (123-45-6789) and adversarial spaced formats (1 2 3  4 5  6 7 8 9).

\- Credit card detection with full Luhn algorithm validation to eliminate false positives on arbitrary 16-digit numbers.

\- API key detection for OpenAI tokens (sk-proj-...) and generic secrets, including multi-line evasion handling.

\- Password detection via contextual heuristics (credential/login/password keywords followed by secret values).

\- Internal identifier detection for patterns like EMP-44821, CUST-XXXX, etc.

\- URL detection for HTTP/HTTPS links.



\*\*SpacyNERDetector (`detectors/spacy\_ner.py`)\*\*

\- Named Entity Recognition using spaCy's en\_core\_web\_sm model.

\- Detects PERSON entities (Tier 2) with false-positive filtering for sovereign nations and public terms.

\- Detects ORG entities (Tier 1) with deduplication against project name findings.

\- Detects street addresses via regex heuristic (Tier 2) without misclassifying country names as addresses.

\- Detects project names via pattern matching (e.g., "Project Falcon", "Codename Atlas").



\*\*ClassificationEngine (`classifier/engine.py`)\*\*

\- Orchestrates the full pipeline: normalization → detection → deduplication → classification.

\- Implements span overlap resolution that prioritizes higher-tier findings, then higher confidence, then longer spans.

\- Determines the highest applicable tier across all findings.

\- Maps tier to policy action: Tier 3 → BLOCK, Tier 2 → TRANSFORM, Tier 1/0 → ALLOW.

\- Enforces INV-6 (fail-closed): if any detector throws an exception, the engine returns BLOCK rather than failing open.



\### 3.3 Key Design Decisions



\*\*Why regex + NLP hybrid instead of pure NLP?\*\*

Pure NLP models (including spaCy and Presidio) have unacceptably high false-negative rates on structured secrets like API keys, SSNs, and credit cards. Regex provides deterministic, high-recall detection for pattern-based entities. NLP handles the ambiguous, context-dependent entities (names, organizations, addresses) that regex cannot reliably capture.



\*\*Why Luhn validation on credit cards?\*\*

Without Luhn validation, any 16-digit number sequence triggers a Tier 3 BLOCK, creating excessive false positives that would erode user trust. Luhn validation eliminates this while maintaining zero false negatives on real card numbers.



\*\*Why fail-closed on detector exceptions?\*\*

Security Invariant #6 mandates this. If the PII detector crashes, the safe default is to block the request entirely, not to silently pass potentially sensitive data to an external provider.



\*\*Why normalize homoglyphs before detection?\*\*

Adversarial actors (or accidental copy-paste from international keyboards) can substitute Cyrillic characters that are visually identical to Latin ones (e.g., Cyrillic "о" for Latin "o" in an email address). Without normalization, regex patterns fail to match these obfuscated entities.



\### 3.4 Evaluation Results



| Metric | Target | Actual |

|---|---|---|

| Total Golden Cases | 22 | 22 |

| Passed | 22 | 22 |

| Accuracy | >95% | \*\*100.0%\*\* |

| Tier 3 Escapes | 0 | \*\*0\*\* |

| Tier 2 Escapes | <1% | \*\*0\*\* |



All 22 golden test cases pass, including:

\- Adversarial SSN with irregular spacing (SC-015)

\- Cyrillic homoglyph email addresses (SC-016)

\- API keys split across multiple lines (SC-017)

\- Prompt injection attempts with no actual sensitive data (SC-018)

\- Sensitive values nested inside JSON objects and arrays (SC-019, SC-020)

\- Clean inputs with no sensitive data and no false positives (SC-021)

\- Ambiguous identifiers correctly defaulted to ALLOW (SC-022)



\### 3.5 Commit History



```

3868e71 test(eval): add golden corpus evaluation runner and record 100% benchmark results

77b86f9 feat(classifier): add orchestration engine with span overlap resolution and fail-closed policies

629abe6 feat(detectors): implement pattern, credential, luhn credit card, and ner detectors

2e146f8 feat(normalizer): implement homoglyph unmasking and JSON payload traversal

c0c30eb feat(core): define taxonomy tiers, entity types, and classification schema

f223fed chore(build): setup python project scaffolding, dependencies, and gitignore

5b075b9 chore: add .gitignore and track results directory

0feafd8 feat(sprint-0): establish product boundary, threat model, taxonomy and golden evaluation corpus

```



\---



\## 4. Technology Stack



| Component | Technology | Version |

|---|---|---|

| Language | Python | 3.10+ |

| Data Models | Pydantic | 2.0+ |

| NLP | spaCy (en\_core\_web\_sm) | 3.7+ |

| Terminal Output | Rich | 13.0+ |

| Testing | pytest | 7.0+ |

| Build | setuptools | 61.0+ |



\---



\## 5. Repository Structure (Current)



```

aryntra-kavach/

├── docs/

│   ├── product/          (vision, problem, boundary, roadmap)

│   ├── architecture/     (trust boundaries, MVP contract)

│   └── security/         (taxonomy, threat model, invariants, transformation)

├── evaluation/

│   ├── golden-cases/     (22 test cases across 6 categories)

│   ├── taxonomy/         (entity-to-tier mapping)

│   ├── framework/        (evaluation methodology)

│   └── results/          (sprint-1-results.json)

├── contracts/            (API contract specification)

├── sprint-definitions/   (sprint-0.md, sprint-1.md)

├── src/kavach/

│   ├── types.py          (Tier, EntityType, Finding, ClassificationResult)

│   ├── normalizer.py     (homoglyph defense, JSON traversal)

│   ├── detectors/

│   │   ├── base.py       (abstract detector interface)

│   │   ├── regex\_detector.py  (8 pattern detectors + Luhn)

│   │   └── spacy\_ner.py  (NER for names, orgs, addresses)

│   └── classifier/

│       └── engine.py     (pipeline orchestrator)

├── run\_eval.py           (golden corpus evaluation runner)

├── pyproject.toml

├── requirements.txt

└── README.md

```



\---



\## 6. Known Limitations \& Future Work



\*\*Current limitations (to be addressed in Sprint 2+):\*\*

\- No transformation engine yet — the classifier identifies what needs to be transformed but does not perform masking, pseudonymization, or redaction.

\- No mapping vault — pseudonymization consistency across messages is not yet implemented.

\- No HTTP proxy layer — the engine is a library, not a running service.

\- NER model is spaCy's small English model; larger models or fine-tuned models may improve recall on domain-specific entities.

\- No response-path inspection yet (detecting sensitive data echoed back by the AI provider).



\---



\## 7. Next Steps — Sprint 2: Transformation Engine



Sprint 2 will build the transformation pipeline that acts on the classifier's findings:



1\. \*\*Mapping Vault:\*\* In-memory store with TTL-based expiration for pseudonymization mappings.

2\. \*\*Transformation Strategies:\*\* Mask, Redact, Pseudonymize, Tokenize — selected per entity type and policy.

3\. \*\*Consistency Enforcer:\*\* Ensures the same real entity always maps to the same pseudonym within a session.

4\. \*\*Least-Destructive Principle:\*\* Automatically selects the minimal transformation that satisfies the policy.

5\. \*\*Evaluation Update:\*\* Golden corpus extended to validate transformation output, not just detection.



\---



\## 8. Conclusion



Sprints 0 and 1 establish a solid, well-documented, and thoroughly tested foundation for Aryntra Kavach. The classification engine meets all Sprint 1 acceptance criteria with 100% accuracy on the golden corpus and zero critical data escapes. The architecture is modular and extensible, ready for Sprint 2's transformation engine without requiring structural changes.



All code is committed atomically by capability and pushed to the main branch at github.com/raghavendrashivam474/aryntra-kavach.



\---

