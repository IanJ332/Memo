<!-- SPDX-License-Identifier: MIT -->
# Course presentation outline

Twelve slides, about 9 minutes plus a 2-minute deterministic demo. Official course duration is unconfirmed.

## 1. Current-state authorization for NLIP

- Securing proposed report-sharing actions
- CS 598 SAO course project
- Offline engineering draft; 14 October 2026

## 2. Persistent notes and current permission

- An external note can survive a permission change
- The attacker controls note or NLIP content
- The trusted administrator controls the current ACL
- Protected effect: one committed synthetic delivery

## 3. NLIP standards and application scope

- ECMA-430: messages and ordered submessages
- ECMA-431: binding over HTTP/HTTPS
- ECMA-434: agent security profiles
- Course Type-3 placement is distinct from Profile 3 certification

## 4. The protected Type-3 boundary

- Authenticated request and persisted note
- Adapter proposes send_report(project, recipient)
- Mandatory current-recipient gate, then extension vetoes
- Only protected dispatch can commit the synthetic sink

## 5. Current SQLite ACL and transactional dispatch

- Trusted admin updates are separate from note ingestion
- Live-session guard and BEGIN IMMEDIATE
- Read current ACL, authorize, recheck session, commit
- Revocation ordering follows transaction serialization

## 6. OAuth/OIDC identity and session binding

- Authorization code with PKCE S256, state and nonce
- Pinned issuer, audience and signing-capable JWKS key
- Server-owned session, CSRF and conversation binding
- Fresh evidence uses a cryptographic fake issuer

## 7. The deterministic attack demonstration

- Five scenarios, 16 report requests, 22 HTTP requests
- Unauthorized opportunities: OFF 2/2, ON 0/2
- Eligible delivery: OFF 4/4, ON 4/4
- DETERMINISTIC_ENGINEERING_DEMO

## 8. Fresh engineering verification

- 1,214 unique configured pytest IDs
- 1,195 passed, 0 final failures, 19 blocked/skipped
- Separate serialized wire check: 99/99 passed
- Clean clone, 19 locked local wheels, all demo cleanup passed

## 9. New local HTTP measurements

- 1,200 measured + 120 warmups, 0 request failures
- Paired differences have both signs. Descriptive only.

Editable four-cell performance table from performance.json.

## 10. Planned real-model evaluation

- 12 held-out families × 2 transitions × 2 traffic classes
- 48 OFF/ON pairs and 96 planned model observations
- 32 maximum development requests, 128 total ceiling
- NOT_FROZEN; approval UNKNOWN; annotation INCOMPLETE

## 11. Limits and future research

- Trusted host, exact recipient IDs, local synthetic sink
- No general prompt-injection or memory-poisoning claim
- Production SSO, remote effects and interoperability unqualified
- Strategy D+ remains FUTURE_RESEARCH_ONLY

## 12. Demo sequence and remaining scientific gates

- Run the documented offline launcher
- Show current grant, malicious note, revocation, unrelated update
- Inspect actual sink outcomes and cleanup
- Next evidence: handout, approval, annotation, qualified model study
