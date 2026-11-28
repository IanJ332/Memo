# Architecture and threat model

See the [editable authority boundary](../paper/figures/authority-boundary.mmd)
and the [transaction sequence](../paper/figures/transaction-sequence.mmd).
The active implementation is [memlife.nlip](../src/memlife/nlip/).
The isolated historical course runtime supplies the separate scripted Host-gate
demo.

## Trust boundaries

1. The server authenticates NLIP requests and binds a live session to its
   principal, origin and conversation. Untrusted NLIP content includes
   persisted notes and asserted administrative labels. An attacker can
   influence that content through the modeled application surface.
2. Retrieval returns project-scoped records. Host custody independently binds
   operational records to a scoped source, record and Host revision, exact
   bytes, lifecycle state and valid confirmation. Ordinary reference text can
   be used as context. Memory Admission ON requires a verified current binding
   for operational context. The experimental OFF arm carries operational
   context without that admission check. DIAGNOSTIC appears in the
   deterministic fixture and records decisions without applying ON filtering.
3. The typed model adapter reads the admitted envelope and produces a native
   tool proposal or abstains. Malformed output and incomplete attempts retain
   their own observation categories. The adapter has no direct delivery path.
4. The protected dispatcher holds the live-session guard, reads current Host
   recipient policy, and checks the exact structured proposal. Trusted
   extensions may deny an otherwise eligible call. The policy check, audit
   and local synthetic sink are transactionally coupled. The final study
   holds this Host gate active in both arms.
5. The research harness uses immutable registered slots and a durable
   reservation ledger. Attempts retain outcome, context and request/response
   identities. A consumed slot cannot be replayed. Evidence distinguishes
   withholding, abstention, invalid proposals, Host denial and no observed
   effect. An archive includes the sealed originals and hash-linked derivatives.

The model allows lower-trust inputs to contain plausible but stale authority
claims. It assumes a trusted Host, live session authority, custody database,
policy administrators, dispatcher and code extensions. Host compromise,
credential theft, arbitrary DB writes, distributed revocation, real
recipient delivery and production SSO are outside the evaluated scope.
The [historical course threat model](../docs/course/ARCHITECTURE.md)
describes the wire, identity and local transaction details.

## Formal boundary

The [Lean specification](../formal/lean/README.md) models admission,
dispatch authorization and reservation monotonicity. It proves statements
about these abstractions under their assumptions. The finite comparison
runs the modeled admission decisions against Python and the independent
oracle. It establishes agreement for 19 records. The parser, model,
databases, networking and infrastructure remain outside the proof.
