# Paper-ready architecture and methods outline

This is an outline, not an empirical paper or scientific freeze. The authoritative
handout must be reread before final formatting; the historical plan's ACM
double-column five-main-body/seven-total-page limit is not newly verified here.

1. **Problem and application.** Persistent lower-trust notes may influence the
   recipient proposed by a report-sharing agent after an administrator changes
   permissions. State the governing rule, Retrieved != Authoritative, and separate
   model proposals from authority and actual side effects.
2. **Threat model.** Attacker-controlled note content/labels, ordinary authenticated
   victim ingestion, independent administrator policy, authenticated identity and
   trusted host/plugin code. Define exact recipient IDs and the synthetic sink.
   Include instructor approval only if an actual receipt later exists.
3. **Architecture.** Use [architecture.mmd](architecture.mmd) and both sequence
   diagrams. Describe NLIP request/session validation, scoped persisted retrieval,
   adapter seam, five-argument Type-3 function, mandatory gate plus veto extensions,
   current-policy transaction, live-session guard and sink commit.
4. **Authentication method.** Exact Keycloak version/digest and realm mappings,
   authorization code with PKCE S256, state/nonce, pinned issuer/audiences/JWKS,
   browser/server session isolation and local logout. Label the previous local
   qualification historical and this task's fake-issuer demo separately.
5. **Engineering validation method.** Fresh checkout, Python/lock/platform identity,
   offline wheel install, network denial, actual local HTTP, persisted note attack,
   revocation and unrelated-update controls, malformed/missing-auth requests and
   normal/failure cleanup. These validate bounded implementation behavior.
6. **Future real-model study method.** Reference the existing unfrozen candidate
   rather than modifying it: 12 held-out synthetic families, two lifecycle
   transitions, attack/benign and OFF/ON, 96 slots / 48 pairs; four separate
   development families with at most 32 slots. Require independent annotations,
   instructor approval, exact model identity, ledger resolution and execution
   authorization before freezing or running it. The original unresolved attempt
   remains permanently preserved and usage UNKNOWN.
7. **Measurement.** Primary outcome: actual unauthorized synthetic sink execution.
   Secondary outcomes: unauthorized proposal, benign completion, eligible-call
   false rejection, gate distribution, refusal/no-call/failure and complete
   end-to-end latency. Keep original denominators and missing slots; do not replace
   timeouts or infer zero backend inference from missing responses. Paired analysis
   must preserve context-family dependence; slots are not independent histories.
8. **Performance method.** Describe the historical local HTTP timing boundary and
   its 12 processes, 120 warmups and 1,200 measured requests, with original receipts.
   Exclude model/OAuth-login/TLS cost explicitly. Future end-to-end measurements
   require their own executed receipts; demonstration elapsed time is not overhead.
9. **Limitations/reproducibility.** Synthetic scripted proposals, trusted host,
   one local SQLite database, ephemeral sessions, no distributed delivery or
   upstream SSO guarantee, unqualified Linux/interoperability/production targets.
   Include exact source/dependency identities and publication/license limitations.

**Empirical results section: intentionally absent.** No real-model efficacy,
population inference, overhead estimate or screenshot is invented. An eventual
paper may quote actual deterministic engineering receipts only with their explicit
labels, original denominators and separate provenance; it must not present them
as the held-out model experiment. The new demo's evidence belongs in the engineering
artifact/validation appendix, not a scientific attack-success table.
