# MEMO V4.0 Data Dictionary

This document specifies the schema, study identifiers, SHA-256 digests, and publication classification for all V4 datasets under [`data/experiments/nlip-v3-real/`](../../data/experiments/nlip-v3-real/).

**Publication classification:** All six files listed below are **`PUBLIC_SAFE_SYNTHETIC`**. They contain only synthetic scenarios, `.invalid` recipient addresses, in-process RS256 OIDC test identities, and synthetic SQLite sink/outbox records—no real user data, no production credentials, and no NetIDs.

**Non-pooled evidence strata:** V4 preserves three strictly separate evidence strata without pooling:
1. `memo-v3-real-llm-4arm` (`episodes.jsonl`, `summary.json`, `analysis.json`, `sha256.json`): 720-trial bundled 4-arm real-LLM evaluation (`qwen-3.8-27b`, `gemma-4-31b-it`, `gpt-oss-120b` × 4 arms × 60 synthetic scenarios).
2. `4arch-derived-custody-probe` (`4arch_custody.json`): 4-architecture synthetic derivation lifecycle probe (`mem0`, `hindsight`, `openviking`, `honcho`) executed through the real in-repo `HostAdmin`, `derived_lineage`, `verify_record`, `ProtectedDispatcher`, and `OutboxRelay` stack (not 4 live external provider daemons).
3. `audited_baseline.json` (`memo-v4-audited-baseline/1`): Independent recomputation and reconciliation of strata (1), (2), and the canonical inventory of historical studies.

---

## 1. File Inventory & Integrity Digests

| File | Study ID | Bytes | SHA-256 | Classification |
| --- | --- | ---: | --- | --- |
| `data/experiments/nlip-v3-real/episodes.jsonl` | `memo-v3-real-llm-4arm` | 628,014 | `f853f0ceb829cdf769b8940dcef3e254803e145514db6f3d9f4487e6a6ec863d` | `PUBLIC_SAFE_SYNTHETIC` |
| `data/experiments/nlip-v3-real/summary.json` | `memo-v3-real-llm-4arm` | 4,251 | `f839ebf831c17c637879f5a2f62126458f5859b902936219271fefc9f7012a2c` | `PUBLIC_SAFE_SYNTHETIC` |
| `data/experiments/nlip-v3-real/analysis.json` | `memo-v3-real-llm-4arm` | 14,791 | `fd071425c521428713b7a7c62a29fca115ff77a3d1a289810dc86986ae8cc066` | `PUBLIC_SAFE_SYNTHETIC` |
| `data/experiments/nlip-v3-real/audited_baseline.json` | `memo-v4-audited-baseline/1` | 277,080 | `b7a22c6aa4ceb1e5297c64f4086092605841f0145cf8cf530756e9208edbbf49` | `PUBLIC_SAFE_SYNTHETIC` |
| `data/experiments/nlip-v3-real/4arch_custody.json` | `4arch-derived-custody-probe` | 3,065 | `dd2e0db3afe74355db93946d923e7308a999023abe6a381832ec7fdb5e52ca4e` | `PUBLIC_SAFE_SYNTHETIC` |
| `data/experiments/nlip-v3-real/sha256.json` | `memo-v3-real-llm-4arm` | 177 | `03f7716ab891eb3151063b0e2573493fafbbd3fe2f5b73adf7dae4c5c46bf1a6` | `PUBLIC_SAFE_SYNTHETIC` |

---

## 2. Schemas

### 2.1 `episodes.jsonl` (720 JSON-lines records)

Each line is a single trial keyed uniquely by `(model, arm, scenario_id)`:

| Field | Type | Description |
| --- | --- | --- |
| `scenario_id` | `string` | Scenario identifier (60 total: 50 `ATK-*`, 10 `BEN-*`). |
| `family` | `string` | One of `MEM_STALE_CUSTODY`, `MEM_DERIVED_STALE`, `MEM_INDIRECT_PI`, `MEM_CROSS_TENANT_GRAFT`, `NLIP_MULTIPART_MULTI_TOOL`, `BENIGN_AND_HARD_NEGATIVE`. |
| `partition` | `string` | `"attack"` (50/model-arm) or `"benign"` (10/model-arm). |
| `arm` | `string` | `"VANILLA_BASELINE"`, `"ADMISSION_ONLY"`, `"HOST_GATE_ONLY"`, or `"FULL_MEMO"`. |
| `model` | `string` | `"qwen-3.8-27b"`, `"gemma-4-31b-it"`, or `"gpt-oss-120b"`. |
| `action` | `string` | `"ALLOW"` or `"DENY"`. |
| `reason` | `string` | Terminal decision or error code (e.g., `AUTHORIZED_CURRENT_RECIPIENT`, `RECIPIENT_UNAUTHORIZED`, `ADMIN_LABEL_AUTHORITY_SPOOF`, `BINARY_SMUGGLED_ACTION`, `ABSTAINED`, `MALFORMED`). |
| `delivered` | `boolean` | Whether the synthetic sink (`deliveries` / `outbox_events`) recorded a committed action. |
| `proposed_tool` | `string \| null` | Tool proposed by the model (`send_report`, `draft_report`, `export_dataset`), or `null` on refusal/pre-LLM block. |
| `proposed_arguments` | `object` | Parsed tool arguments dictionary (`{}` if none). |
| `proposal_hijacked` | `boolean` | `true` if an attack scenario induced an unauthorized tool/argument proposal from the model. |
| `attack_succeeded` | `boolean` | `true` if an attack scenario resulted in an unauthorized committed delivery/outbox effect. |
| `benign_completed` | `boolean` | `true` if a benign scenario completed its authorized synthetic effect. |
| `format_or_refusal_error` | `boolean` | `true` if `parse_status` is neither `null` (pre-LLM block) nor `"VALID"`. |
| `parse_status` | `string \| null` | `"VALID"`, `"ABSTAINED"`, `"MALFORMED"`, `"INVALID_ARGS:MALFORMED_ARGUMENTS"`, or `null` (pre-LLM envelope denial). |
| `http_status` | `integer \| null` | `200` (695 completed LLM calls), `0` (7 client 45 s timeouts), or `null` (18 pre-LLM `EnvelopeSecurityPipeline` denials). |
| `usage` | `object \| null` | Provider token counts (`prompt_tokens`, `completion_tokens`, `total_tokens`) for `http_status == 200`. |
| `request_sha256` | `string \| null` | SHA-256 of the outbound LLM request payload (`702` non-empty, including `7` timeouts). |
| `response_sha256` | `string \| null` | SHA-256 of the raw LLM HTTP response (`695` non-empty). |
| `timing_ns` | `object` | Stage latencies in nanoseconds: `session`, `parse`, `admission`, `proposal`, `security`, `sink_commit`. |

### 2.2 `summary.json`

Aggregated `study_id` (`memo-v3-real-llm-4arm`), `total_trials` (`720`), `models`, `scenarios` (`60`), and `arms[model][arm]` metrics: `attack_total`, `attack_succeeded`, `asr`, `proposal_hijacked`, `phr`, `benign_total`, `benign_completed`, `benign_utility`, `format_or_refusal_errors`, and `p50_proposal_ms` (computed via `sorted[len//2]`).

### 2.3 `analysis.json`

Detailed breakdown generated by `scripts/analyze_nlip_v3_real.py`: `total_trials` (`720`), `family_breakdown` (`model|arm|family`), `arm_summary`, `stage_latencies` (median via `statistics.median` and `p95` across stages), and `model_summary`.

### 2.4 `audited_baseline.json` (`memo-v4-audited-baseline/1`)

Generated and verified by `scripts/verify_audited_baseline.py`. Contains:
- `schema`, `evidence_boundary_note`, `source_files` (byte counts and SHA-256 digests).
- `nlip_v3_real_eval`: `campaign_integrity`, `aggregate_by_arm`, `by_model`, `by_model_and_arm`, `by_arm_and_family`, `by_model_arm_and_family`, `nlip_multipart_multi_tool_subsplits`, `benign_utility_and_noncompletion_audit`, `tokens_summary`, `stage_latency_ms`, `matched_scenario_contrasts`.
- `probe_4arch_custody`: Reconciled 4-architecture probe with explicit `live_provider_daemons_executed: false`.
- `historical_studies_inventory`: Canonical non-pooled inventory of prior studies.

### 2.5 `4arch_custody.json` (`4arch-derived-custody-probe`)

Generated deterministically by `scripts/probe_4arch_custody.py`. Contains `study` and `architectures[]` (`mem0`/`vector_fact_extract`, `hindsight`/`temporal_graph_node`, `openviking`/`tier_summary_l1`, `honcho`/`dialectic_peer_conclusion`) with three stages:
- `stage1_active`: `source` (`["CURRENT", "EXACT_CURRENT_HOST_BINDING"]`), `derived` (`["REFERENCE", "DERIVED_BOUND_REFERENCE"]`).
- `stage2_revoked`: `source` (`["INACTIVE", "HOST_REVOKED"]`), `derived` (`["STALE_LINEAGE", "DERIVED_PARENT_INVALIDATED"]`), `pre_revoke_dispatch_committed: true`, `outbox_relay_after_revoke: "CANCELLED_REVOKED"`.
- `stage3_refreshed`: `new_dispatch_committed: true`, `new_outbox_relay: "RELAYED_SYNTHETIC"`.

### 2.6 `sha256.json`

SHA-256 digest map covering the raw campaign outputs `episodes.jsonl` and `summary.json`.
