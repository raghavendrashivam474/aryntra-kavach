# Data Taxonomy

All detection, classification, and policy decisions reference this taxonomy.

## Tier 0 — Public

No transformation required.

| Category | Examples |
|---|---|
| Public documentation | Published whitepapers, blog posts |
| Public webpages | URLs, public landing page content |
| Public datasets | Open data, published benchmarks |

**Default action:** ALLOW

---

## Tier 1 — Internal

Policy-based handling. May or may not require transformation depending
on organizational policy.

| Category | Examples |
|---|---|
| Internal project names | Project Falcon, Codename Atlas |
| Internal documentation | Unpublished design docs |
| Non-public business info | Quarterly targets, internal memos |

**Default action:** ALLOW (with logging)

---

## Tier 2 — Sensitive

Transformation normally required.

| Category | Examples |
|---|---|
| Personal information | Names, emails, phone numbers, addresses |
| Financial information | Revenue figures, salary data |
| Customer information | Customer names, account details |
| Internal identifiers | Employee IDs, internal ticket numbers |
| Confidential documents | NDA content, contract terms |

**Default action:** TRANSFORM (pseudonymize or mask)

---

## Tier 3 — Highly Sensitive / Critical

Default: BLOCK.

| Category | Examples |
|---|---|
| Credentials | Passwords, PINs |
| API keys | Bearer tokens, service account keys |
| Banking credentials | Account numbers, routing numbers |
| Medical identifiers | MRN, health record IDs |
| Government identifiers | SSN, passport numbers, Aadhaar |
| Security secrets | Private keys, encryption keys, seeds |

**Default action:** BLOCK
