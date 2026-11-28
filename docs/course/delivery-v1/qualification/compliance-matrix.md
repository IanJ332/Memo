<!-- SPDX-License-Identifier: MIT -->
# Course submission compliance matrix

Source boundary: the user's explicit requirements govern this qualification. Expected original handout SHA-256 is `cb1d81d5c3f80ddd3a505e754e52a994831c2d862b31c2c0028c452a6df355c4`. A bounded search hashed 112 PDFs across the attachment store, Downloads, Desktop and delivery private cache with no match. Targeted Drive searches (`CS598`, `NLIP`) returned no matching handout. The official course-listing page and targeted web search did not expose the assignment. The full original handout was **not reread**, its hash was **not verified**, and dates, rubric, duration, upload instructions or additional clauses remain UNKNOWN. Earlier repository records describe a nine-page read; that historical secondary record is not a fresh verification.

| Requirement | Status | Evidence / remaining work |
| --- | --- | --- |
| ACM double-column PDF | VERIFIED under supplied constraints | Official bundled acmart v1.83, sigconf/nonacm, class defaults; PDF/fonts/visual checks and build receipt |
| At most five main pages | VERIFIED | Four physical main pages, including title/abstract, before separate references |
| At most seven total pages | VERIFIED | Five total: four main, one references, zero appendix |
| Complete authoritative handout compliance | BLOCKED | Original hash-matching document unavailable; no fabricated document verification |
| Precise threat model | VERIFIED in draft | Note/NLIP attacker, trusted host/admin/identity/registry, exact-ID local synthetic sink |
| ECMA-434 SCOs | VERIFIED scope mapping | 7.2.1, 7.2.2, 7.2.3 and 7.3.2 identified; not Profile 3 certification, content filtering or general leakage prevention |
| Security architecture and placement | VERIFIED | Five-argument extension, mandatory current-recipient gate, veto-only extensions, protected transactional dispatcher; figure inspected |
| OAuth/OIDC | PARTIAL | Signed fake-issuer offline tests and unchanged historical Keycloak evidence; fresh production SSO and full integrated Keycloak smoke not performed |
| Attack and benign evaluation | PARTIAL | Deterministic engineering tests and five-scenario demonstration pass; real-model attack efficacy and utility NOT_EXECUTED |
| Running cost | PARTIAL | Existing 1,200 measured local requests/120 warmups reconciled; descriptive timing only, no model/login/TLS-inclusive cost, p99 or causal overhead estimate |
| Planned model methodology | PREPARED / NOT_FROZEN | 16 synthetic families, 4 development/12 held-out, two transitions and traffic classes, 48 pairs/96 planned observations; clustering, ground truth and missing arms specified |
| Independent human annotation | INCOMPLETE | No first-pass ratings/adjudication invented |
| Instructor approval | UNKNOWN | No approval receipt; no message sent |
| Runnable code and test data | VERIFIED for bounded environment | Existing local cached-wheel Intel macOS clean reproduction; synthetic fixtures and exact commands; no new runtime code changes |
| Reproducibility and limitations | VERIFIED narrative / PARTIAL execution scope | Pinned tested revisions, raw hash audits, reproducible PDF, seven audit controls; Linux/cold-cache and external peers unqualified |
| Editable presentation and demo | VERIFIED candidate / NOT_PRESENTED | Existing twelve-slide PPTX and speaker/runbook consistency review; no unsupported figure found |
| Permissively licensed online repository | BLOCKED / PUBLICATION_HOLD | Scoped MIT files exist; root/inherited rights/history not cleared; no public publication authorized or performed |
| Scientific result completeness | BLOCKED | T0 timeout/completion+usage UNKNOWN; T1 validation failure/completion+usage UNKNOWN; T2-T4 and held-out NOT_EXECUTED; ledgers CLOSED |
| Actual final course submission | NOT_EXECUTED | Submission-qualified formatting draft only; scientific, licensing, approval and full-handout gates remain |

Overall: **SUBMISSION_FORMAT_VERIFIED, SCIENTIFIC_DRAFT, PUBLICATION_HOLD**. This is a locally reviewable course release candidate, not a final scientific or publicly cleared submission.
