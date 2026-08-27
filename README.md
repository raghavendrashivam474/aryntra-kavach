# Aryntra Kavach

> AI Security Gateway — Inspect, Classify, Transform, Control.

## What is Kavach?

A security gateway that sits between an organization's applications and
external AI systems, inspecting and controlling data before it leaves
the organization's trust boundary.

## Current Phase

**Sprint 0 — Foundation, Threat Model & Product Definition**

No production proxy yet. No dashboard. No fancy UI.
We establish the ground truth first.

## Repository Structure
```text
kavach/
├── docs/
│ ├── product/ # Vision, problem, boundary, roadmap
│ ├── architecture/ # Trust boundaries, MVP contract
│ └── security/ # Taxonomy, threat model, invariants
├── evaluation/
│ ├── golden-cases/ # Canonical test scenarios by tier
│ ├── taxonomy/ # Data classification definitions
│ ├── framework/ # Evaluation methodology
│ └── results/ # Sprint-by-sprint evaluation output
├── contracts/ # API contracts
└── sprint-definitions/ # Sprint plans
```
```text

## Quick Links

- [Vision](docs/product/vision.md)
- [Threat Model](docs/security/threat-model.md)
- [Security Invariants](docs/security/security-invariants.md)
- [Data Taxonomy](docs/security/data-taxonomy.md)
- [Evaluation Framework](evaluation/framework/evaluation-methodology.md)
- [Sprint 1 Definition](sprint-definitions/sprint-1.md)
```