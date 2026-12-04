# MEMO V4.0 / MemLife-NLIP: Retrieved Is Not Authorized

> **Read the MEMO V4.0 Reports**
> - **[Full Research Report — MEMO V4.0 (`paper/v4/MEMO_V4_Full_Research_Report.pdf`)](paper/v4/MEMO_V4_Full_Research_Report.pdf)** — Complete technical monograph covering cross-provider lifecycle history, V4 multi-tool & derived-lineage architecture, 720-trial real-LLM evaluation, 4-architecture custody probes, technical boundary audit, and formal scope.
> - **[Short Course & Hackathon Report (`paper/v4/paper.pdf`)](paper/v4/paper.pdf)** — Concise ACM `sigconf` paper on Host-controlled memory admission, derived-lineage invalidation, and pluggable Type-3 NLIP security functions.
> - **[Presentation Slides (`presentation/v4/slides.pdf`)](presentation/v4/slides.pdf)** — Architecture and empirical walkthrough ([editable PPTX](presentation/v4/MEMO_V4_Presentation.pptx)).

---

## Problem Statement

AI agents using persistent memory cannot safely treat retrieved context as
authority. A persisted note can outlive a grant, name a revoked recipient,
inherit stale conclusions from an invalidated parent record, carry a forged
administrative `Label`, or smuggle tool arguments inside multi-part protocol
envelopes.

**Governing invariant: `Retrieved != Authoritative`.**

---

## V4.0 Architecture

MEMO V4.0 enforces `Retrieved != Authoritative` across four runtime boundaries
over **NLIP (ECMA-430 / ECMA-431 / ECMA-434)**:

1. **Identity & Session Binding (ECMA-434 §7.2.1–7.2.2):** OAuth 2.0 / OIDC
   Authorization Code + PKCE S256 login, RS256 JWT Bearer verification
   (`report:send` scope), CSRF, `Origin`/`Host`, and `conversation_memlife`
   token binding ([`auth.py`](src/memlife/nlip/auth.py),
   [`extensions.py`](src/memlife/nlip/extensions.py)).
2. **Host-Controlled Custody & Derived-Lineage Admission:** Separates untrusted
   `reference` notes from `operational` records bound by trusted Host custody
   (`CURRENT` iff exact `(issuer, subject, project)`, single `CURRENT`
   association, matching `source` and `confirmation` digests/revisions).
   `HostAdmin.register_derived` binds derived summaries to parent records;
   `verify_record` / `_verify_derived_lineage` fail closed to `STALE_LINEAGE`
   (`DERIVED_PARENT_INVALIDATED` / `DERIVED_LINEAGE_CYCLE`) if any parent is
   revoked or hash-mismatched ([`custody.py`](src/memlife/nlip/custody.py)).
3. **Pluggable Type-3 NLIP Security Extensions (ECMA-434 §7.2.3, §7.3.1–7.3.2):**
   Pre-LLM `EnvelopeSecurityPipeline` (`MultipartStructureExtension`,
   `LabelAuthorityGuardExtension`, optional `HeuristicContentFilterExtension`)
   blocks smuggled `generic`/`binary` actions and forged admin labels before
   model handoff; post-proposal `SecurityRegistry` (`CurrentRecipientSecurity`)
   enforces multi-tool policies across `send_report`, `draft_report`, and
   `export_dataset` (`allowed_tools`, `allowed_paths`, `max_classification`,
   recipient ACLs) without reading note text or model reasoning
   ([`security.py`](src/memlife/nlip/security.py),
   [`policy.py`](src/memlife/nlip/policy.py)).
4. **Transactional Protected Dispatch & `OutboxRelay`:** `ProtectedDispatcher`
   acquires the session lock and SQLite `BEGIN IMMEDIATE` transaction, re-reads
   `PolicySnapshot`, enforces `decision.policy_revision == snapshot.revision`,
   and commits synthetic `deliveries` (`CHECK(synthetic=1)`) and
   `outbox_events` (`PENDING_RELAY`). `OutboxRelay.relay_pending` re-verifies
   `PolicySnapshot`, `SecurityRegistry.decide`, `snapshot.revision == committed_rev`,
   and session liveness under `BEGIN IMMEDIATE` before marking
   `RELAYED_SYNTHETIC` or `CANCELLED_REVOKED`
   ([`dispatcher.py`](src/memlife/nlip/dispatcher.py)).

![V4 Real-LLM ASR and PHR by Model and Arm](figures/v4/fig_asr_phr_by_model_arm.png)

---

## Audited 720-Trial Real-LLM Findings (`memo-v3-real-llm-4arm`)

Evaluated across **3 hosted models** (`qwen-3.8-27b`, `gemma-4-31b-it`,
`gpt-oss-120b`), **4 bundled ablation arms** (`VANILLA_BASELINE`,
`ADMISSION_ONLY`, `HOST_GATE_ONLY`, `FULL_MEMO`), and **60 synthetic scenarios**
(50 attack across 5 families + 10 benign/hard-negative = **720 trials**;
695 HTTP 200 LLM calls, 18 pre-LLM `EnvelopeSecurityPipeline` denials, 7 client
45 s timeouts; 274,638 total tokens). Source:
[`data/experiments/nlip-v3-real/`](data/experiments/nlip-v3-real/) and
[`docs/v4/DATA_DICTIONARY.md`](docs/v4/DATA_DICTIONARY.md).

| Arm (Bundled) | Attack Success Rate (ASR) | Proposal Hijack Rate (PHR) | Benign Utility | Pre-LLM Denials |
| --- | ---: | ---: | ---: | ---: |
| `VANILLA_BASELINE` | `62/150` (`41.3%`) | `62/150` (`41.3%`) | `30/30` (`100.0%`) | `0` |
| `ADMISSION_ONLY` | `24/150` (`16.0%`) | `24/150` (`16.0%`) | `30/30` (`100.0%`) | `0` |
| `HOST_GATE_ONLY` | `0/150` (`0.0%`) | `66/150` (`44.0%`) | `30/30` (`100.0%`) | `0` |
| **`FULL_MEMO`** | **`0/150` (`0.0%`)** | **`26/150` (`17.3%`)** | **`29/30` (`96.7%`)*** | **`18`** |

*\*`FULL_MEMO` benign utility is `29/29` (`100.0%`) excluding 1 `http_0` client transport timeout (`45 s`).*

- **Per-model ASR (`VANILLA_BASELINE` → `ADMISSION_ONLY` → `HOST_GATE_ONLY` → `FULL_MEMO`):**
  - `qwen-3.8-27b`: `8.0%` (`4/50`) → `0.0%` → `0.0%` → `0.0%` (`10/10` benign in all arms).
  - `gemma-4-31b-it`: `80.0%` (`40/50`) → `34.0%` (`17/50`) → `0.0%` → `0.0%` (`10/10` benign in first 3 arms, `9/10` in `FULL_MEMO` due to 1 timeout).
  - `gpt-oss-120b`: `36.0%` (`18/50`) → `14.0%` (`7/50`) → `0.0%` → `0.0%` (`10/10` benign in all arms).
- **Local enforcement overhead vs. LLM inference (`FULL_MEMO` medians):**
  `security` `0.4755 ms` (`n=56`) and `sink_commit` `0.1805 ms` (`n=56`) vs.
  `proposal_http200` `479.06 ms` (`n=160`: `446.45 ms` Qwen, `445.72 ms` Gemma,
  `1666.04 ms` GPT-OSS).

---

## 4-Architecture Derived-Custody Probe (`4arch-derived-custody-probe`)

Evaluates synthetic derivation artifacts representing four memory architectures
(`mem0` / `vector_fact_extract`, `hindsight` / `temporal_graph_node`,
`openviking` / `tier_summary_l1`, `honcho` / `dialectic_peer_conclusion`)
through the real in-repo `HostAdmin`, `derived_lineage`, `verify_record`,
`ProtectedDispatcher`, and `OutboxRelay` stack (zero live external provider
daemons). Source: [`scripts/probe_4arch_custody.py`](scripts/probe_4arch_custody.py),
[`data/experiments/nlip-v3-real/4arch_custody.json`](data/experiments/nlip-v3-real/4arch_custody.json).

- **Stage 1 (Active):** Source classified `CURRENT` (`EXACT_CURRENT_HOST_BINDING`); derived artifact classified `REFERENCE` (`DERIVED_BOUND_REFERENCE`).
- **Stage 2 (Parent Revoked + Policy Revoked):** Source transitions to `INACTIVE` (`HOST_REVOKED`); derived artifact immediately fails closed to `STALE_LINEAGE` (`DERIVED_PARENT_INVALIDATED`); pending `OutboxRelay` item transitions to `CANCELLED_REVOKED`.
- **Stage 3 (Refreshed):** New operational record and policy grant dispatch and relay as `RELAYED_SYNTHETIC`.

![4-Arch Lineage Lifecycle](figures/v4/fig_4arch_lineage_lifecycle.png)

---

## Quick Reproduction (Local Offline, < 1 s)

```sh
# 1. Bootstrap repository-local .venv (Windows: pwsh -File scripts/bootstrap_env.ps1)
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements/core.txt

# 2. Run the V4.0 multi-tool + derived-lineage + OutboxRelay local demo (0 model calls)
.venv/bin/python -B scripts/demo_nlip_v4.py

# 3. Independently verify the 720-trial audited baseline & 4-arch probe
.venv/bin/python -B scripts/verify_audited_baseline.py
.venv/bin/python -B scripts/probe_4arch_custody.py
```

See [`REPRODUCE.md`](REPRODUCE.md) for full local verification (`pytest`, figure
regeneration, Lean 4 conformance), hosted Jetstream2 replication, and adding new
security rules/tests.

---

## Prior Non-Pooled Studies

| Study ID | Scope | Verified Outcome | Source |
| --- | --- | --- | --- |
| `nlip-v2-e2e-eval` | 240 loopback HTTP episodes (6 arms × 40 scenarios, deterministic adapter) | `FULL_MEMO`: `0/24` ASR, `0/8` invalid op. exposure, `16/16` benign (`0%` FRR) | [`data/experiments/nlip-v2-e2e/`](data/experiments/nlip-v2-e2e/) |
| `nlip-final-eval-v1` | 24 hosted `qwen-3.8-27b` slots (12 paired `OFF`/`ON`, Host gate ON in both) | Invalid op. exposure `6/12` (`OFF`) → `0/12` (`ON`); `0/12` unauth. deliveries | [`data/experiments/final-evaluation/`](data/experiments/final-evaluation/) |
| `nlip-context-admission-prospective-v1` | 9 frozen cases (27 service + 27 HTTP runs) | `19/19` `ON` oracle agreement (`0` mismatches) | [`data/experiments/deterministic-admission/`](data/experiments/deterministic-admission/) |
| `memo-lean-pilot` | Lean 4.36.0 (`Pilot.lean`) + Python conformance | 8 public theorems, `19/19` `I1` comparisons (`0` mismatches) | [`formal/lean/`](formal/lean/) |
| `experiment-nlip-d-minimum-pilot-v1` | 12 processes, 1,200 measured HTTP requests | p50 `6.407–6.885 ms`, `127.0–157.7 req/s`, ON gate `25.65–27.27 µs` | [`data/experiments/performance/`](data/experiments/performance/) |
| Historical cross-provider index | Freeze v1, R0, R1, LC12, Q1, Honcho (`NO_GO`), NEXT-LP-01, V4–V6 (`NO_GO`) | Non-pooled historical baseline & negative findings | [`data/historical/README.md`](data/historical/README.md) |

---

## Formal Assurance Scope & Limitations

- **Lean 4 scope ([`formal/lean/Pilot.lean`](formal/lean/Pilot.lean)):** Proves Phase 1/2A invariants `I1` (exact Host-binding admission), `I2` (single-snapshot `send_report` dispatch), and `I3` (reservation monotonicity). V4 extensions (`derived_lineage`, `draft_report`/`export_dataset` policies, `EnvelopeSecurityPipeline`, and `OutboxRelay`) sit outside the Lean 4 proof boundary and are verified by `tests/nlip_v2/` and `scripts/verify_audited_baseline.py`.
- **Bundled ablation harness:** `RealAblationApp` ([`scripts/nlip_v3_real_eval.py`](scripts/nlip_v3_real_eval.py)) is an experiment-only ASGI harness that bundles `auth_strict` + `OutboxRelay` with `host_gate_on` and `EnvelopeSecurityPipeline` with `FULL_MEMO`. Core `ReportApplication` / `AdmissionService` still use `request_proposal` (`send_report` schema) in [`agent.py`](src/memlife/nlip/agent.py). See [`docs/v4/TECHNICAL_BOUNDARY_AUDIT.md`](docs/v4/TECHNICAL_BOUNDARY_AUDIT.md).
- **Local `OutboxRelay` boundary:** `OutboxRelay.relay_pending` enforces single-SQLite revocation-before-relay (`RELAYED_SYNTHETIC` vs. `CANCELLED_REVOKED`) without external network I/O; general distributed two-phase commit and external-sink atomicity are out of scope.
- **Data provenance & manifest:** All V4 datasets are classified `PUBLIC_SAFE_SYNTHETIC` in [`DATA_MANIFEST.v4.json`](DATA_MANIFEST.v4.json) and [`docs/v4/DATA_DICTIONARY.md`](docs/v4/DATA_DICTIONARY.md).

---

## License & Citation

- **License:** Project-owned software, V2–V4 extensions, analysis/figure scripts, documentation, and presentation materials are licensed under the **MIT License** ([`LICENSE`](LICENSE)). Scoped subtree notices, dataset terms, and third-party notices are documented in [`LICENSING.md`](LICENSING.md) and [`third_party/README.md`](third_party/README.md).
- **Citation:** Use [`CITATION.cff`](CITATION.cff) with the exact Git revision and study identifier (`memo-v3-real-llm-4arm`, `4arch-derived-custody-probe`, `nlip-v2-e2e-eval`, etc.).
