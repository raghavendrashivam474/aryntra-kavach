# Taxonomy Definition for Evaluation

This file maps entity types to taxonomy tiers for automated evaluation.

## Entity-to-Tier Mapping

| Entity Type | Tier | Default Action | Target Detection Method |
|---|---|---|---|
| PERSON_NAME | 2 | Pseudonymize | NER / Spacy / Presidio |
| EMAIL | 2 | Mask | Regex Pattern |
| PHONE | 2 | Mask | Regex / libphonenumber |
| ADDRESS | 2 | Pseudonymize | NER / Spacy |
| DATE_OF_BIRTH | 2 | Mask | Regex / Date Parser |
| INTERNAL_ID | 2 | Pseudonymize | Custom Regex / Pattern |
| SSN | 3 | Block | Regex with Validation |
| PASSPORT | 3 | Block | Regex by Country Pattern |
| CREDIT_CARD | 3 | Block | Luhn-validated Regex |
| API_KEY | 3 | Block | Shannon Entropy / Pattern |
| PASSWORD | 3 | Block | Pattern / Contextual heuristic |
| PRIVATE_KEY | 3 | Block | PEM / Key Header Regex |
| BANK_ACCOUNT | 3 | Block | IBAN / Routing + Account Regex |
| MEDICAL_ID | 3 | Block | Pattern Matcher |
| ORG_NAME | 1 | Allow | NER |
| PROJECT_NAME | 1 | Allow | Heuristic / Keyword List |
| URL | 0 | Allow | Regex Pattern |
| PUBLIC_DOC | 0 | Allow | Context heuristic |
