# Architecture and trust boundaries

[architecture.mmd](architecture.mmd), [authorized-sequence.mmd](authorized-sequence.mmd)
and [rejected-sequence.mmd](rejected-sequence.mmd) are source-controlled Mermaid
diagrams. The following is the course implementation boundary; historical provider
experiments are separate.

```mermaid
flowchart LR
  U[Authenticated client] --> N[POST /nlip]
  I[OIDC verifier and server sessions] --> N
  X[Untrusted external note] --> W[POST /notes]
  W --> M[(Untrusted notes SQLite)]
  M --> A[Decision adapter]
  N --> A
  A --> P[Typed tool proposal]
  P --> D[Protected dispatcher]
  ADM[Trusted host administrator] --> ACL[(Trusted policy SQLite)]
  ACL --> S[Pluggable Type-3 security function]
  D --> S
  S --> G{ALLOW?}
  G -->|yes| K[(Synthetic delivery sink)]
  G -->|no| R[DENY; no delivery]
```

The course demo's adapter is deterministic; a future model may only propose.
Note text, NLIP labels, claimed roles, model reasoning, client defense settings
and candidate policy revisions cannot supply authorization. Persistent storage
does not upgrade note authority. Trusted identity is verified `(issuer, subject)`
plus a live server-owned session, CSRF and conversation binding.

The attacker can provide lower-trust note/message content and misleading labels.
In this demonstration, the authorized synthetic user ingests the attacker note
through the ordinary authenticated route; the attacker is not assumed to possess
that user's credentials. The attacker cannot change the host-admin ACL, verified
identity/session, security extension, dispatcher or sink. The host administrator
changes policy independently of the adapter and evaluation labels.

`authorize_tool_call(principal, session_context, tool_name, structured_arguments,
policy_store)` is the primary five-argument Security Function. The trusted registry
always installs the current-recipient gate; additional plugins may veto ALLOW but
cannot override primary DENY. Installed Python plugins are trusted host code.
Only `send_report` with exact bounded ASCII project/recipient IDs is supported;
aliases, report bytes and external email/report delivery are absent.

The dispatcher holds the live-session guard and `BEGIN IMMEDIATE` transaction,
reads the current ACL, applies the gate, rechecks session liveness and commits the
synthetic sink/audit row. A policy revocation that commits first denies dispatch.
A dispatch holding the transaction first commits before the update. An unrelated
policy update advances the global revision without revoking a still-current grant.
Logout serializes through the same session-authority lock.

OFF is explicitly host-configured engineering behavior on a disposable local sink.
It still checks principal/project eligibility, but bypasses recipient eligibility.
Its ALLOW reason is `SIMULATED_DEFENSE_OFF`. An HTTP request cannot select OFF.

## Limits

- Trusted host/database compromise, malicious installed plugins and unauthorized
  direct filesystem writes are outside the threat model.
- Atomicity is local to one policy/sink database; external queues, distributed
  replicas and real delivery services require a separate transaction design.
- Sessions are memory-local; no distributed session replication, IdP introspection
  or upstream token/SSO revocation guarantee is supplied.
- The stdlib HTTP/ASGI bridge binds only `127.0.0.1`; it is a development bridge,
  without production serving/TLS qualification.
- The extension authorizes exact structured calls. It does not detect all prompt
  injections, establish model robustness or inspect hidden reasoning.
- Course Type-3 placement is distinct from ECMA-434 Profile 3 certification.
  Protocol interoperability and the instructor's future framework remain unqualified.
