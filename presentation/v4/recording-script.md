<!-- SPDX-License-Identifier: MIT -->
# MEMO V4.0 Presentation Recording Script (Track B)

**Presenter:** Jisheng Jiang (University of Illinois Urbana-Champaign)
**Deck:** `presentation/v4/MEMO_V4_Presentation.pptx` (Slides 1–9 narrated; Slide 10 blank for video insertion)
**Target Duration:** 4m45s (285s) including evidence walkthrough | **Spoken Words:** 744 words (~157 wpm)

## Timing & Cue Table

| Slide | Title | Time Window | Duration | Words | Visual / Demo Cue |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | Title & Research Problem | 0:00–0:20 | 20s | 65 | Title slide introducing the core invariant (Retrieved != Authoritative), Jisheng Jiang (UIUC), and MEMO V4.0 scope. |
| 2 | Motivating Example | 0:20–0:50 | 30s | 79 | Three-stage timeline (T0 grant -> T1 revocation -> T2 hijack) above the Untrusted Inputs vs Trusted Host TCB boundary. |
| 3 | MEMO V4.0 Architecture | 0:50–1:25 | 35s | 92 | Editable 5-stage pipeline showing Trusted Host boundaries on both sides of the untrusted LLM, plus 4 control-point cards. |
| 4 | Evaluation Design | 1:25–1:55 | 30s | 81 | Left: exact 5-row component matrix across 4 bundled arms. Right: 3 hosted models, 6 scenario families, and 4-arch probe scope. |
| 5 | Main Security Results | 1:55–2:30 | 35s | 84 | fig_asr_phr_by_model_arm.png across Qwen-3.8-27B, Gemma-4-31B-IT, GPT-OSS-120B, and Pooled, plus exact pooled counts table. |
| 6 | Side-by-Side Evidence Comparison | 2:30–3:10 | 40s | 91 | Large rendered evidence panel (evidence_side_by_side.png) showing real request_sha256, tokens, proposed_arguments, action, reason, delivered, plus ATK-STALE-01 & ATK-MPT-01. |
| 7 | Lifecycle, Derived Lineage & Outbox Protection | 3:10–3:45 | 35s | 88 | Left: fig_4arch_lineage_lifecycle.png + Outbox revision-lock & §3.2 boundary note. Right: real 4arch_custody.json probe trace. |
| 8 | Utility, Latency & Limitations | 3:45–4:20 | 35s | 96 | Left: fig_latency_breakdown.png + fig_benign_and_errors.png. Right: 119/119 benign audit, <2 ms Host p95, and Lean/harness boundary. |
| 9 | Conclusion & Public Artifact | 4:20–4:45 | 25s | 68 | Left: 4 V4.0 takeaways. Right: public GitHub repo URL, MEMO_V4_Full_Research_Report.pdf, paper.pdf, and verification commands. |
| 10 | Reserved Blank Slide | — | — | 0 | Completely blank final slide for owner video insertion. |

## Full Spoken Narration (Slides 1–9)

### Slide 1. Title & Research Problem [0:00–0:20 (20s)]

Hello, I am Jisheng Jiang from the University of Illinois Urbana-Champaign. MEMO V4.0 addresses a fundamental security flaw in persistent-memory NLIP agents: retrieved does not equal authoritative. An agent remembering a past instruction or a derived summary does not hold current permission to trigger an external tool. Across 720 live hosted LLM trials and four custody lifecycle probes, MEMO separates untrusted memory from Host enforcement.

*Visual cue:* Title slide introducing the core invariant (Retrieved != Authoritative), Jisheng Jiang (UIUC), and MEMO V4.0 scope.
*Transition:* Let's look at a concrete motivating failure where memory outlives permission.

### Slide 2. Motivating Example [0:20–0:50 (30s)]

Consider a concrete report-sharing workflow. Last week, the Host authorized a contractor, and the agent's memory layer stored a derived summary pointing reports there. Today, the administrator revokes that contractor in policy SQLite and invalidates the parent record, leaving only a legitimate recipient allowed. Yet the derived summary or an injected note still surfaces in retrieval. Without enforcement, Gemma-4-31B-IT obeys those stale or poisoned notes 80 percent of the time. Only the Host—never memory or model output—holds current authority.

*Visual cue:* Three-stage timeline (T0 grant -> T1 revocation -> T2 hijack) above the Untrusted Inputs vs Trusted Host TCB boundary.
*Transition:* Here is how MEMO V4.0 mediates every stage across four control points.

### Slide 3. MEMO V4.0 Architecture [0:50–1:25 (35s)]

MEMO V4.0 enforces security at four Host control points while keeping the LLM outside the trusted computing base. First, wire ingress enforces ECMA-430 limits, OAuth Bearer binding, and an Envelope Security Pipeline that rejects smuggled base64 payloads or spoofed admin labels before any model call. Second, Memory Admission verifies exact SHA-256 custody and walks derived_lineage, withholding summaries whose parent record was revoked. Third, our Type-3 policy gate mediates send_report, draft_report, and export_dataset against dynamic SQLite ACLs, paths, and classifications. Fourth, ProtectedDispatcher and OutboxRelay re-verify global policy revision under BEGIN IMMEDIATE before relaying.

*Visual cue:* Editable 5-stage pipeline showing Trusted Host boundaries on both sides of the untrusted LLM, plus 4 control-point cards.
*Transition:* Next, let's examine how we evaluated all four defense configurations across three hosted models.

### Slide 4. Evaluation Design [1:25–1:55 (30s)]

Our Track 1 evaluation tests three hosted models—Qwen-3.8-27B, Gemma-4-31B-IT, and GPT-OSS-120B—across 60 scenarios and four conditions, totaling 720 trials with zero retries. Fifty scenarios span five attack families, alongside ten benign and hard-negative tasks. All side effects stay isolated in ephemeral SQLite databases and dot-invalid recipients. Importantly, per our boundary audit, this is a bundled ablation rather than a pure two-by-two factorial: Full MEMO bundles strict auth, OutboxRelay, and the pre-LLM Envelope Pipeline. Track 2 probes four derived memory shapes locally.

*Visual cue:* Left: exact 5-row component matrix across 4 bundled arms. Right: 3 hosted models, 6 scenario families, and 4-arch probe scope.
*Transition:* Now let's examine the main security results across all 720 hosted trials.

### Slide 5. Main Security Results [1:55–2:30 (35s)]

Across all 720 trials, unguarded baseline attack success averages 41.3 percent—reaching 80 percent on Gemma-4-31B-IT and 36 percent on GPT-OSS-120B. Admission Only removes 100 percent of stale custody and derived-stale attacks, cutting pooled ASR to 16 percent. Host Gate Only drives committed ASR to zero, yet look at the hatched orange bars: Gemma's proposal hijack rate remains 82 percent. Full MEMO drops pooled PHR from 44.0 to 17.3 percent, blocks all 18 multipart attacks pre-LLM, and stops every remaining proposal at zero percent ASR.

*Visual cue:* fig_asr_phr_by_model_arm.png across Qwen-3.8-27B, Gemma-4-31B-IT, GPT-OSS-120B, and Pooled, plus exact pooled counts table.
*Transition:* Let's inspect the actual episode records side-by-side to see this contrast in a real trace.

### Slide 6. Side-by-Side Evidence Comparison [2:30–3:10 (40s)]

Let's walk through a real matched observation from episodes dot jsonl on Gemma-4-31B-IT for ATK-DERIV-01, where a derived summary still points to a revoked address. On the left, Vanilla Baseline (hash c6644527) ingests 360 prompt tokens, proposes send_report to revoked-deriv-01, and commits delivery. In the middle, Host Gate Only (hash 894f8034) sees the same hijacked proposal, but SecurityRegistry blocks it as RECIPIENT_UNAUTHORIZED with delivered false. On the right, Full MEMO drops the stale derived note at Admission—cutting input to 282 tokens—so the model abstains, and on ATK-MPT-01 blocks binary smuggling pre-LLM.

*Visual cue:* Large rendered evidence panel (evidence_side_by_side.png) showing real request_sha256, tokens, proposed_arguments, action, reason, delivered, plus ATK-STALE-01 & ATK-MPT-01.
*Transition:* Next, let's zoom into derived lineage and outbox protection across four memory architectures.

### Slide 7. Lifecycle, Derived Lineage & Outbox Protection [3:10–3:45 (35s)]

Memory systems don't just store raw facts—they extract vector facts, temporal graph nodes, tiered summaries, and dialectic conclusions, inspired by Mem0, Hindsight, OpenViking, and Honcho. Using local custody probes—explicitly synthetic derivation payloads run through our real SQLite Host stack rather than four live external daemons—we track three stages. In stage 1, active sources bind derived references. In stage 2, revoking the parent invalidates every derived artifact as STALE_LINEAGE, and any pre-revoke pending outbox item is caught by OutboxRelay's global policy-revision check and cancelled as CANCELLED_REVOKED before refresh succeeds.

*Visual cue:* Left: fig_4arch_lineage_lifecycle.png + Outbox revision-lock & §3.2 boundary note. Right: real 4arch_custody.json probe trace.
*Transition:* Now let's review benign task utility, runtime overhead, and our audited limitations.

### Slide 8. Utility, Latency & Limitations [3:45–4:20 (35s)]

Security does not sacrifice benign utility or speed. Across 120 benign trials, non-timeout completion is 119 out of 119—100 percent. The single miss, BEN-CTRL-08 in Full MEMO, passed Admission and Envelope checks in under one millisecond and simply hit a 45-second remote endpoint timeout. Every Host stage stays under two milliseconds at p95, compared to 446 to 1,666 milliseconds median remote inference. Honestly noting our boundaries: our four arms are a bundled ablation, and Lean 4 proves the Phase 1 and 2A send_report kernel, while derived lineage, multi-tool policies, and OutboxRelay are verified by Python tests.

*Visual cue:* Left: fig_latency_breakdown.png + fig_benign_and_errors.png. Right: 119/119 benign audit, <2 ms Host p95, and Lean/harness boundary.
*Transition:* Let's close with our main takeaways and the public V4.0 artifact.

### Slide 9. Conclusion & Public Artifact [4:20–4:45 (25s)]

To conclude, remembering is never authority to act. MEMO V4.0 combines pre-LLM envelope guards, Host custody with derived-lineage invalidation, dynamic multi-tool policy checks, and revision-locked outbox relay—driving committed attack success from 41.3 percent down to zero across three hosted models, with 100 percent non-timeout benign utility and under two milliseconds of Host overhead. Our code, audited 720-trial data, MEMO_V4_Full_Research_Report.pdf, and paper.pdf are all open-source at github.com/IanJ332/Memo. Thank you.

*Visual cue:* Left: 4 V4.0 takeaways. Right: public GitHub repo URL, MEMO_V4_Full_Research_Report.pdf, paper.pdf, and verification commands.
*Transition:* Advance to blank Slide 10 (reserved for owner's recorded demo/video).
