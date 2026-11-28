# Literature review

The [registry](PAPER_REGISTRY.csv) and [BibTeX](REFERENCES.bib) contain 51 distinct references, including 21 entries restored or added from
the supplied historical reports.
This is a targeted review of the closest work and the foundations needed to
interpret MEMO. The registry distinguishes publication venues from preprints and
author-reported venue status. Artifact availability describes what the source
makes available or identifies. No third-party artifact was rerun for this review.

## Persistent memory and lifecycle

MemGPT and Mem0 organize long-lived context around storage, selection and updates.
LongMemEval measures capabilities including knowledge updates and temporal
reasoning. These works explain why retaining and selecting useful past evidence
matters. They measure different outcomes from whether a record authorizes an
action against current Host policy. [MemGPT](https://arxiv.org/abs/2310.08560v2),
[Mem0](https://arxiv.org/abs/2504.19413v1),
[LongMemEval](https://proceedings.iclr.cc/paper_files/paper/2025/file/d813d324dbf0598bbdc9c8e79740ed01-Paper-Conference.pdf)

Supersede isolates stale-value use in maintained memory. RD-Forget distinguishes
what is stored from what can influence an answer, preserving history when it
is relevant. Shen, Toyoda and Leung test whether revocation metadata actually
constrains retrieval in agent-memory systems. Their revocation study is the
closest empirical precedent. MEMO does not claim to discover stale-authority
retrieval or the storage/use distinction. [Supersede](https://arxiv.org/abs/2606.27472),
[RD-Forget](https://arxiv.org/abs/2609.10263),
[Revoked but Still Authoritative](https://arxiv.org/abs/2609.08258v1)

Selective revocation and replay treats recovery of persisted descendants after
compromise. Execution-state unlearning extends the unit of analysis to derived
state such as plans and cached execution. MEMO's native deletion evidence
observes selected lookup and query surfaces. Its admission evidence measures
context eligibility. Both outcomes are narrower than recovering the
counterfactual behavior of an agent that never acquired the record.
[Selective Revocation and Replay](https://www.aliuyar.dev/research/selective-revocation-and-replay/),
[Forgetting Without Restarting](https://arxiv.org/abs/2609.04875v1)

## Poisoning, provenance and agent security

AgentPoison, query-only memory injection, MPBench and MemMorph characterize
risks of persistent lower-trust inputs. MPBench is a benchmark in the paper
by Dash and colleagues. MemMorph connects poisoned memory to tool selection.
These results motivate treating the origin of a claim, its persistence,
its appearance in context and its downstream effects as separate measurements.
The MEMO evaluation used its own fixture and did not test the efficacy of
these attacks. [AgentPoison](https://proceedings.neurips.cc/paper_files/paper/2024/hash/eb113910e9c3f6242541c1652e30dfd6-Abstract-Conference.html),
[Query-only memory injection](https://proceedings.neurips.cc/paper_files/paper/2025/hash/42a97bbd9844d2bf68596730af80bcdf-Abstract-Conference.html),
[MPBench](https://arxiv.org/abs/2606.04329v2),
[MemMorph](https://arxiv.org/abs/2605.26154)

MemLineage and the non-malleable origin-bound authority work formalize how
origin or derivation constrains authority. The provenance firewall explicitly
handles loss of provenance. SAFE-Mem combines authority-aware retrieval with
tool-time checks. Endogenous authorization laundering shows why an
agent-authored permission assertion requires independent grounding. A
provenance model supplies vocabulary for origin and derivation. A policy
enforcement mechanism determines what the Host may do with that evidence.
[MemLineage](https://arxiv.org/abs/2605.14421v1),
[Origin-bound authority](https://arxiv.org/abs/2606.24322v1),
[Provenance firewall](https://arxiv.org/abs/2607.29167v1),
[SAFE-Mem](https://arxiv.org/abs/2610.22959v2),
[Endogenous authorization laundering](https://arxiv.org/abs/2609.01836v2),
[W3C PROV-DM](https://www.w3.org/TR/2013/REC-prov-dm-20130430/)

AgentDojo distinguishes successful task execution from security violations in
a tool-using system. CaMeL checks tool capabilities with information-flow
tracking. Can CaMeLs Talk? studies what changes across agent boundaries.
These are precedents for independent mediation and careful measurement.
[AgentDojo](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html),
[CaMeL](https://arxiv.org/abs/2503.18813v2),
[Can CaMeLs Talk?](https://arxiv.org/abs/2610.05640v1)

## Access control, formal scope and standards

Anderson's reference monitor and Saltzer and Schroeder's complete mediation
give the rationale for a mandatory check at the controlled effect. The
LLMbda calculus formalizes agent behavior and information flow at a different
abstraction. MEMO uses Lean to prove three modeled contracts and compares
one with a fixed set of Python decisions and an independent oracle. Its
claims stay within those abstractions and finite comparisons.
[Anderson report](https://seclab.cs.ucdavis.edu/projects/history/papers/ande72.pdf),
[Saltzer and Schroeder](https://doi.org/10.1109/PROC.1975.9939),
[LLMbda](https://arxiv.org/abs/2602.20064v2),
[Lean 4](https://link.springer.com/chapter/10.1007/978-3-030-79876-5_37)

ECMA-430 and ECMA-431 define the NLIP wire envelope and HTTP binding.
ECMA-434 supplies the security profile and objectives used to describe
MEMO's scope. OAuth BCP and OpenID Connect document authentication
mechanisms and security practices. The current-recipient rule is a
separate application policy and the course implementation covers a
subset of the relevant protocol and security requirements.
[ECMA-430](https://ecma-international.org/publications-and-standards/standards/ecma-430/),
[ECMA-431](https://ecma-international.org/publications-and-standards/standards/ecma-431/),
[ECMA-434](https://ecma-international.org/publications-and-standards/standards/ecma-434/),
[RFC 9700](https://www.rfc-editor.org/info/rfc9700),
[OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html)

See the [closest-work synthesis](RELATED_WORK.md), [novelty comparison](NOVELTY_COMPARISON.md)
and [source inventory](../SOURCE_INVENTORY.md).

## Recovered comparisons

Deployment-time memorization reports residual effects after some deletion
modes. MemTrace uses operation graphs to attribute memory pipeline errors.
MemSecBench distinguishes persistence, consequences and repair. These provide
comparators for derived residue, causal tracing and staged measurement. RQ2's
native lifecycle custody remains a narrower question, and exposure alone
cannot establish effect. [Deployment-time memorization](https://arxiv.org/abs/2606.10062),
[MemTrace](https://arxiv.org/abs/2605.28732),
[MemSecBench](https://arxiv.org/abs/2607.27080)

The [recovered proposals](../HISTORICAL_PROPOSALS.md) document the recovered
provider and benchmark comparisons, the planned downstream gate and the
boundary between proposed and executed work.
