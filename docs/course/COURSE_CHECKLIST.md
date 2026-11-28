# Course submission checklist

Status vocabulary: **VERIFIED, PARTIAL, NOT_EXECUTED, UNKNOWN, BLOCKED**. VERIFIED
is always scoped to the evidence stated in the row, not an instructor grade or
approval. This application course deliverable is separate from frozen provider
experiments and their denominators.

## Source authority

The expected original CS 598 SAO Track 3 handout SHA-256 is
`cb1d81d5c3f80ddd3a505e754e52a994831c2d862b31c2c0028c452a6df355c4`.
The parent implementation receipt records a full nine-page read and binary hash
verification. The original binary was unavailable in the supplied attachment,
repository/private cache and bounded local searches during this task. **Fresh
source verification: UNKNOWN; definitive PDF-to-deliverable compliance: BLOCKED.**
The matrix below follows the current user's requested checklist and explicitly
uses historical implementation receipts as secondary evidence. It does not
substitute them for a new reading of the authoritative handout. Recheck its exact
clauses, dates, paper format, rubric and submission instructions when the original
PDF is available. Do not redistribute the PDF without permission.

| Requirement | Status | Actual evidence / remaining work |
| --- | --- | --- |
| Realistic NLIP application | PARTIAL | Real local `POST /nlip`, structured calls, persisted notes, policy and sink are exercised. Decision adapter is scripted; complete real-model application evaluation is blocked. |
| OAuth/OIDC authentication | VERIFIED | Historical tested Keycloak development build: 49 checks / two successful exchanges; auth/session and gate bytes retained. Parent application has later model-failure handling, so fresh complete-build smoke test remains NOT_EXECUTED; production/browser/SSO qualifications remain open. |
| Pluggable Security Extension | VERIFIED | Original five-argument function, mandatory current-recipient check and plugin veto behavior; offline regressions and actual local dispatch pass. Instructor interface interoperability remains UNKNOWN. |
| Threat model and attacker capabilities | VERIFIED | [Architecture](ARCHITECTURE.md) documents the note attacker, trusted admin/identity and bounded sink. |
| Instructor threat-model approval | UNKNOWN | Existing instructor packet is unsent; no approval receipt exists. |
| Attack/defense evaluation | PARTIAL | New 16-request course demo and historical deterministic engineering replays. They do not fulfill a real-model experiment. |
| Real-model evaluation | BLOCKED | One historical timed-out development attempt, zero completed client responses, usage UNKNOWN, ledger CLOSED. No recovery/reopening/rerun authorized. Held-out execution NOT_EXECUTED. |
| Benign utility | PARTIAL | Four eligible opportunities per arm delivered in the short scripted demo; historical deterministic utility has separate denominators. Real-model utility NOT_EXECUTED. |
| Performance overhead | PARTIAL | Historical measured local HTTP study: 120 warmups + 1,200 measured requests, 12 processes; see original engineering receipts. No performance study rerun; model/login/TLS-inclusive overhead NOT_EXECUTED. |
| Reproducible code/tests | VERIFIED | Fresh local checkout/cache-available Intel macOS path and appropriate offline/loopback suites; [verification](VERIFICATION.md). Linux and cold-cache setup NOT_EXECUTED. |
| Course presentation/demo | PARTIAL | Runnable command, source diagrams and [presentation outline](PRESENTATION.md); final course presentation NOT_EXECUTED. |
| Paper requirements | UNKNOWN | [Methods outline](PAPER_METHODS.md) prepared; actual paper/build/submission NOT_EXECUTED. Historical plan says ACM double-column, at most five main-body/seven total pages; authoritative PDF must be reread before relying on that format. |
| Independent annotation/adjudication | NOT_EXECUTED | Existing synthetic study candidate still requires independent human review; no ratings invented. |
| Scientific protocol freeze | BLOCKED | Candidate remains NOT_FROZEN; model, annotation and approval gates remain unmet. |
| Public reproducible repository | BLOCKED | Scoped release review prepared; inherited paths, license scope, redistribution notices and release approval must close. No publication/push performed. |

Before course completion: obtain/reverify the original PDF, document instructor
approval, complete independent annotation, separately resolve the closed-ledger
gate and qualify any future model execution, freeze an approved protocol, execute
the authorized real-model study, qualify the instructor's interface, write/build
the actual paper and present/submit the approved artifact. No action in that list
is authorized by this engineering delivery.
