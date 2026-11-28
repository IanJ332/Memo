# Data and evidence

[DATA_MANIFEST.json](../DATA_MANIFEST.json) records source identities, counts,
measurement units, public scope, and reproduction paths. Frozen inputs stay
at their functional locations.

| Directory | Contents |
| --- | --- |
| [fixtures](fixtures/) | Frozen fixture, oracle and proposal index. |
| [deterministic-admission](experiments/deterministic-admission/) | Original service and reproduced authenticated HTTP receipts. |
| [host-gate-demo](experiments/host-gate-demo/) | Scripted request and cleanup receipt. |
| [native-compatibility](experiments/native-compatibility/) | Historical receipt and seal reference. |
| [final-evaluation](experiments/final-evaluation/) | Verified 24-slot projection, CSV, arm and case summaries, all 12 pairs, and lifecycle receipt. |
| [lean-conformance](experiments/lean-conformance/) | Scoped specification comparison and historical resource notes. |
| [performance](experiments/performance/) | Raw attempt references and timing boundaries. |
| [historical](historical/) | Study index and isolated course runtime. |

`PUBLIC_READY` describes an individual reviewed artifact. Final publication is
an owner decision. `PUBLIC_DERIVATIVE_ONLY` identifies a projection of a
private source. `PRIVATE_ARCHIVE` identifies material retained privately.
