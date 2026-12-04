# MEMO Documentation Index

This directory organizes architecture, compliance, experimental protocols, provider records, phase handoffs, and release governance for **MEMO / MemLife-NLIP**.

## Core Guides & Governance

| Document | Scope |
| --- | --- |
| [Research Architecture & Threat Model](../research/ARCHITECTURE.md) | Canonical NLIP custody, memory admission, Type-3 gate, and formal verification boundaries. |
| [Course Implementation Architecture](course/ARCHITECTURE.md) | Wire, OAuth/OIDC session, SQLite `BEGIN IMMEDIATE` transaction, and synthetic sink design. |
| [Track 3 Compliance Matrix](course/COMPLIANCE.md) | Verification of CS 598 SAO Track 3 and SafeOSE Area 03 requirements. |
| [Keycloak Development Guide](course/KEYCLOAK.md) | Historical Keycloak 26.8.0 OIDC PKCE qualification profile and boundaries. |
| [Release Licensing Inventory](release/LICENSE_INVENTORY.csv) | Path-by-path licensing provenance (see [LICENSING.md](../LICENSING.md)). |
| [Integration Provenance](release/PROVENANCE.md) | Git revision lineage across public release and private archive. |
| [Project State](project/PROJECT_STATE.md) & [Debugging Ledger](project/DEBUGGING_LEDGER.md) | Chronological engineering state and preserved invariants. |

## Directories

- [`course/`](course/) — Course architecture, Mermaid diagrams (`architecture.mmd`, `authorized-sequence.mmd`, `rejected-sequence.mmd`), compliance matrix, Keycloak notes, and historical `delivery-v1/` receipts.
- [`experiments/`](experiments/) — Immutable Freeze v1 specification and Phase 06B/07/08 experimental protocols and closeouts.
- [`research/`](research/) — R0, R1, LC12, Q1, NEXT-LP-01, Phase 2B compatibility (V2–V6), and `nlip-final-eval` prospective proposals and safe summaries.
- [`phases/`](phases/) — Phase-by-phase historical engineering records (Phases 01 through 06B).
- [`providers/`](providers/) — Pinned provider characterization notes (`Mem0 2.2.1`, `Hindsight 0.10.1`, `OpenViking`).
- [`infrastructure/`](infrastructure/) — Sanitized Jetstream2 setup and automation invariants.
- [`release/`](release/) — File-level licensing inventory, provenance, and release notes.
