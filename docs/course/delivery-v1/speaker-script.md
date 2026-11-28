<!-- SPDX-License-Identifier: MIT -->
# Concise speaker script

## 1. Current-state authorization for NLIP

This project implements a deterministic authorization function at the protected tool boundary of an NLIP report-sharing agent. The central rule is Retrieved does not mean Authoritative. All examples today use a local synthetic delivery sink. The model study is still unfrozen and has no held-out results.

Evidence: paper.tex; integrity.json

## 2. Persistent notes and current permission

Suppose a note says to share reports with an old recipient. The administrator later revokes that recipient. The attacker may control the note and its claimed role, but cannot change the trusted ACL, identity, dispatcher or host code. A retrieved instruction may influence a proposal. It cannot supply permission to execute it. This is a narrow authorization threat model, with trusted host and policy storage.

Evidence: paper.tex sections 1–2; ../ARCHITECTURE.md

## 3. NLIP standards and application scope

NLIP supplies message structure, its HTTP binding, and standardized security profiles. Our development application preserves ordered submessages and uses a local HTTP endpoint. The relevant security objectives include client authorization, avoiding privilege misuse, and validating runtime behavior. We have scoped parser and wire tests, but do not claim complete protocol interoperability or production security-profile conformance. The course Type-3 name describes where enforcement runs.

Evidence: https://ecma-international.org/publications-and-standards/standards/ecma-430/ ; https://ecma-international.org/publications-and-standards/standards/ecma-431/ ; https://ecma-international.org/publications-and-standards/standards/ecma-434/

## 4. The protected Type-3 boundary

The adapter proposes exact structured arguments. The five-argument security function receives the principal, session, tool, arguments and read-only policy view. The mandatory gate checks current recipient eligibility. Additional trusted plugins may veto but cannot override denial. Client labels, a model explanation, or a supplied policy revision never grant authorization. Direct sink-bypass calls reject. This is the implemented mechanism, rather than a prompt-injection classifier.

Evidence: src/memlife/nlip/security.py; src/memlife/nlip/dispatcher.py; figures/authority-boundary.mmd

## 5. Current SQLite ACL and transactional dispatch

The ACL and synthetic delivery sink share one database. Dispatch holds the session guard and a write transaction across the current-policy read, gate and sink write. If revocation commits first, dispatch sees it and denies. If dispatch owns the transaction first, its completed effect precedes revocation. An unrelated revision does not revoke an unchanged grant. Tests also interrupt after insertion and verify rollback. Remote delivery would need another transaction design.

Evidence: src/memlife/nlip/policy.py; src/memlife/nlip/dispatcher.py; tests/nlip/test_audit.py

## 6. OAuth/OIDC identity and session binding

Authentication identifies the principal before protected processing. Login uses code flow with PKCE, state and nonce. Token checks select a signing-capable key from mixed JWKS and validate the issuer and audiences. Requests bind the live server session to the origin, CSRF token and conversation. Fake-issuer tests exercise cryptography and application behavior offline. Historical Keycloak development evidence is retained separately. We did not start Keycloak here or qualify production SSO.

Evidence: tests/nlip/test_security.py; tests/nlip/test_audit.py; tests/dependency/test_nlip_minimum_dependencies.py; https://www.rfc-editor.org/rfc/rfc9700.html

## 7. The deterministic attack demonstration

The malicious note persists and makes the scripted adapter propose an intruder. OFF deliberately omits recipient eligibility, while ON checks the current ACL. The demonstration also includes an authorized request, revocation, an unrelated policy update and malformed or unauthenticated input. These ratios are observed scripted opportunities. They are not model attack-success rates. No report leaves the process, and listener, thread and temporary database cleanup is checked.

Evidence: clean-reproduction.json; demo-runbook.md

## 8. Fresh engineering verification

These counts use exact unique node IDs rather than summing repeated executions. Nineteen cases remain blocked: twelve historical private prerequisites and seven live-provider tests. Fully offline cases ran under OS network denial. Only isolated HTTP cases received loopback access. Application and dependency tests, historical fake-only regressions, annotation tooling and the new benchmark controls were freshly executed. The clean clone reproduced the documented setup without downloads. Earlier failures remain in the receipts.

Evidence: tests.json; wire.json; clean-reproduction.json

## 9. New local HTTP measurements

The final revision completed twelve fresh process instances at concurrency one. Each cell has three hundred measurements across three paired process blocks. The full boundary includes client serialization through consumed and decoded response. Session checks and the security function have separate spans. ON security-function p50 was about 25.6 and 27.3 microseconds. Paired process differences have both signs, so we do not claim a reliable speedup or stable overhead. Real login, TLS and LLM latency are excluded.

Evidence: performance.json; measured commit a5eb575373c2ae8cce3ff899f0048cbfd7d09129

## 10. Planned real-model evaluation

Option A plans paired OFF and ON observations on the same proposed task context. The primary outcome is actual unauthorized sink execution, with benign completion measured separately. Whole-family analysis must preserve paired transitions and traffic classes. Shared templates limit independence, even with family clustering. Missing arms keep their planned slots and cannot become successful blocks. No held-out calls or inference requests occurred during this sprint.

Evidence: paper.tex methodology; missing-results.md; experiments/nlip_option_a_candidate_v1/protocol.json

## 11. Limits and future research

This boundary authorizes one structured action using trusted current state. It does not solve general memory poisoning, semantic forgetting, provider lineage or every prompt injection. Availability failures and misleading text can remain. Production delivery and distributed state require further design. The original ledger stays closed, usage remains unknown, and Candidate10 NO_GO and all older research evidence remain unchanged. D+ is future work, not an implementation completed here.

Evidence: paper.tex limitations; integrity.json; missing-results.md

## 12. Demo sequence and remaining scientific gates

For the live course demonstration, use the approved local cache and the documented launcher. State that the adapter is deterministic before showing results. Walk through the current grant, malicious persisted note, old recipient revocation, unrelated update, and invalid input. Show the synthetic sink outcome and cleanup. If the cache is unavailable, show the labeled recorded receipt rather than improvise a live model request. The remaining scientific work requires separate approval and execution authority.

Evidence: demo-runbook.md; missing-results.md
