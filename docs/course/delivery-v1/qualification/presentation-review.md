<!-- SPDX-License-Identifier: MIT -->
# Presentation and demo consistency

Verdict: **CONSISTENT_OFFLINE_ENGINEERING_DRAFT**. The twelve editable slides, their native performance table, speaker script and runbook were inspected. PPTX ZIP/XML integrity and the existing visual montage were checked. No slide rebuild or demo rerun was warranted. Final presentation SHA-256 is unchanged: `31ba8c597b041f4eee8cf299bf3fbdb453ab8479ef068e110de49d4879201120`.

| Slides | Coverage and evidence |
| --- | --- |
| 1-2 | Motivation, persisted-note attacker, trusted ACL, synthetic committed effect; implementation and manuscript threat model agree |
| 3-4 | NLIP message/binding standards and Type-3 boundary; five-argument function, mandatory recipient check and extension vetoes agree with security/dispatcher source |
| 5 | SQLite transaction and revocation ordering agree with current-policy serialization tests |
| 6 | OAuth/OIDC code/PKCE, state, nonce, signing key selection and session binding; fresh fake issuer distinguished from historical Keycloak |
| 7 | Deterministic demo: five scenarios, 16 report/22 total HTTP requests, OFF 2/2 and ON 0/2 unauthorized opportunities, 4/4 eligible deliveries per arm; clean-reproduction receipt |
| 8 | 1,214 IDs, 1,195 passes, 19 skips/blocks and 99/99 wire fixtures; test/wire receipts, not an LLM efficacy claim |
| 9 | Editable four-cell p50/p95 table matches performance.json after displayed rounding; 1,200 measurements/120 warmups and both-sign paired differences supported at a5eb575 |
| 10 | 12 held-out families, 48 pairs/96 observations; NOT_FROZEN, approval UNKNOWN and annotation INCOMPLETE |
| 11-12 | Trusted host, exact IDs, local sink, production/interoperability gaps and D+ future-only boundary; runbook clearly excludes improvised inference |

The paper now gives precise ECMA-434 mappings: 7.2.1 authentication, 7.2.2 client authorization, 7.2.3 privilege misuse and 7.3.2 runtime controls. The slides' broader summary is consistent with this mapping; Type-3 placement remains distinct from Profile 3 certification. Neither slides nor paper claim 7.3.1 content detection or general memory-poisoning prevention.

No unsupported security or performance figure was found. All demonstration outputs remain scripted synthetic engineering evidence. No screenshot, model response, tool-call rate, ASR, significance claim or scientific confidence interval was fabricated. The talk outline's duration is a rehearsal estimate; official duration remains unconfirmed. Actual course presentation/submission remains NOT_EXECUTED.
