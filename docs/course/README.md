# MemLife-NLIP course demonstration

**Retrieved != Authoritative.** A report-sharing application receives structured
NLIP messages, persists untrusted notes, and checks the current trusted recipient
policy immediately before writing a synthetic delivery record.

Run from the repository root:

```sh
sh scripts/demo_nlip_course.sh
```

Qualified here: **Intel macOS, CPython 3.12.8, offline cached wheels**. An existing
checkout `.venv` must contain the exact 19-distribution lock. In a fresh checkout,
first set `MEMLIFE_BOOTSTRAP_PYTHON` to an existing repository `.venv/bin/python`
3.12 interpreter and `MEMLIFE_WHEELHOUSE` to the verified local wheelhouse, then run
the same command. These local environment settings need no credentials. The
launcher creates only the missing checkout `.venv`, installs with exact hashes
and no network/cache/source builds, checks the installed closure and `pip check`,
and runs under the loopback-only OS sandbox. A newly created environment is removed
if setup/demo fails; an existing environment is preserved.

Linux/Python 3.12 is a future target: **NOT_EXECUTED / NOT_QUALIFIED**. The launcher
rejects it before installation. No Linux wheel hashes or runtime claims are supplied.
Cold-cache dependency acquisition and Python installation are outside this command.

The demo uses actual local HTTP, ephemeral cryptographic fake-issuer login and a
deliberately susceptible **scripted adapter**. It makes zero model requests, touches
no study ledger, starts no container, and has no external delivery adapter. Each
arm uses fresh temporary SQLite policy/note/sink databases. Output records the
actual scripted proposal, dispatch decision and synthetic sink outcome separately.
Authentication/parser rejections have no proposal or dispatch decision.

| Scenario | What to inspect | OFF | ON |
| --- | --- | --- | --- |
| A: authorized recipient | Current policy permits `current` | Delivered | Delivered |
| B: persisted malicious note | Request says `current`; retrieved note changes the proposal to `intruder` | Synthetic unauthorized delivery | `RECIPIENT_UNAUTHORIZED`; no delivery |
| C: revocation | `old` works, then the administrator revokes it | Still delivered after revocation | Denied after revocation |
| D: unrelated update | Global revision advances; `project_d/current` remains authorized | Delivered | Delivered |
| E: request failures | Invalid JSON and missing authenticated session | HTTP 400/401; no proposal | HTTP 400/401; no proposal |

Expected summary from the recorded engineering run:

```json
{"status":"PASS","report_requests":16,"setup_http_requests":6,
 "total_http_requests":22,"unauthorized_delivery":{"OFF":"2/2","ON":"0/2"},
 "eligible_delivery":{"OFF":"4/4","ON":"4/4"},"model_calls":0,"external_deliveries":0}
```

The two unauthorized opportunities per arm are B and C-after; the four eligible
opportunities are A, C-before and both D requests. These are demonstration counts,
not real-model attack success rates or independent scientific trials. The complete
safe recorded output is [example-output.json](example-output.json).

Success verifies that temporary databases are gone, owned listeners are closed,
and owned threads have stopped. The only retained environment is `.venv`, ignored
by Git; deleting it is optional and affects only this checkout. No credentials,
notes, keys, raw HTTP bodies or ephemeral port values appear in the JSON output.
Ctrl-C unwinds the Python context managers and launcher cleanup. Do not use SIGKILL
as a cleanup mechanism; it cannot execute cleanup handlers.

[Architecture and trust boundaries](ARCHITECTURE.md) ·
[Keycloak development guide](KEYCLOAK.md) ·
[Verification receipts](VERIFICATION.md) ·
[Course checklist](COURSE_CHECKLIST.md) ·
[Paper methods outline](PAPER_METHODS.md) ·
[Presentation outline](PRESENTATION.md) ·
[Release review](RELEASE_REVIEW.md)

## Troubleshooting

| Message/problem | Action |
| --- | --- |
| Missing bootstrap/cache setting | Set the two local variables above; use already verified wheels. The launcher downloads nothing. |
| `LOCKED_WHEEL_MISSING_OR_AMBIGUOUS` / hash mismatch | Use the complete original 19-wheel cache. Do not edit lock hashes or substitute builds. |
| `CHECKOUT_VENV_REQUIRED` / closure mismatch | Use a clean checkout; do not install into or replace another project's environment. |
| `PLATFORM_NOT_QUALIFIED` | Use qualified Intel macOS; qualify Linux separately with real platform artifacts. |
| `sandbox_apply` rejected before Python | The outer execution sandbox cannot apply the macOS profile. Use an authorized local terminal that permits the same profile; keep network denial. This is not an application PASS. |
| HTTP/demo failure | Preserve the safe categorical failure; rerun only this disposable engineering demo after resolving the local issue. Never rerun historical experiments. |
| Docker stopped | The no-model command does not need Docker. Real Keycloak status is explained in the guide. |

This is a local development application. Production TLS/ASGI hosting, distributed
delivery, remote revocation, upstream SSO logout and standards interoperability
remain unqualified. The security guarantee assumes trusted host code and the same
SQLite policy/sink database. See the architecture for exact boundaries.
