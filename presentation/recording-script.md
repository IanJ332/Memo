<!-- SPDX-License-Identifier: MIT -->
# MEMO Pitch and Demo Recording Script

**Presenter** · Jisheng Jiang, University of Illinois Urbana-Champaign  
**Deck** · `MEMO_Presentation.pptx`  
**Target** · 4:15, including time to point out evidence. Rehearse once and check the recording against SafeOSE’s 3–5 minute window.

Use the saved local demo captures on slides 4, 6 and 7. Keep the loopback labels visible. The demonstration used a synthetic SQLite sink, zero hosted model calls and zero external deliveries. Slide 9 reports a separate, sealed hosted study.

| Slide | Time | Visual cue |
| --- | --- | --- |
| 1 · Introduction | 0:00–0:15 | Open with the report-sharing example. |
| 2 · Threat model | 0:15–0:35 | Point out the permission change. |
| 3 · Prior evidence | 0:35–0:55 | Point to the metadata result. |
| 4 · Authentication | 0:55–1:20 | Point to login and the rejected token check. |
| 5 · Architecture | 1:20–1:45 | Follow the memory and tool checks in order. |
| 6 · Admission demo | 1:45–2:15 | Pause on the `PRE_HANDOFF` decisions. |
| 7 · Dispatch demo | 2:15–2:50 | Show the `deliveries` and `audit` results. |
| 8 · Offline ablation | 2:50–3:20 | Compare baseline, filter and Full MEMO. |
| 9 · Hosted study | 3:20–3:45 | Show exposure, benign completion and the delivery null. |
| 10 · Cost and assurance | 3:45–4:05 | Separate function time from HTTP latency. |
| 11 · Limits and artifact | 4:05–4:15 | Close on the repository. |
| 12 · Reserved | — | Keep blank until inserting the owner-recorded video. |

## Narration

### 1. Introduction

> I’m Jisheng Jiang from the University of Illinois. MEMO studies what happens when an agent remembers an instruction after permission changes. We check what memory enters the model and what actions can actually run.

### 2. Threat model

> Imagine a report-sharing assistant that remembers last week’s recipient. Their access was revoked today, but the old note still appears in search. The Host checks current permissions independently, before an authorized proposal can reach the report sink.

### 3. Prior evidence

> Our provider studies gave two reasons to keep authority with the Host. A record disappearing from lookup only shows nonvisibility on the surfaces we checked. In the Mem0 audit, the baseline misclassified five records, and versioned custody checks corrected all five.

### 4. Authentication

> This capture shows the local NLIP app completing OAuth login with PKCE and receiving an ordered message with six submessages. The final line shows the app rejecting a token with insufficient scope. The report maps these checks to specific ECMA-434 security objectives.

### 5. Architecture

> The admission gate checks exact record bytes and their active Host custody binding before inference. It keeps ordinary notes in a reference channel. The tool gate then checks current report permissions inside the same transaction as the synthetic delivery. Extensions can deny additional proposals.

### 6. Admission demo

> These logs come from a real loopback HTTP run with zero hosted model calls. Follow the three audit decisions. The current record enters operational context, the revoked record stays out, and the ordinary note remains available as reference. The audit stores the decision before context reaches the adapter.

### 7. Dispatch demo

> The approved request commits one synthetic delivery. The denied requests leave the delivery count unchanged. The reason codes show which controls rejected them, and the audit shows the transaction decision separately from its effect. The adjacent capture shows the developer test run on Windows.

### 8. Offline ablation

> The offline ablation covers 40 scenarios across six arms, using a scripted adapter. Unauthorized synthetic deliveries fell from 24 of 24 in the baseline to zero of 24 with Full MEMO. The filter alone falsely rejected four of 16 benign cases. Full MEMO completed all 16.

### 9. Hosted study

> In the separate hosted study, admission removed invalid operational exposure in all six affected pairs and preserved six of six benign completions. Both arms recorded zero unauthorized deliveries. They shared the Host tool gate, and the task named the eligible recipient.

### 10. Cost and assurance

> Median paired admission overhead was about five microseconds. The local Type-3 check took about 18 microseconds. Durable SQLite writes dominated the larger local HTTP cost. Lean checks three invariant families in an abstract model.

### 11. Limits and artifact

> These findings cover a synthetic sink and a trusted Host. The repository describes the software and how to review the evidence.

## Recording and handoff

Record slides 1–11 while explaining the saved traces. Use a readable crop or zoom during the demo. Keep slide 12 blank until you have the real recording. Put the accessible video link in the course README after recording. Verify viewer access to that link separately, then use the instructor-required in-class slides for the course ZIP.
