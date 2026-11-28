# Paper claims and evidence

| Claim | Evidence | Scope |
| --- | --- | --- |
| 1,214 distinct test IDs, 1,195 passed, 19 skipped/blocked, zero final failures. 1,207 application/dependency/unit/contract IDs and seven native IDs. | [Tests](../docs/course/delivery-v1/tests.json), [audit](../docs/course/delivery-v1/qualification/evidence-audit.json) | Several historical revisions and runs. |
| 99 wire cases, 19 exact wheels, five demo scenarios, 22 requests including 16 report requests, 2/2 versus 0/2 unauthorized, 4/4 eligible per arm. | [Wire](../docs/course/delivery-v1/wire.json), [lock](../requirements/nlip-minimum-macos-py312.lock), [clean reproduction](../docs/course/delivery-v1/clean-reproduction.json), [demo](../data/experiments/host-gate-demo/receipt.json) | Cached Intel macOS, local HTTP, scripted adapter and zero external deliveries. |
| 12 processes, 120 warmups, 1,200 measured, 1,320 total, zero failures, 300 measured per cell, 10 warmups and two 50-request batches per process. Notes 256/4,096 bytes, bodies 721/4,561 bytes. | [Performance receipt and 15 raw hashes](../docs/course/delivery-v1/performance.json), [raw attempts](../results/nlip_d_minimum_pilot_v1/), [definitions](../data/experiments/performance/README.md) | Historical Host-gate treatment and shared Intel macOS 15.7.4, CPython 3.12.8, i9-9880H, 8 physical and 16 logical cores, 16 GiB RAM. |
| Table 1 p50/p95, six paired differences, 127.0–157.7 requests/s, serialization 37.2–64.1 µs, session 57.8–64.3 µs, ON security 25.6/27.3 µs. | [Performance summary and raw inputs](../docs/course/delivery-v1/performance.json) | Nearest rank and three paired processes per size; component spans overlap. |
| Option A 16 families split 4/12, two transitions, two traffic classes and two arms, 48 planned pairs, 96 planned observations, 32 development and 128 total ceiling, zero held-out executions. | [Historical protocol](../data/historical/option-a-protocol.json), [claim Q16](../docs/course/delivery-v1/qualification/claims-evidence.csv) | Separate, unfrozen design. |
| Nine admission cases, 27 executions and 19 independent decisions. | [Fixture and oracle](../data/fixtures/), [service](../data/experiments/deterministic-admission/service.json) | Deterministic synthetic evidence. |
| Lean proof scope and 19 comparisons with zero disagreements. | [Pilot](../formal/lean/README.md), [replay](../data/experiments/lean-conformance/conformance.txt) | Finite I1 replay; I2/I3 are abstract properties. |
| Two native ON proposals and authorized deliveries, 1,136 tokens, 13-member seal. | [Receipt](../data/experiments/native-compatibility/receipt.json) | Historical result; raw compatibility evidence unavailable locally. |
| 24 slots, 12 pairs, invalid authority exposure 6/12 to 0/12 or 6/6 to 0/6 within invalid cases, benign completion 6/6 each, no unauthorized proposals or deliveries, one paired abstention to completion. | [24 rows](../data/experiments/final-evaluation/dataset.csv), [summary and pairs](../data/experiments/final-evaluation/summary.json) | Four synthetic cases, one model, mandatory Host gate both arms. |
| 13,753 tokens (6,907 OFF, 6,846 ON), admission medians 0.0116/0.0183 ms. | [Final summary](../data/experiments/final-evaluation/summary.json) | Provider-reported tokens and admission-only timing. |
| Five main pages, six total. | [PDF inspection](pdf-inspection.json), [build](../REPRODUCE.md#paper) | Verified handout page and format limits. |

The handoff source SHA-256 is
`b1cf3ac8fa101507253c5a173dfd1065674c3aca79c05fb15dfb9b4213c91435`.
The handoff PDF rebuilt byte-for-byte as
`327dd59d43d9621be900601b0c07d837364f33a03b01350e36f688852aac67b6`.
The current edition fixes stale discussion describing the final comparison as
unexecuted, distinguishes the two OFF conditions and records the paired
transition. Both handoff originals remain preserved privately.

## External citations and manuscript lineage

The [verified registry](../research/literature/PAPER_REGISTRY.csv) records the
title, authors, publication status, stable identity, source and artifact
availability for each retained work. The manuscript's 18 keys resolve to
the [canonical bibliography](../research/literature/REFERENCES.bib).
Revocation, current-value accuracy, stored-versus-used memory, tool-selection
risks, lineage-aware policy and complete mediation are cited as prior art.
The [novelty comparison](../research/literature/NOVELTY_COMPARISON.md) bounds
the contribution to the integrated NLIP setting and its evidence.
The earlier paper at integration commit `ce2ed3c4` remains a distinct version.
The scientific populations, numerical denominators, and frozen study bytes
are unchanged by the academic citation and architecture edits.
