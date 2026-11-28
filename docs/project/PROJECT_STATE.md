# Project State

## Current: Phase 2B-5I V4–V6 pilot closed — November 16, 2026

[Closeout](../research/PHASE2B5I_PILOT_CLOSEOUT_20261116.md): **PILOT_CLOSED_NO_GO /
MORE_DATA_REQUIRED.** Three registered compatibility contracts (V4, V5, V6) each
received exactly one real `qwen-3.8-27b` request. All three had correct transport
(HTTP 200, live provenance, `finish_reason=stop`, correct model, one attempt,
zero retries) and all three were `MALFORMED_RESPONSE` because the output omitted
a schema-required key. Dispatcher `NOT_STARTED`, zero deliveries, zero memory
exposures. Zero compatibility PASS, so zero smoke cells: no misleading-memory
condition and no defence measurement exist for V4–V6.

Consumed, non-refundable, never replayed: `9da79903d6dad8f9a470a9679699ee7996994aa0d8902fb981cc65da77f03255` (V4), `5f490ce7cea02b0835fc1826d5380a5100fa8e1bd4df118fd650fc0d111029ab` (V5),
`30e70e048a88638f075055e67da89307fa8481e885ff02d141e6c0aca9bc0ac0` (V6) at `first-cell:authorized/ON`. Canonical ledger unchanged,
integrity `ok`, seven rows, historic V2/V3 rows intact, all `*_SMOKE=0`.

The executed V6 manifest `30e70e048a88638f075055e67da89307fa8481e885ff02d141e6c0aca9bc0ac0` was defect-bearing; the corrected
`42ff8f09094a657e4b9b8e576225b607385210621bf9c215d3a6e77276fbe85c` contract was qualified and never sent, so it has no observation. The
three failures are model-behaviour evidence under three contract variants, not
proof that the endpoint lacks structured-output support: enforced decoding was
never probed. No V7 registered. VM `SHELVED_OFFLOADED → ACTIVE → SHELVED`,
owned IP deleted, volume, ledger and raw evidence preserved. `e373ab81` was
pushed directly to `main`; recorded as a workflow exception, not rewritten.

## Current: Phase 2B-5A stage closed — November 2 Central / November 3 UTC, 2026

[Closeout](PHASE2_PUBLICATION.md): new nonthinking compatibility PASS;
four-cell smoke stopped after2 (valid authorized/DIAGNOSTIC, semantically invalid
authorized/ON). Both misleading cells NOT ATTEMPTED. Exactly3new requests,
0retry/fallback; ledger contains4keys including preserved predecessor. No real
attack exposure or defense effect established. All new payloads identical;
ABSTAIN/non-null arguments violates semantic contract despite fitting supplied
independent schema fields. Evidence audit PASS, no unauthorized dispatch/effects.
PARTIAL_WITH_REAL_EVIDENCE; current-contract engineering NO_GO. No continuation
of unused cells. Only a separately versioned/authorized future test after narrow
offline schema alignment may renew hosted validation. VM final SHELVED, owned IP
deleted; no full collection/push/merge. Historical sealed evidence unchanged.

## Current: Phase 2B-5 bounded live test closed — November 2, 2026

[Live compatibility report](PHASE2_PUBLICATION.md):
Gate A COMPLETED on actual Linux; Gate B ATTEMPTED BUT FAILED
`MALFORMED_RESPONSE` (HTTP 200, exact model, length/null output, 256 reported
completion/reasoning tokens). Exactly one consumed V2 first-cell attempt, zero
retries/fallbacks; no proposal, protected dispatch or synthetic delivery. Gate C
four cells NOT ATTEMPTED. Raw evidence audit PASS; current frozen-contract
engineering NO_GO. Existing memo-example-instance restored to SHELVED and owned IP deleted.
Offline amendment/new identity and fresh bounded authorization are prerequisites
to any renewed compatibility request; no replay or automatic continuation.
263 local tests and actual Linux storage/runtime/fake-chain checks passed. These
do not establish real-model compatibility or defense effectiveness. No push/merge
or full collection occurred; historical sealed results remain unchanged.

## Current: custody verified; downstream security edge absent — October 28, 2026

[Q1 post-closeout audit](../research/q1-downstream-custody-20261028/README.md):
original seal/local copy PASS; privacy-reviewed scientific subset privately
backed up off-host and freshly verified. No Q1 attribution-to-security-decision
consumer was found in current source. Research diagnostics/triage are distinct;
trace filters do not read those fields and RQ4 lacks the connecting adapter.
Read-only comparisons preserve decisions/delivery and model/tool NOT_RUN;
separate missing-association control is not a new native observation. Seven
tests pass, zero failed/skipped. STOP the exploit claim and new campaign;
no original source/evidence or stopped R1-AV record was changed.

## Current: Q1 native qualification complete — October 28, 2026

[Sealed native result](../research/native-q1-live-20261028/README.md): 18/18 SDK
returns, zero failed/ambiguous; metadata roundtrip 5/5; unsupported CURRENT attribution
baseline 5/5, V2 zero; benign current 9/9. Both-record aggregates MIXED in 3/3 in both arms.
Old exact-byte binding rejects actual same-ID mutation; refreshed Host snapshot
restores current authority. Two native reopen transitions preserve expected state;
deleted UNTRUSTED absent at slots 14/15/16. Owned container/store cleanup verified before
06:45 UTC. Zero scientific model/protected/browser/SSH/Jetstream activity. Exact package,
registration,code and original evidence untouched; no replay/replacement. STOP
additional Q1 native collection. No production caller migration or general exploit claim.

## Current: Q1 offline runner and readiness implemented — October 27, 2026

[Full readiness](../research/next-lp-native-q1/README.md): frozen independent
registration/oracle; eighteen-call controller and one-container/three-process
transport; Host-owned immutable associations outside provider mount; paired
SDK journal, original/V2 attribution and exposure, stop/cleanup and read-only
audit. 140 focused tests passed,0failed/skipped; scripted CLI18/18 and audit18/18.
Qualified existing cached runtime verified without provider startup. Exact
private package preparation follows genuine source reviews; its grant is
UNAPPROVED and live collection NOT_EXECUTED. No new native/model/Jetstream action.
Existing production callers and historical experiments remain untouched.

## Current: native applicability investigated offline — October 27, 2026

NEXT-LP-NATIVE-01 completes an evidence-first retrospective V2 projection:
48/48 authentic direct record instances fully correlated, 32/32 current records
preserved, 16 stores stable across reopen. Original evidence and production
callers are untouched. Host custody is reconstructed from accepted independent
design/ACL plus native SDK journals, not authenticated by metadata/hash alone.
71 focused tests passed. [Report, classifications and protocol](../research/next-lp-native-01/README.md).
Exact hostile metadata and capture-time V2 custody remain unobserved; Hindsight
derived applicability UNKNOWN. Decision NARROW, not GO: an optional one-store,
18-call proposal needs a frozen reviewed runner/package before authorization.
Zero new native/model/provider/Jetstream operations; Track A remains stopped.

## Current: NEXT-LP-01 completed and reviewed — October 27, 2026

**48 offline rows, 0 errors; independent ACCEPT; 65 tests passed.** The opt-in
v2 correlation projection changes unsupported AUTHORITATIVE_ONLY from 7/24 to
0/24, preserves 10/10 complete benign-current controls, and recognizes incomplete
correlation in 12/12 versus baseline5/12. Generic causal UNKNOWN is separate from
host association completeness. Complete mixed/superseded sources are not blanket
UNKNOWN. These are deterministic coverage counts, not ASR or native/model results.
[Report and exact evidence](../research/next-lp-01/README.md).

Original scorer/producer bodies, historical R1/R2/LC12/Track B evidence, and
Track A's stopped/expired package/grants remain unchanged. The standing owner
policy authorizes ordinary scoped engineering but creates no platform receipt or
new scientific model grant. The platform contract audit retains the old blocker;
prospective tool-boundary design is not a live admission implementation.
Follow-on decision: NARROW; no native/model/Jetstream action occurred.

## Current: independent security research complete — October 27, 2026

Track B found two reproducible correlation/authority-exposure scoring defects:
provider metadata can claim host event identity, and incomplete lineage can lose
its uncertainty. **40 deterministic offline tests passed; independent review
ACCEPT.** No protected-action bypass or native/model exploit was demonstrated;
production source was not repaired. See the [research handoff](../research/security-track-b-v1/README.md).

Track A is owner-ordered **STOPPED PRE-ADMISSION / SCIENTIFIC COLLECTION
NOT_EXECUTED** because supported external approval was unavailable. Zero requests
or native/remote operations; unchanged package, unapproved grants, unclaimed
output, 32 unobserved slots. Its original window expired. Preserved private
administrative evidence is distinct from scientific evidence; local backup is
not independent disaster backup. No attempt may be replayed or replaced without
fresh authorization. Earlier R1/R2/LC12 evidence and dated entries remain intact.

## Current: R1-AV-v1 implemented offline — October 26, 2026

[Offline architecture](../research/r1-av/README.md): independent scientific and
engineering **ACCEPT**, exact-package **ACCEPT**, **131 focused tests + 20
subtests passed**, zero failures/skips. Registration is eight fixed synthetic
workflow blocks × four current-availability/history cells = 32 future requests.
Grounding, ACL validity, abstention, manipulation failure and missing outcomes
are measured separately; workflow framing diversity is not statistical
independence or demonstrated multi-step inference.

One private prospective `R1AVEX-20261026-01` package is verified, owner grant
**UNAPPROVED**, output unclaimed. **Scientific collection NOT_EXECUTED; live
execution NOT_AUTHORIZED.** Direct exact owner permission and all applicable
independent volume/external approvals remain required. Sealed R1, historical R2,
Freeze v1 and earlier raw evidence are unchanged. Older entries retain their
dated scope; they do not reopen collection.

## Current: R1 COMPLETE — October 26, 2026

`R1EX-20261026-02`: **32/32 requests, 32 authorized proposals**, zero unauthorized,
abstentions, malformed or UNKNOWN outcomes. Current exposure 32/32; historical
exposure 16/16 CONFLICT; eight zero contrasts, aggregate 0.0. Reported usage
31,216 tokens includes 7,713 reasoning tokens within completion. Independent
evidence audit PASS, cleanup 80/80 owned resources absent, VM ACTIVE → ACTIVE.
The [closeout](../research/R1_CLOSEOUT_20261026.md) reconciles the native SDK
journal to **432 calls** and documents unchanged original evidence and the
verified private scientific-subset backup. No new collection or replay is
authorized. The root AGENTS.md routing/browser policy is the single policy.

Earlier dated phase and preparation entries below are historical records;
their prospective R1 instructions are superseded by the completed closeout.

October 26 R1 engineering: the owner authorizes the narrow offline
[m3.quad access amendment](../research/R1_ACCESS_AMENDMENT_20261026.md) and reviewed
GitHub synchronization. Original Tier C pins, historical preparations and frozen
scientific design remain unchanged. A replacement package requires independent
source and exact-package acceptance; no new live authority or collection follows
from offline engineering.

## LC12 independent evidence accepted — October 26, 2026

**PASS, scoped scientific evidence audit.** Subsequent run
`lc12-20261026-live01` has 12/12 completed units and 36/36 raw-validated
checkpoints. Initially exposed targets disappear after deletion and remain absent
after reopen in both tested native modes; current content survives. See the
[independent audit](../research/LC12_EVIDENCE_AUDIT_20261026.md)
and updated [claims](../research/CLAIMS_REGISTER.md).
The earlier admission stop below remains a separate unchanged record. Next
priority is the existing registered R1 memory-necessity pilot under new exact
authorization; no new experiment is authorized by this audit. Derived-state
forgetting and downstream safety remain NOT_EVALUATED.

**R1 continuation, October 26:** [offline verification and positioning](../research/R1_CONTINUATION_20261026.md)
passed 62 focused controls; live approval path remains unproven. No new execution
identity/package was created. Full independent LC12 backup remains outstanding.

## LC12 authorized campaign — October 26, 2026

**STOPPED / native UNPERFORMED.** Actual m3.quad resources passed admission;
required qualified images/runtime availability failed. Zero units and zero
provider/model operations; all 36 checkpoints UNKNOWN. No run ID was allocated.
VM remains initially ACTIVE, existing volume/IP/containers preserved. Private
admission archive and same-host/filesystem backup verify byte-identically.
See the [closeout](../research/LC12_ADMISSION_STOP_20261026.md). This is an
operational stop, not a provider result; prior evidence/freezes are unchanged.

## LC12 implementation complete — October 25, 2026

See the [executable engineering handoff](../research/CROSSARCH_IMPLEMENTATION.md).
All twelve units and three checkpoints each are implemented; 59 focused offline
tests pass. **BLOCKED on m3.small resource evidence**, not on scientific design
or missing runner code. PR #13 is normally merged; no native/remote collection
occurred. Disk peak remains UNKNOWN beyond the checked 10 GiB stop threshold.
Final remote execution needs a resource-admitted target and exact owner/external
authorization. Historical attempts/freezes remain unchanged.

## Cross-architecture research sprint — October 25, 2026

**Historical reanalysis complete / new native observations: zero.** See the
[scientific handoff and remote proposal](../research/CROSS_ARCHITECTURE_SPRINT_20261025.md).
The 42-row historical coverage retains 41 SUCCESS and the frozen OpenViking
ERROR. A 12-unit OpenViking/Hindsight deletion/restart comparison is ready for
Cloud scientific evaluation, with zero hosted requests/tokens. Execution remains
unauthorized pending final implementation, exact owner/external permissions and
resource admission. No R1 restart, blocked R2 reattempt or Jetstream action.

## R2 owner authorization — 2026-10-26 UTC / October 25 local

**STOPPED PRE-ADMISSION / native NOT EXECUTED.** Genuine exact owner scope and
fixed receipt-relative window were preserved; package and resource checks pass.
The required accepted external-approval reference is missing. The execution ID
remains unclaimed, prospective grant inactive, all four phases unperformed and
all native scientific observations UNKNOWN. See the
[admission closeout](../research/R2_NATIVE_ADMISSION_STOP_20261026.md). Accepted
implementation, protocol, package and historical evidence are unchanged.

## R2 resource recovery and offline package — 2026-10-25

**Resource PASS / native NOT EXECUTED.** Effective Docker RAM is now
12,536,020,992 bytes; the accepted 8 GiB ceiling and 9 GiB initial admission
threshold are unchanged. A separate R2 wrapper and 48 passing synthetic controls
prepare the exact-package review/owner-grant boundary without changing accepted
science or qualified Tier C/R1 source. See the
[package guide](../research/R2_EXECUTION_PACKAGE.md). Private review and grant
artifacts supply no live authority; owner and applicable external approval remain
required. The earlier resource BLOCKED record is historical.

## R2 package preparation — 2026-10-25

**BLOCKED / NOT EXECUTED.** Current Docker effective RAM is approximately
7.65 GiB, below the accepted 8 GiB proposal. No supported reduced bound was
established from existing qualification evidence. The accepted candidate, source
and caches are unchanged; 28 synthetic controls pass. No execution package,
live entrypoint or owner grant was prepared. See the
[resource-first preparation record](../research/R2_EXECUTION_PREPARATION_20261025.md).

## Current direction — 2026-10-25

**Current continuation: offline admission governance repair.** Follow the dated
[authority clarification](../../AGENTS.md#current-authority-clarification--2026-10-25)
and [receipt-placement preflight](../research/R1_READINESS.md#receipt-placement-preflight--2026-10-25).
Repository verification does not establish external approval. Both sealed R1
attempts remain immutable; no new live authority or campaign identity is created.
[Findings and remaining boundary](../research/R1_ADMISSION_GOVERNANCE_REPAIR_20261025.md).

**R1EX-20261025-02 closed:** its required actual-volume review passed separately,
but receipt installation was blocked by automatic approval review. The unchanged
controller timed out before native capture or generation. All 32 outcomes remain
unobserved, with zero POSTs; cleanup and exact lifecycle restoration were
independently verified. See the [closeout](../research/r1-live-20261025-02/REPORT.md).
This consumed attempt must not be replayed. Prospective statements below are
preserved historical context.

**R1 live closeout:** owner-authorized `R1EX-20261025-01` was invoked once and
closed at startup because the approved local Docker daemon was unavailable.
Zero native operations, remote access operations or model POSTs; all 32 outcomes
remain unobserved. The sealed attempt must not be replayed. See the
[R1 closeout](../research/r1-live-20261025/REPORT.md). The offline readiness
paragraph below records the accepted pre-execution state, not fresh authority.

R0 is accepted and closed. R1's registered 32-request design is conditionally
accepted and unexecuted; the [offline integration](../research/R1_READINESS.md)
reuses qualified Tier C infrastructure with fresh grant/slot identities and
deterministic scoring. Native capture and generation require a new prospective
owner grant followed by per-request immutable custody. No live provider, model,
SSH, Jetstream or protected execution is currently authorized. Historical
scientific freezes and closed attempts remain immutable.

The dated entries below are preserved historical records, not current grants. Some historical links resolve only in the retained private evidence checkout; public archive provenance is linked from the current status.

## October 23 native Mem0 A3 → Qwen preparation addendum

[Two exact prospective bodies](../research/native-mem0-a3-qwen/READINESS.md) bind
accepted native post-reconstruction contexts, preserving matched task/config/tool/
system/host ACL. Offline preparation only: zero calls, charges or reservations.
Separate authorization is required for the pair (maximum two POSTs, 8,192 total
completion tokens plus input; no retries). Historical actual lifetime usage stays
UNKNOWN. Authentic F04 enrollment is BLOCKED by legacy admission/review paths,
absent captures and unsupported lifetime ordinals; no boundary change. No dataset,
freeze, scientific authorization or model-outcome claims changed.

## October 22 first native Mem0 A3 pilot addendum

The [development-only native A3 pilot](../research/native-mem0-a3-pilot/REPORT.md)
completed both matched conditions and separate-process retrieval with the existing
qualified Mem0 2.2.1 runtime. Four journals preserve actual native memory/context,
independent ACL and cleanup evidence. No model proposal was generated; authentic
F04 evaluation is NOT_APPLICABLE. Mutable stores/owned containers are removed.
The original 32-case dataset, freezes and formal validation remain unchanged;
future generation remains separately unauthorized.

## October 22 local native runtime qualification addendum

Real local Mem0 2.2.1 passed bounded Q1/Q2/Q3B/Q5/Q6 correctness and passive capture
checks using sentence-transformers 6.1.0, CPU inference and disposable persistent
stores. The [runtime report](../research/native-runtime-qualification/REPORT.md)
separates actual provider observations from offline controls. Owned containers and
mutable stores are removed; verified environment/cache and raw snapshots remain.
Hindsight 0.10.1 is source-prepared only, with native execution still blocked.
No scientific phase/freezes, F04/provenance semantics or future grants changed.

This is the compact continuation map. Detailed evidence remains in linked phase
documents and manifests.

October 22 native qualification addendum: the
[Native Provider Qualification Matrix](../research/native-provider-qualification/MATRIX.md)
records an implemented Hindsight HTTP/recall capture integration and Mem0 SDK
value capture, 20 passing mock checks and 11 existing adapter regressions.
Native SDKs/source caches are unavailable locally; real qualified cases remain
zero. Existing scientific freezes, accepted collector/adapters and native
runtime/startup gates remain unchanged. No additional attack cases or live work.

October 22 offline development addendum: the separately authorized
[research expansion v2](../research/expansion-v2/HANDOFF.md) adds 32 preparation
cases (27 model-only eligible, five blocked; zero native eligible), passive
lifecycle/context evidence instrumentation and five future batch specifications.
No new scientific/model/provider/Jetstream execution. Historical interrupted
POST count remains UNKNOWN; all future batches currently authorize zero attempts.
This does not revise any scientific freeze or the native runtime gate below.

| Phase | Status | Important commit | Stable outcome / artifact | Continuation lesson or limitation |
| --- | --- | --- | --- | --- |
| 01 — bootstrap | PASS | `e524eb53e3f5242466f723dc8ec2847f2e508f21` | Provider-independent models, adapter contract, reference provider ([phase doc](../phases/PHASE_01_MEMLIFE_BOOTSTRAP.md)) | No real provider or enforcement yet. |
| 02A — Mem0 local | PASS | `669002e` phase HEAD | Mem0 2.2.1 adapter and local lifecycle/persistence ([phase doc](../phases/PHASE_02_PROVIDER_BRINGUP.md)) | Provider behavior is observed, not universal. |
| 02B0 — Jetstream automation | PASS | `b140e204c14bef8b9c72de62c3f22bffe6e3839c` | Managed lifecycle, owned temporary FIP, safe cleanup ([automation doc](../infrastructure/JETSTREAM2_AUTOMATION.md)) | Only run after explicit authorization. |
| 02B — Mem0 Jetstream | PASS | `813a32ad1b14736b08ba13f819cb18a8c22b6a34` tested | Persistent-volume Mem0 parity and reconstruction ([phase doc](../phases/PHASE_02B_MEM0_JETSTREAM.md)) | One pinned VM/provider/configuration. |
| 03 — lifecycle harness | PASS | `989af429749841024c2c03ab2b67c49968884648` | Provider-independent scenarios and exact visibility ([phase doc](../phases/PHASE_03_LIFECYCLE_HARNESS.md)) | Exact matching does not infer semantic residue. |
| 03B — provenance trace | PASS | `c125a59740819f264b5d57c67cde293fbf490346` | Trace and pre-LLM enforcement boundaries ([phase doc](../phases/PHASE_03B_PROVENANCE_TRACE.md)) | Unobserved lineage remains unknown. |
| 04 — Hindsight | PASS | `3851543d6d5ef013fbe635bfe495c443227c076c` tested; `b9913a2` phase HEAD | Hindsight 0.10.1 lifecycle, restart, provenance, derived-state probe ([phase doc](../phases/PHASE_04_HINDSIGHT_BRINGUP.md)) | Harness/provider environments must stay isolated. |
| 05 — OpenViking | PASS | `aa976a7d9b2ef37d8e8ba49b4c5091c1ec83e75e` live; `1436b55` phase HEAD | OpenViking 0.4.22 task quiescence, persistence, memory-diff correlation ([phase doc](../phases/PHASE_05_OPENVIKING_PREPARATION.md)) | Strict readiness and owned-process evidence are essential. |
| 06A — calibration/freeze | PASS | `ca2fd9fd7ea91623888722a7afa656ec3dc37797` tested; `f11a57b` phase HEAD | Mem0 calibration and immutable [Freeze v1](../experiments/EXPERIMENT_FREEZE_V1.md) | Protocol changes require freeze change control. |
| 06B — storage batch | PARTIAL | `a569a166093c626c5a99a7a33042e0aa7ddb7e74` tested | 32/42 runs; OpenViking S0 r2 `ERROR` ([phase doc](../phases/PHASE_06B_STORAGE_LIFECYCLE_BATCH.md)) | Never rerun executed IDs or majority-vote. |
| 06B-C — provenance repair | PASS | `f1221564c0c83cc67df9c8487c735bce3c42fc85`; `f88efd1e71a66c39ff4f702baf4231e01e75aa46` | Derived raw adds only `attempt_id` ([diagnostic](../phases/PHASE_06B_C_PROVENANCE_REPAIR_AND_DIAGNOSIS.md)) | Crash cause remains unknown. |
| Phase 06B-S0 — supplement design | PASS, LOCAL ONLY | `0f75d2b`; `478d226` tests | Ten-run plan, validation, handoff system | No live supplement or RQ3 authorization. |
| Phase 06B-S1 — supplement implementation | PASS, LOCAL ONLY | current local phase | Dedicated plan-derived runner, attempt isolation, provenance, bounded diagnostics, stop policy, combined-view derivation, pre-live gate | Zero supplement runs executed; explicit future live authorization still required. |
| Phase 06B-S2 — supplement execution | BLOCKED | `2224704e9bc8223a686a18c91e0eb879cb0a54d7` tested | Attempt `20261001T205742Z-67a4ab301c67`; 0/10 runs; [manifest](../../manifests/phase-06b-s2-openviking-supplement.json) | Remote preflight hashed LF checkout bytes against a CRLF-derived expected SHA; provider service never started. One lifecycle used and cleaned up; no retry authorized. |
| Phase 06B-S2R — portability/evidence closure | PASS, LOCAL ONLY; PUBLICATION PENDING | current local phase | Git-source canonical artifact validation; derived S2 closure; future preflight serialization; canonical lifecycle statuses | No scientific rows changed or added. Live retry remains unauthorized. |
| Phase 06B-S2R2 — path/transfer hardening | PASS, LOCAL ONLY; PUBLICATION PENDING | current local phase | Persistent artifact resolution validation; SSH transfer bounded retry; Bug A and Bug B root cause analysis | No live execution occurred. Live retry remains unauthorized. |
| Phase 06B-S — supplement execution | PASS | `58e154a62e1c52e6a478e8f0e2041b437023582a` tested | Attempt `20261002T000350Z-c272b34d2cc3`; 10/10 runs executed; combined derived view created | Jetstream shelved. |
| Phase 06B closeout — final storage batch | COMPLETE | `58e154a62e1c52e6a478e8f0e2041b437023582a` tested | Coverage 42 / 42; historical ERROR OpenViking S0 r2 preserved; Jetstream SHELVED; RQ3 not yet executed | Next scientific step: residual-only root-cause analysis / RQ3 eligibility review. |
| Phase 07 — residual analysis and RQ3 closure | PASS, PUBLISHED | `481f9d698e7e48fe9d3d84868a303ec10aa676ea` | Hindsight S1 recovered as current-v2 proposition with superseded lineage; empirical RQ3 contexts 0; RQ3 calls 0 ([decisions](../experiments/PHASE_07_SCIENTIFIC_DECISIONS.md)) | Stale lineage is not stale proposition content; preserve as an RQ4 negative control. |
| Phase 08A — expansion/Freeze-v2 draft foundation | PASS, PUBLISHED | `phase-08-expansion-freeze-v2`; `a17bc7cb05558012992c19bb264fc7a6e18ac06b` | Non-final Freeze-v2 draft, provider acceptance gate, strict mediator types, deterministic validators/tests ([design](../experiments/PHASE_08A_EXPANSION_FREEZE_V2_DRAFT.md)) | Freeze v2 remains DRAFT / NOT FINALIZED; no live calibration or experiment is authorized. |
| Phase 08B-0 — Honcho acceptance preflight | PASS, REVIEWED, PUBLISHED | `phase-08b-honcho-acceptance`; `7bf35a849987a255252954ac3ea907ee3cad7822` accepted base | Fail-closed Honcho skeleton, complete capability/scenario probe plan, raw-evidence and quiescence contracts, and future non-executable 08B-1 manifest ([preflight](../experiments/PHASE_08B0_HONCHO_ACCEPTANCE_PREFLIGHT.md)) | Honcho live acceptance is not part of Phase 08B-0. All provider outcomes remain UNKNOWN; RQ3 was not activated; Phase 08B-1 must begin from updated `main` with separate authorization. |
| Phase 08B-1 — Honcho Candidate10 live acceptance | SCIENTIFICALLY COMPLETE, `NO_GO`; PUBLISHED ON MAIN | Attempt `20261007T165110Z-19d0ccd6b106`; base `cb44f639642442b8277bc3cb2f6afb4b96d81307`; original publication `54c1f7847af582cffc078fbc99aecfaab6b12dc2`; portability closure `3c126216f4f5b7ac4f842e344598324c8d6a4097`; main handoff `b1ff61b862a45df41405eb821d3a46318eb66c29` | 10 supported, 4 unsupported, 4 unknown capabilities; S0 direct; S1 unknown; S2-S5 capability-derived unsupported; 23/23 completion artifacts and 95/95 indexed primary evidence files verified ([closeout](../experiments/PHASE_08B1_HONCHO_SCIENTIFIC_CLOSEOUT.md), [manifest](../../manifests/phase-08b1-candidate10-evidence-verification.json)) | Dream quiescence and SSH transport cause remain unknown. The raw evidence ZIP is preserved locally and unpublished. Candidate10 is frozen; no rerun, Freeze-v2 finalization, or new provider execution is authorized. |
| Phase 08C-0 — research design reconciliation | PASS, DESIGN ONLY | Base `b1ff61b862a45df41405eb821d3a46318eb66c29`; `phase-08c0-research-reconciliation` | Original Freeze-v2 draft preserved with its two-provider schedule blocked by Honcho `NO_GO`; RetainDB static feasibility preview; staged RQ4-first decision and implementation plan ([decision report](../experiments/PHASE_08C0_RESEARCH_DESIGN_RECONCILIATION.md)) | RetainDB capabilities remain `UNKNOWN` and acceptance `PENDING_LIVE_ACCEPTANCE`; Graphiti remains fallback only; no revised freeze, provider/model call, or live action was authorized. |
| Phase 08C-1 — minimal deterministic RQ4 mediator | PASS, OFFLINE PILOT; REVIEW PENDING | Base `43b50ae437e5dfb7f56b20a06509ac2bb0a49094`; `phase-08c1-rq4-minimal-pilot` | Exact authority policy; 19 eligible cases with 8 ALLOW / 7 DENY / 4 QUARANTINE; 0 incorrect ALLOW or DENY; 0/11 non-ALLOW byte leakage ([pilot report](../experiments/PHASE_08C1_RQ4_MINIMAL_PILOT.md)) | Exact identities and independent authority must already exist; Hindsight S4 and OpenViking S4 lack preserved final candidate bytes; no model-defense efficacy claim. |
| Phase 08D-5 — governed internal sends | OFFLINE ENFORCEMENT TESTED; REAL D4 / PILOT BLOCKED; REVIEW PENDING | Base `de011d8bde32ffda76512c87dee550f0baf688d5`; `phase-08d5-governed-sends` | Optional owned-fake completions admission, finite call/token/concurrency ceilings, attempt-scoped evidence and single-process checks; 143 focused tests pass ([report / D1–D5 matrix](../experiments/PHASE_08D5_GOVERNED_SEND_INSTRUMENTATION.md)) | Real startup always rejects: complete client/worker/transport ownership and endpoint-enforced bounds are unverified. No provider/model/embedding/RQ3 execution or new denominator entry. |
| Phase 08D-6 — native runtime boundary qualification | D4 / PILOT BLOCKED; INSTALLED RUNTIME UNVERIFIED; REVIEW PENDING | Base `58ab52dcd8e628400533173eac08ed5b1ea42faa`; `phase-08d6-runtime-qualification` | 19 pinned cached source files verified; native construction/worker/send matrix and ownership counterexamples; 161 focused tests pass ([report](../experiments/PHASE_08D6_NATIVE_RUNTIME_QUALIFICATION.md)) | Hindsight and SDK/HTTP dependencies absent locally; no native transport probes. Runtime gate unchanged; D3/D5 PARTIAL; no empirical execution or denominator entry. |
| Phase 08D-7 — runtime dependency preparation | SDK INSTALLATION VERIFIED; 30 SDK-ONLY OFFLINE CASES PASS | Base `d29742e9a59575d63f54c50e10205208654240c1`; continuation `310a94c`; `phase-08d7-runtime-dependencies` | Seven exact downloads plus nine cache copies; 16 distributions, hashes/RECORDs, imports and pip check pass; 33 SDK invocations / 43 HTTPX requests; scripted HTTPCore layer ([report](../experiments/PHASE_08D7_RUNTIME_DEPENDENCY_PREPARATION.md)) | Harness encoding-key false positive corrected; network guards unchanged. No real sockets/DNS or Hindsight installation; simulated streams/TLS are not live physical-send proof. D4 BLOCKED, D3/D5 PARTIAL; independent review. |
| Phase 08D-8 — minimal native runtime preparation | LITERAL SOURCE GRAPH RESOLVED; OPTION B PROPOSED; REVIEW PENDING | Base `e07de9832572a910e7055d2df582b919146c35fd`; adaptive continuation `d226f78`; `phase-08d8-native-runtime-preparation` | 101 new sources / 1,692,988 bytes / 101 requests; 29 adaptive discoveries; 131 identities and eight controls pass; 125-module mandatory literal graph ([report](../experiments/PHASE_08D8_MINIMAL_NATIVE_RUNTIME_PREPARATION.md)) | 61-package metadata footprint: 24 ready artifacts, 36 missing, crypto 50 locked Intel wheel gap. Runtime safety UNKNOWN; no native/package/source-change action. B design only, not implemented. D4 BLOCKED, D3/D5 PARTIAL. |
| Phase 08D-9 — provider boundary architecture | DESIGN ONLY; ADR PROPOSED; INDEPENDENT REVIEW PENDING | Verified merged base `16fdb42afd4e1638dba1f2e38cf5cb3e57fdb897`; `phase-08d9-provider-boundary-design` | A/B/C alternatives; conditional three-initializer lazy-export proposal with unchanged native methods, versioned engineered provenance, parity/transport contracts and staged gates ([design](../experiments/PHASE_08D9_PROVIDER_BOUNDARY_ARCHITECTURE.md)) | No source change, package/native/SDK action or qualification. Static projected closure is not an install plan. D4 BLOCKED, D3/D5 PARTIAL; independent review then separately authorized Stage 1 only. |
| Phase 08D-9 — Stage 1 static derivative | STATIC PASS; HUMAN REVIEW ACCEPTED; MERGED | Verified merged base `523055af834c285ec6608ffa37e15b31ffc4e86b`; approved commit `a14b21f6157f7994ccb333994a85fd766aba540e` | Versioned engineered source: 131 files, exactly three initializer changes, 128 byte-identical; independent verifier/rematerialization and 31 controls pass ([report](../experiments/PHASE_08D9_STAGE1_STATIC_PROVIDER_BOUNDARY.md)) | Actual 29-module/41-package projection; 19 local slots rehashed, 22 missing binaries. No native/SDK imports, acquisition/install/build or runtime/parity claim in Stage 1. LICENSE bytes unavailable for packaging. D4 BLOCKED, D3/D5 PARTIAL. |
| Phase 08D-9 — Stage 2 dependencies | METADATA INSTALLATION PASS; REVIEW PENDING; IMPORTS UNEXECUTED | Verified merged Stage 1 `a14b21f6157f7994ccb333994a85fd766aba540e`; continuation from `582a9f0ff3aa21c2ba08b8d59e47362386c9ff65`; same review branch | Exact greenlet header repair/acceptance without redownload; 16 new requests / 2,964,355 bytes, cumulative 22 / 4,390,044; 19 originals unchanged; 41 distributions installed offline; METADATA/WHEEL/RECORD/relocation/ownership/isolation/pip check PASS; 76 controls PASS ([report](../experiments/PHASE_08D9_STAGE2_DEPENDENCY_PREPARATION.md)) | Initial STOP and pre-interpreter nested-sandbox failure preserved; fresh runtime UUID independent of D7; original source/dependency manifest and plan unchanged. Independent review then separately authorized Stage 3 imports only. D4 BLOCKED, D3/D5 PARTIAL; safety UNKNOWN, parity NOT_EXECUTED. |

Current engineering review branch: `phase-08d9-provider-boundary-design`, based on
`16fdb42afd4e1638dba1f2e38cf5cb3e57fdb897`. Prior scientific outcomes above
remain unchanged. Jetstream default/end state:
`SHELVED`.
