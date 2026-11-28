# Recovered historical research proposals

The recovered reports describe the research choices that preceded the final
NLIP artifact. Plans, suggested controls, and estimated costs below are
historical design material. Observed results remain in the
[historical study index](../data/historical/README.md) and
[data manifest](../DATA_MANIFEST.json).

| Original source | SHA-256 | Recovered contribution |
| --- | --- | --- |
| deep-research-report (2).md | `5458377ea8cc543f59c5ecb534108cb7467b0a8b5b218fbde7b17381a96c3b83` | Separated semantic correction, supersession, invalidation, hard deletion and durable forgetting. Proposed a Host authority ledger, native-provider adapters and independent exposure, decision and effect measurements. |
| deep-research-report (3).md | `0e0e0ec73600800a0ee46298a776070fa0e075a8b43f5627e58fabeb4f277b72` | Recorded the novelty shift away from stale retrieval, generic poisoning and generic root-cause tracing. Proposed a retrieval-first calibration and a narrow downstream funnel. |
| deep-research-report (4).md | `0f606e5c5a525ec928d94e389199d40ec0af50506859d43f9e7b6ed190904afb` | Proposed a separately frozen provider extension, a lineage-aware mediator, mixed-lineage positive controls, and an explicit gate on downstream work. |

## Design choices retained in the research record

- **Provider lifecycle.** RQ1 asked which current and obsolete records stay
  visible after native lifecycle events. RQ2 asked which source, derived,
  retrieval or recovery edge accounts for a residual. The draft separates
  raw storage, ordinary retrieval and delivered model context. Unsupported
  native operations retain their own status. Provider-native derivation and
  controlled synthetic derivation serve different evidence roles.
- **Downstream conditions.** RQ3 separated exposure from model decisions and
  consequential actions. The literature report proposed native capture before
  any downstream sample. It treated qualitative Mem0 calibration as a
  measurement check. Its multi-model and estimated call-budget figures are
  planning values. The executed R1 and R1-AV records retain their own scope.
- **Authority and utility.** RQ4 proposed checking provenance and authority
  independently. A retrieved record can have mixed historical ancestry and
  still carry a separately verified current binding. The synthetic cohort
  design contrasted valid current records, invalid descendants and missing
  lineage. It separated accuracy, eligible task preservation, and added
  latency. The proposed 500-case and up-to-200-episode cohorts are not
  completed results. Generic pipeline tracing was folded into the measurement
  design rather than presented as an independent novelty claim.
- **Provider expansion.** The report proposed Honcho and conditionally
  RetainDB Server, with Graphiti as fallback. It called for preserving
  Freeze v1 and qualifying new providers under a separate freeze. Candidate10
  remained NO_GO, RetainDB remained pending and Graphiti remained a fallback.
  The five-provider design is historical.
- **Null and corrective evidence.** The Hindsight negative control was meant
  to recognize correct native propagation on qualified surfaces. A visible
  stale candidate cannot alone establish model influence or an unauthorized
  effect. Later Q1 attribution results, the absent downstream consumer and
  final NLIP gate comparison remain separate evidence populations.

The original literature report declares **23 retained papers** and points
to a separate `LITERATURE_AND_REPRODUCTION_MAP_2026.md`. The three recovered
reports identify core works and name part of the broader set. They do not
enumerate the 23 entries as a complete checklist. The expanded
[reference registry](literature/PAPER_REGISTRY.csv) deduplicates the
identifiable papers against the existing 30 rows and adds relevant works
from the provider-expansion report. The unidentified temporal-conflict
and foundational items in report (3) cannot be assigned unique paper
identities from its descriptions alone. The newly registered STALE paper
and PROV-O recommendation are independently named in report (4).

The scholarly comparisons recover the original limitations without
republishing raw reports. Deployment-time memorization tests derived
residue, MemTrace attributes memory-pipeline errors, and MemSecBench
distinguishes persistence from downstream consequences and repair.
Cedar and Zanzibar are design analogies for explicit or consistent
authorization. None establishes MEMO's specific outcome rates.
[Deployment-time memorization](https://arxiv.org/abs/2606.10062),
[MemTrace](https://arxiv.org/abs/2605.28732),
[MemSecBench](https://arxiv.org/abs/2607.27080),
[Cedar](https://arxiv.org/abs/2403.04651),
[Zanzibar](https://www.usenix.org/conference/atc19/presentation/pang)

## Identifiable literature report crosswalk

| Report (3) inventory | Registry keys |
| --- | --- |
| Nine already in the 30-entry registry | revoked, supersede, rdforget, mpbench, memmorph, agentpoison, camel, stateunlearning, mem0 |
| Ten identifiable additions | deploymentmemorization, memtrace, memora, memsecbench, hindsight, agentzeromemory, memoryagentbench, memoryprm, himpo, poisonedrag |
| Remaining selection details | The report gives subject descriptions for several works and points to its unavailable separate evidence matrix. Methodological overlap with the existing registry does not establish a particular citation identity. |

The expansion report supplies independently named provenance, memory,
authorization, and guidance references. Its provider projects are linked
from the [provider design reconciliation](../docs/experiments/PHASE_08C0_RESEARCH_DESIGN_RECONCILIATION.md).
