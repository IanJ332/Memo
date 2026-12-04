# Reproduce MEMO V4.0 Locally & on Jetstream2

Use **CPython 3.12** and a repository-local virtual environment (`.venv`).
All **Local Offline Reproduction** commands run without external network access,
hosted LLM tokens, or scientific reservations. **Hosted Jetstream2 Replication**
is separated in Section 7 and requires an authorized OpenAI-compatible endpoint.

> **Line-ending note (Windows):** `.gitattributes` enforces LF (`text eol=lf`)
> for repository code, datasets, and manifests while preserving CRLF on
> `experiments/freeze/experiment-freeze-v1.json` and two historical course CSVs.

---

## 1. Environment Setup (< 30 s)

**Windows (PowerShell):**

```powershell
pwsh -File scripts/bootstrap_env.ps1
.venv\Scripts\python.exe -m pip check
```

**Linux / macOS:**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements/core.txt
.venv/bin/python -m pip check
```

---

## 2. Local Offline Reproduction (Zero Network, Zero Model Tokens)

### 2.1 One-Command V4.0 End-to-End Demo (< 1 s)

Exercises `RealAblationApp` (`FULL_MEMO`) and `ProtectedDispatcher` + `OutboxRelay`
over local SQLite stores with `ScriptedProposalAdapter` (`hosted_model_calls=0`,
`external_deliveries=0`): multi-tool policies (`send_report`, `draft_report`,
`export_dataset`), `HostAdmin.register_derived` + `deactivate` lineage invalidation,
pre-LLM binary-smuggling rejection, and `OutboxRelay` revocation-before-relay.

```powershell
# Windows
.venv\Scripts\python.exe -B scripts/demo_nlip_v4.py
```

```sh
# Linux / macOS
.venv/bin/python -B scripts/demo_nlip_v4.py
```

Expected summary: `Allowed: 3 | Blocked/Cancelled: 5 | Total: 8` (`hosted_model_calls=0`, `external_deliveries=0`).

*(The earlier v2 loopback OIDC/PKCE + Type-3 SE demo remains available via `.venv/bin/python -B scripts/demo_nlip_v2.py`.)*

### 2.2 Independent Audit of the 720-Trial Baseline & 4-Arch Probe

Recomputes every metric directly from `data/experiments/nlip-v3-real/episodes.jsonl`
and verifies SHA-256 reconciliation against `audited_baseline.json`, `summary.json`,
`analysis.json`, and `4arch_custody.json`:

```sh
.venv/bin/python -B scripts/verify_audited_baseline.py
```

### 2.3 Deterministic 4-Architecture Custody Probe

Re-runs the 4-architecture synthetic derivation lifecycle probe (`mem0`, `hindsight`,
`openviking`, `honcho`) through the real `HostAdmin`, `derived_lineage`, `verify_record`,
`ProtectedDispatcher`, and `OutboxRelay` stack (zero live external provider daemons):

```sh
.venv/bin/python -B scripts/probe_4arch_custody.py
```

### 2.4 Regenerate V4 Figures

Generates vector PDF and 300-DPI PNG figures in `figures/v4/` directly from
`data/experiments/nlip-v3-real/audited_baseline.json` (requires `matplotlib` and `numpy`):

```sh
.venv/bin/python -B scripts/generate_v4_figures.py
```

---

## 3. Verification Test Suites (`pytest`)

**Cross-platform V4 & core suites (Windows, Linux, macOS):**

```powershell
# Windows PowerShell
$env:PYTHONPATH = "src;scripts;."
.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider `
  tests/nlip_v2 tests/nlip_phase1 tests/contract `
  tests/unit/test_enforcement.py tests/unit/test_scenarios.py tests/unit/test_trace_pipeline.py `
  tests/nlip_regression/test_prohibited_paths.py
```

```sh
# Linux / macOS
PYTHONPATH=src:scripts:. .venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/nlip_v2 tests/nlip_phase1 tests/contract \
  tests/unit/test_enforcement.py tests/unit/test_scenarios.py tests/unit/test_trace_pipeline.py \
  tests/nlip_regression/test_prohibited_paths.py
```

> **Scope notes (verified in [`docs/v4/TECHNICAL_BOUNDARY_AUDIT.md`](docs/v4/TECHNICAL_BOUNDARY_AUDIT.md)):**
> - `tests/nlip_v2/` (`10 passed`) covers multi-tool policy, `register_derived` lineage invalidation, `OutboxRelay` cancellation, `ReportApplication` loopback HTTP, and Type-3 envelope extensions.
> - `tests/nlip_phase1/` (`26 passed`) covers Phase 1 custody, admission, and HTTP checks.
> - `tests/nlip_phase2a/` has 53 passing adapter/tool tests and 25 expected `SOURCE_IDENTITY_MISMATCH` failures in `scripts/nlip_native_r1_compat.py` because `dispatcher.py` and `security.py` were upgraded for V4 beyond the frozen R1-compat manifest hashes.
> - `tests/nlip_regression/test_historical_adapted.py` is preserved for POSIX/WSL verification (`ProactorEventLoop` + Windows SQLite unlink limits apply on Windows).

---

## 4. Recompute v2 Summaries & Historical Audits

Reads committed public datasets without modifying frozen raw files:

```sh
.venv/bin/python -B analysis/reproduce_all.py
.venv/bin/python -B analysis/generate_figures.py
```

Deterministic Phase 1 admission & release audits:

```sh
repro_dir=$(mktemp -d)
PYTHONPATH=src:scripts:. .venv/bin/python -B scripts/nlip_phase1_evaluate.py "$repro_dir/service.json"
PYTHONPATH=src:scripts:. .venv/bin/python -B scripts/nlip_phase1_http_evaluate.py \
  "$repro_dir/http.json" "$repro_dir/service.json"
.venv/bin/python -I -B scripts/analyze_nlip_final_evidence.py
.venv/bin/python -I -B scripts/test_nlip_submission_audit.py
```

---

## 5. Optional Lean 4 Formal Specification & Conformance (Lean 4.36.0)

```sh
lean_dir=$(mktemp -d)
(cd formal/lean && lean -o "$lean_dir/Pilot.olean" Pilot.lean)
PYTHONPATH=src:. .venv/bin/python -B formal/lean/conformance.py
```

Checks all 8 public theorems in [`formal/lean/Pilot.lean`](formal/lean/Pilot.lean)
and runs the 19-record Python/Lean/oracle `I1` conformance comparison (`0 mismatches`).
See [`docs/v4/TECHNICAL_BOUNDARY_AUDIT.md`](docs/v4/TECHNICAL_BOUNDARY_AUDIT.md#4-formal-assurance-formallea-and-automated-regression-scope)
for exact proof boundaries (`derived_lineage`, multi-tool policies, `EnvelopeSecurityPipeline`,
and `OutboxRelay` sit outside the Phase 1/2A Lean 4 proof scope).

---

## 6. Hosted Jetstream2 Replication (Real-LLM 720-Trial Evaluation)

> **Warning:** This step makes live outbound HTTPS calls to an OpenAI-compatible
> inference endpoint and consumes hosted LLM tokens (274,638 total tokens in the
> recorded 720-trial campaign). Do not run without an authorized endpoint and key.

```sh
export JETSTREAM_LLM_KEY="<your-authorized-key>"
PYTHONPATH=src:scripts:. .venv/bin/python -B scripts/nlip_v3_real_eval.py \
  --endpoint https://llm.jetstream-cloud.org/v1/chat/completions \
  --models qwen-3.8-27b,gemma-4-31b-it,gpt-oss-120b \
  --output /tmp/memo_v4_replication \
  --workers 4

.venv/bin/python -B scripts/analyze_nlip_v3_real.py /tmp/memo_v4_replication/episodes.jsonl
```

All side effects remain synthetic: each trial creates an isolated temporary SQLite
store, uses `.invalid` recipient domains, and writes only to synthetic `deliveries`
(`CHECK(synthetic=1)`) and `outbox_events`.

---

## 7. Add a New Security Rule & Test Case

1. **Tool-level Type-3 rule (`src/memlife/nlip/security.py`):**
   Implement `authorize_tool_call(principal, session_context, tool_name, structured_arguments, policy_store) -> SecurityDecision` and register it via `SecurityRegistry(extensions=[...])`. `CurrentRecipientSecurity` always executes first; extensions can veto `ALLOW` (logged as `ADDITIONAL_EXTENSION_DENY`) and fail closed to `DENY` on exception or invalid return type, but can never override a primary `DENY`.
2. **Envelope-level Type-3 NLIP rule (`src/memlife/nlip/extensions.py`):**
   Implement `authorize_envelope(principal, session_context, envelope: EnvelopeContext, tool_name, structured_arguments, policy_snapshot) -> SecurityDecision` and pass it to `EnvelopeSecurityPipeline(envelope_extensions=[...])` (see [`configs/nlip-v2-security.example.json`](configs/nlip-v2-security.example.json)).
3. **Add a regression test (`tests/nlip_v2/`):**
   Add unit/integration tests for your new rule alongside [`tests/nlip_v2/test_phase2_arch_upgrades.py`](tests/nlip_v2/test_phase2_arch_upgrades.py) and [`tests/nlip_v2/test_v2_extensions_and_eval.py`](tests/nlip_v2/test_v2_extensions_and_eval.py), then run:
   ```sh
   PYTHONPATH=src:scripts:. .venv/bin/python -B -m pytest -q tests/nlip_v2
   ```

---

## 8. Build Papers

Requires **Tectonic 0.17.0+** and `ACM-Reference-Format.bst` (v1.83, not redistributed):

```sh
cd paper
tectonic -X compile --untrusted -Z deterministic-mode paper.tex
tectonic -X compile --untrusted -Z deterministic-mode MEMO_Full_Research_Report.tex
```
