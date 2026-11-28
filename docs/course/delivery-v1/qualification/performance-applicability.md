<!-- SPDX-License-Identifier: MIT -->
# Performance revision applicability

Verdict: **IDENTICAL_CODE_NO_REMEASUREMENT** for the measured execution path through the submission qualification. The measurement remains attributed to `a5eb575373c2ae8cce3ff899f0048cbfd7d09129`; no later commit is represented as a newly measured revision.

Starting manuscript revision: `2243dadc4493c89a5b0c0f86cfc8f286920b6997`. The intervening commits are `c09e2f7` (archived performance attempts) and `2243dadc` (delivery documents). All 43 changed paths are additions under `docs/course/delivery-v1/` or the two exact archived attempt directories. There is no diff in `src/`, `scripts/`, `tests/` or `requirements/` between the measured revision and that base. The evidence audit lists every path and checks 22 measured source hashes against both Git blobs and current working bytes.

| Path / concern | Finding |
| --- | --- |
| `http_server.py`, `app.py` | HTTP dispatch and reused-session checks unchanged |
| `auth.py`, `fixtures.py` | Session construction, identity and authentication unchanged |
| `security.py`, `dispatcher.py`, `policy.py` | Authorization, ACL transaction, sink and commit behavior unchanged |
| `wire.py`, `agent.py` | Serialization, message interpretation and proposal generation unchanged |
| `delivery_performance.py`, `evaluation.py` | Measured instrumentation and pinned scientific source unchanged since a5eb575 |
| Dependency lock | Unchanged; no dependency installation in this qualification |
| Qualification changes | Paper, audit/build tools and derived documentation only; no request-path imports |

The earlier application and wire tests used `e49e1b0f2bda5254554cebb832c1e33cb83328ef`. From that revision to a5eb575, the only application-source diff is the delivery-only performance module; the verification script gained a loopback classification and four performance controls were added. The wire receipt hashes all NLIP Python files, including this unused performance module. Its old timing-module hash correctly matches its tested e49e1b0 Git blob, and differs from a5eb575. The conformance harness imports `fixtures`, `http_server` and `nlip_wire_client`, not `delivery_performance`; all other wire source hashes, three harness hashes and 100 fixture hashes match current bytes. This is explicitly retained rather than silently rebinding the old wire receipt.

Attempt `20261015T031116Z-9a0add7938a5` contains 15 hash-verified files: manifest, schedule, summary and 12 process files. Every process has ten warmups and 100 measured rows. The audit checks row attribution, successful synthetic deliveries, concurrency one, HTTP/1.1, 721/4,561-byte request bodies, paired body hashes, nearest-rank p50/p95, all reported component medians, process medians and throughput against raw rows. Thus 120 warmups plus 1,200 measurements are independently reconciled without executing HTTP.

Conditions remain Intel i9-9880H, 8 physical/16 logical cores, 16 GiB, macOS 15.7.4, CPython 3.12.8, plaintext loopback, persistent connections, reused authenticated sessions and synthetic delivery. Host metadata is recorded in the historical receipt; no new hardware benchmark was performed. Shared-host scheduling and overlapping collection are known noise sources. Server spans overlap and cannot be summed as disjoint costs. There are three process pairs per size; lower pooled ON medians do not establish a reliable speedup, causal overhead reduction or population uncertainty. No p99, login, TLS or LLM timing claim is made.

A future change to any listed execution path, dependencies or measurement boundaries would require new bounded measurements in a new attempt. The original failed and completed attempts are unchanged.
