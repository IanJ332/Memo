# MEMO research contribution and scope

## Motivation and evolution

Persistent memory gives agents access to useful evidence across sessions. Old
preferences, superseded records and lower-trust instructions can remain
retrievable after their authority changes. Retrieval ranks relevance. The
application still needs current permission for the effect it is about to commit.
The [literature review](literature/LITERATURE_REVIEW.md) grounds this problem
in prior work on stale authority, memory poisoning and complete mediation.

MEMO began by asking what native provider surfaces expose after lifecycle
transitions. Capability differences and incomplete lineage made broad claims
about deletion and enforcement untenable. R1 separated exposed context from
authorized native proposals and recorded zero unauthorized proposals. LC12
observed target nonvisibility after deletion and restart on qualified surfaces.
Native Q1 measured when provider-carried metadata could be mistaken for Host
authority, then verified a stricter exact-byte association. Its follow-up found
no downstream enforcement consumer in that historical path. These are distinct
findings. The final NLIP study used a Host-controlled admission boundary and
an independent authorization gate that could be audited through a committed
synthetic effect. [Historical experiments](../data/historical/README.md)

## Final questions and methodology

| Question | Evidence and outcome |
| --- | --- |
| Can a Host-owned exact-record binding admit current operational context and withhold invalid authority while preserving ordinary references? | The nine-case deterministic oracle checks current, revoked, superseded, missing, stale and ambiguous bindings. The optional Lean replay compares 19 admission decisions with Python and the independent oracle. |
| Does enabling Memory Admission change authority exposure or utility for the tested native model requests? | A frozen 24-slot, four-case, within-case paired OFF/ON design controls the registered model, task and Host policy. Exposure among invalid cases fell from 6/6 to 0/6. Benign completion stayed 6/6 in both arms. One abstention became authorized completion. |
| How do proposals, current-policy authorization and committed effects differ? | Both final-study arms use the same independent Host gate and observed zero unauthorized proposals and deliveries. The separate scripted course demo varies the Host gate and observes ineligible synthetic sink effects drop from 2/2 to 0/2. These populations answer different questions. |

The [frozen proposal](../docs/research/nlip-final-eval/proposal-v1.json) fixes
the slots and run order. The Host supplies labeled fixture authority and
the independent current recipient policy. The analysis preserves valid
abstention, structurally valid proposals, policy outcomes, actual delivery,
and unknown or failed evidence where applicable. Token usage is
provider-reported. Admission time excludes inference. Evidence is sealed
per slot, with body digests, state and accounting records.
[Dataset and analysis](../data/experiments/final-evaluation/)

## What the artifact contributes

The contribution is a scoped NLIP application and a reproducible measurement
design that separates authority exposure, proposals, authorization and local
effects. Its [architecture and threat model](ARCHITECTURE.md) explain where
those are enforced and audited. The [novelty comparison](literature/NOVELTY_COMPARISON.md)
qualifies the overlap with published revocation, provenance, memory filtering
and reference-monitor work. The [claims map](../paper/claims-to-evidence.md)
distinguishes present findings from historical test and compatibility receipts.

## Limitations

The final inference population covers one model and four synthetic cases with
shared templates. The Host gate is active throughout, so equal zero realized
delivery counts cannot establish incremental prevention. The independent Host,
identity provider and storage integrity are assumptions. The local SQLite
transaction covers a synthetic sink, with no tested guarantee for external
delivery, distributed current policy, cross-provider lineage, semantic
forgetting or a compromised Host. Lean proves the modeled rules. The finite
comparison covers only the checked admission decisions. The earlier native
compatibility raw files are unavailable locally. The [course rubric](../docs/course/COMPLIANCE.md) is verified.
Instructor approval, full attack-suite evaluation and external interoperability remain unverified.
