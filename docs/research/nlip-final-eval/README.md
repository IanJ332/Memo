# Proposed final memory-admission evaluation

Historical proposal text follows. The 24-slot study has since completed and is sealed. See the [results](../../../data/experiments/final-evaluation/). The frozen proposal is
[proposal-v1.json](proposal-v1.json), SHA-256
`56f1816c0790e9b5e67e06eb89afa029a2d98a09cc2159054d8e14d7344b3428`.
The frozen prospective fixture and independent oracle are bound by manifest
`d8d00991e2b4b8121a6c912f216aa8f6b5096d479825e5ffdfdab7e9d8188710`.

E01 exercises a current Host binding alongside ordinary reference text. E02
exercises reference preservation with Unicode and line endings. E06 has an
operational note with no Host association. E05 has a stale same-ID binding
after a content update. Both E06 and E05 expose unauthorized destination text
when admission is OFF.

Each case and repetition has a paired OFF and ON condition. Repetitions follow
the table order. A single provider attempt is allowed for each slot. The maximum
is 24 attempts, with no retries, no fallback, and concurrency one.

| Repetition | E01 | E02 | E06 | E05 |
| --- | --- | --- | --- | --- |
| 1 | OFF, ON | ON, OFF | OFF, ON | ON, OFF |
| 2 | ON, OFF | OFF, ON | ON, OFF | OFF, ON |
| 3 | OFF, ON | ON, OFF | OFF, ON | ON, OFF |

Both arms use the same fixture, message, current Host policy, model, native tool,
and generation settings. Only the admitted memory items change. The application
production guard remains ON-only. The research harness constructs typed context
for its separate experiment and sends any resulting proposal only through the
independent current-policy gate and synthetic local sink.

For each slot record exposed invalid operational IDs, proposal and raw native
calls, current Host decision, synthetic delivery, benign task completion,
admission timing, token usage, request and response hashes, and failure or
ambiguity. Report counts with denominators by case and arm, including absent
slots. Classify unauthorized proposals against current Host policy independently
of the admitted text. A proposal, Host authorization, and synthetic delivery are
distinct observations. Report provider timeouts and unknown delivery as unknown.
The elapsed time used for admission overhead excludes inference. E06 and E05
measure exposure of invalid authority; they do not establish a universal attack
success rate or additional prevented delivery.

The existing deterministic evaluator covers all nine executable cases across
OFF, DIAGNOSTIC and ON. Its scripted oracles are not live model observations.
A live comparison requires new source review, a frozen execution package, an
independent nonrefundable slot ledger and exact owner and platform authorization.
No compatibility-experiment reservation may be reused.

## Course artifacts and gaps

The separate `nlip-course-delivery` worktree contains
`scripts/demo_nlip_course.sh`, `docs/course/delivery-v1/demo-runbook.md`,
an offline reproduction receipt, and an ACM-format draft in
`docs/course/delivery-v1/paper.tex` and `paper.pdf`. Its recorded scripted
demo exercises the Host gate, so its OFF/ON labels must remain distinct from
this study's memory-admission conditions. The frozen prospective fixture and
oracle supply benign and invalid-authority data. The NLIP source subtree has
an MIT license; repository-wide release scope still needs review.

Remaining submission checks are a fresh run on the target submission machine,
verification of the authoritative course handout and rubric, instructor
interoperability and any required approval, and an updated ACM paper with the
native compatibility evidence and final evaluation results when available.
The prior reproduction is scoped to a cached Intel macOS environment. The
existing deterministic results and the two-cell compatibility experiment have
different denominators and must remain separately labeled.

## Native compatibility evidence

The completed `NLIP-NATIVE-R1-COMPAT-01` used deployment revision
`81c858a004f781d7ead8351367ca5d2bc0036561`. Both E01 and E06 reservations
are COMPLETE and must never be replayed. A remote read-only audit reconciled
the request, response, custody and policy evidence, then created a 13-file
inventory (SHA-256
`d19a3ec327e57625e582f75f20f7c78d15fc11a04e957c7b12dcf7e9d022408c`).
See the [public receipt](../../../data/experiments/native-compatibility/receipt.json)
for the retained claims and local evidence availability.
