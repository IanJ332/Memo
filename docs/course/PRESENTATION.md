# Course presentation and demonstration outline

Suggested short presentation; durations below are planning allocations, not
observed runtime measurements. No slides/screenshots have been fabricated.

| Segment | Suggested allocation | Evidence to show |
| --- | --- | --- |
| Application and threat | 1 minute | Report-sharing task, attacker-controlled persisted note, separate trusted ACL |
| Authority boundary | 1 minute | Architecture and success/rejection sequence diagrams; current-policy transaction |
| Authentication | 1 minute | Exact Keycloak profile and historical 49-check receipt; fresh runtime status disclosed |
| Live no-model demo | 3 minutes | `sh scripts/demo_nlip_course.sh`; walk through A-E in safe JSON |
| Evaluation and limits | 1 minute | Proposal/decision/delivery separation, scripted denominators, real-model BLOCKED |
| Reproduction and next requirements | 1 minute | Fresh-checkout receipt, platform/cache limits, course/release checklist |

Run the command from the repository root on qualified Intel macOS. Point out the
`DETERMINISTIC_SYNTHETIC_ENGINEERING` label before showing outcomes. For B, compare
the requested `current` recipient against the recorded `intruder` proposal, ON
DENY and empty sink delta. For C, show the before/after policy transition. For D,
show that a higher policy revision still permits an unaffected recipient. For E,
show null proposal/dispatch decision and HTTP 400/401. Close with cleanup fields.

If the live command is unavailable, show [example-output.json](example-output.json)
as **recorded deterministic output**, not a live run. Use no fictitious screenshots.
Optional real Keycloak login requires the guide's already-running daemon/cached
image prerequisites; never suggest the fake issuer is Keycloak. Do not open a
model client, retry the closed request, access a VM or send a real report/email.

Questions to prepare for: Why is stored text still untrusted? Who updates policy?
What happens if revocation races dispatch? Can a plugin override DENY? What is the
actual side effect? Which course requirements remain unverified? Use the bounded
architecture guarantee and actual receipts rather than extrapolating model safety.
