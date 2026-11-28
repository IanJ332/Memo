# Actual course-demo verification

Date: 2026-10-14, America/Chicago. Parent:
`30eb9e9f44c998ee34406f3645f579efec072b69`. Exact tested executable source:
`ff709d16ebb934191ed10509e4f6e9d1160af43e`. Subsequent delivery changes are
documentation/receipts only. Detailed commands, counts, durations and sanitized
receipt hashes are in [verification.json](verification.json).

**VERIFIED:** offline cache-available Intel macOS/CPython 3.12.8 reproduction.
**NOT_EXECUTED:** Linux, cold-cache dependency acquisition, fresh Keycloak runtime,
production hosting and real-model evaluation. No new inference, VM action, real
report/email delivery or closed-ledger recovery occurred.

| Actual check | Outcome | Recorded duration |
| --- | --- | ---: |
| Core offline suite under deny-all-network | 233 passed; 3 loopback cases deselected | 12.411 s JUnit suite |
| Loopback course/HTTP/transport suite before final two launcher controls | 12 passed; 27 unrelated forensic cases deselected | 1.506 s JUnit suite |
| Exact final-source course controls | 8 passed, including both new launcher controls | 1.027 s JUnit suite |
| Source checkout one-command demo | PASS; 16 report + 6 setup HTTP requests; cleanup verified | 1.282 s wall |
| Local clone without hard links | PASS; exact tested source; no `.venv`/private cache initially | 0.441 s wall |
| Fresh checkout missing bootstrap settings | Expected exit 2; no environment created | 0.017 s wall |
| Fresh checkout missing wheels | Expected exit 2; no environment created | 0.134 s wall |
| Fresh offline setup + one-command demo | PASS; exact 19-wheel install; identical safe output | 6.077 s wall |
| Fresh checkout demo/HTTP smoke | 11 passed | 1.126 s JUnit suite |
| Fresh dependency integrity/isolation controls | 18 passed | 1.465 s JUnit suite |
| Fresh checkout repeated demo using own environment | PASS | 1.240 s wall |
| Fresh `pip check` under network denial | No broken requirements | 0.297 s wall |
| Fresh owned checkout removal | PASS; temporary directory absent | Asserted after context exit |

Across the relevant final runs, **247 distinct tests passed, zero final failures**:
233 offline and 14 HTTP/course/launcher controls. The fresh 11+18 checks repeat
existing cases; they are not 29 additional distinct tests or scientific observations.
These elapsed durations are execution receipts, not performance-overhead estimates.

## Commands and cleanup

The exact launch command verified both in an existing environment and a fresh
checkout is:

```sh
sh scripts/demo_nlip_course.sh
```

Fresh setup uses the two documented local variables:

```sh
MEMLIFE_BOOTSTRAP_PYTHON="$REPO_VENV_PYTHON" MEMLIFE_WHEELHOUSE="$VERIFIED_CACHE" sh scripts/demo_nlip_course.sh
```

The verification clone was made from the local source with `git clone --no-hardlinks`;
it did not fetch a remote, copy `.local`, share an environment or acquire dependencies.
Its own `sys.prefix` was verified as a directory identity, separately from the base
interpreter. Dependency tests verified installed closure/RECORD integrity, isolation,
PKCE/JOSE APIs and observed OS network denial. Its Git status stayed clean.

Each short-demo run checks actual synthetic delivery deltas against the recorded
proposal and gate decision. Normal completion verifies no temporary DB directory,
listener or owned thread remains. An injected application failure test separately
confirms data/listener cleanup. The fresh checkout/environment is deleted after
verification. The source checkout's `.venv` is retained for reproduction, ignored by
Git; private test XML/logs are ignored and excluded from release.

## Preserved failures and corrections

1. Initial test grouping placed three actual loopback fixtures under deny-all-network:
   233 passed / 3 failed. They subsequently passed under the existing loopback-only
   profile. No remote network permission or core application change was needed.
2. A read-only review launch was rejected by the outer sandbox at `sandbox_apply`,
   exit 71, before Python. Authorized local execution applied the same deny-network
   profile and passed. This initial launch was not recorded as an application PASS.
3. First fresh-checkout verification exposed a macOS shell failure-status bug:
   missing bootstrap-variable expansion printed an error but EXIT cleanup returned
   0. Commit `ff709d1` uses explicit rejection/exit 2. Two behavioral launcher controls
   cover missing settings and preservation of dangling environment links.
4. A later verification-harness assertion compared `/var` versus `/private/var` path
   text. Setup/demo had passed. The harness now compares venv directory identities;
   no application change was made. The owned failed clone still unwound and was removed.

Original failed/private receipts remain preserved. Final receipts are new outputs,
not replacements of those observations.

## Historical qualification and preservation

Keycloak's historical receipt has 49 checks and two successful real code exchanges.
The current auth/session, policy, gate, dispatcher and HTTP bridge bytes match its
receipt. `app.py` differs by the inherited model-outcome exception import/handler;
identity/login/callback/logout method ASTs are identical. Whole-current-build real
Keycloak runtime remains NOT_EXECUTED because the daemon was stopped. The source
review is not a runtime substitute.

All **429 parent tracked paths** retain their Git object identities. New files are
additive. Core security code, frozen attempts, old results/receipts, dependency lock,
course corpus, scientific status and closed ledger are unchanged. Freeze v1 canonical
SHA-256 is still `0e02a86deb1864ecfc0627d4f313642454101b73fa02acdbe6bbc34479fd349b`.
The main demo does not read or write a study ledger.

The original course PDF was not available for a fresh read/hash verification.
[Course checklist](COURSE_CHECKLIST.md) therefore records provisional evidence and
the explicit source/compliance blocker. No instructor approval or real-model result
is inferred. Publication remains HOLD pending the [release review](RELEASE_REVIEW.md).
