# Data and evidence

[DATA_MANIFEST.json](../DATA_MANIFEST.json) records the historical release's
source identities, counts, measurement units, public scope, and reproduction
paths. Frozen inputs stay at their functional locations.
The [v2 candidate manifest](../DATA_MANIFEST.v2-candidate.json) binds the saved
outcome and timing files separately from the historical release.

| Directory | Contents |
| --- | --- |
| [fixtures](fixtures/) | Frozen fixture, oracle and proposal index. |
| [deterministic-admission](experiments/deterministic-admission/) | Original service and reproduced authenticated HTTP receipts. |
| [host-gate-demo](experiments/host-gate-demo/) | Scripted request and cleanup receipt. |
| [native-compatibility](experiments/native-compatibility/) | Historical receipt and seal reference. |
| [final-evaluation](experiments/final-evaluation/) | Verified 24-slot projection, CSV, arm and case summaries, all 12 pairs, and lifecycle receipt (`nlip-final-eval-v1`). |
| [nlip-v2-e2e](experiments/nlip-v2-e2e/) | Windows loopback comparison of six configuration bundles across 40 scenarios (240 episodes, zero model calls), plus 12 separate timing replicates totaling 600 measured HTTP requests and 60 warmups. |
| [lean-conformance](experiments/lean-conformance/) | Scoped specification comparison and historical resource notes. |
| [performance](experiments/performance/) | Raw attempt references and timing boundaries. |
| [historical](historical/) | Study index and isolated course runtime. |

`PUBLIC_READY` describes an individual reviewed artifact. Final publication is
an owner decision. `PUBLIC_DERIVATIVE_ONLY` identifies a projection of a
private source. `PRIVATE_ARCHIVE` identifies material retained privately.
