# Historical local Host-gate benchmark

The [performance receipt](../../../docs/course/delivery-v1/performance.json)
binds all 15 files from completed attempt
`20261015T031116Z-9a0add7938a5`, measured at
`a5eb575373c2ae8cce3ff899f0048cbfd7d09129`. The
[raw attempts](../../../results/nlip_d_minimum_pilot_v1/) include the
failed sidecar attempt and earlier engineering attempts with their own IDs.
The measured revision's isolated [runtime](../../historical/course-host-gate/)
is retained for provenance and separately labeled remeasurement.

There were 12 fresh serial HTTP processes, 120 warmups and 1,200 measured
requests. Each of four cells has three processes and 300 measured requests.
Note payloads were 256 and 4,096 bytes. Corresponding wire bodies were 721 and
4,561 bytes. Paired processes reused the same synthetic body bytes within a
replicate. This OFF/ON treatment controlled the Host gate.

Rows record byte sizes, body SHA-256, warmup and delivery flags, and nanosecond
durations for client serialization, consumed response and decoding, server
parsing, reused-session checks, security, proposal, dispatch and synthetic sink
commit. Component spans are nested or partial. The end-to-end boundary includes
client encoding through response decoding. The sample excludes real login,
TLS, LLM latency and a separate memory-admission span. Process CPU is in seconds,
peak RSS uses native units, and throughput is measured requests per second.
The environment was shared Intel macOS 15.7.4, Python 3.12.8, i9-9880H and
16 GiB RAM. The limited sample supports descriptive comparisons.
