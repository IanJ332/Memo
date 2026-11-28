# Release privacy, licensing and attribution review

**Publication HOLD.** No push, merge, upload or public release occurred. The full
inherited repository/history is not a cleared course release. Historical research
artifacts are preserved unchanged.

The read-only review command is:

```sh
env -i PATH=/usr/bin:/bin sandbox-exec -p '(version 1)(allow default)(deny network*)' .venv/bin/python -I -B scripts/review_nlip_course_release.py
```

[release-review.json](release-review.json) records the exact proposed source scope,
bounded pattern findings, installed third-party license-file hashes and offline
Keycloak configuration checks. The scanner prints categories/relative filenames,
never matching credential/path values. Pattern scanning is not exhaustive secret
detection or clearance of Git history.

## Scope and license findings

The proposed minimal scope is the demo launch/review code, core NLIP import closure,
course documentation, its HTTP/demo tests and the historical dependency manifest/
lock. The existing application imports a model-outcome exception from `jetstream.py`,
which in turn requires the model-ledger/diagnostics modules; these source files are
therefore listed, but the course launcher constructs no model client and accesses
no model ledger. All other scientific providers, corpora, raw artifacts and model
execution CLIs are outside this proposed scope. This is an allowlist for review,
not a built package or publication instruction.

- `src/memlife/nlip/LICENSE` grants MIT for the standalone NLIP implementation.
  New course scripts/tests carry MIT SPDX identifiers; [LICENSE](LICENSE) covers
  the newly created delivery files explicitly. No repository-wide license exists.
  Existing `src/memlife/__init__.py` and `tests/conftest.py` lack explicit scoped
  license notices; clarify their redistribution rights before a scoped release.
  No broad relicensing or historical source modification was performed.
- Dependency lock provenance and version/license identifiers remain the existing
  [manifest](../engineering/nlip-minimum-dependencies-v1.json). The installed 19
  distributions' license/NOTICE files are inventoried with hashes. Licenses include
  MIT, MIT-0, BSD variants, MPL-2.0, Apache-2.0 alternatives and PSF-2.0. Preserve
  applicable notices if distributing binaries; wheels are not packaged here.
  License presence does not certify every bundled component's obligations.
- Keycloak is the historical digest-pinned Apache-2.0 image; do not redistribute
  image layers or generated realm/TLS/session artifacts in the source release.
- Demo prose is newly authored synthetic data embedded in the runner. No external
  benchmark/dataset or course PDF is included. Other repository datasets and their
  licenses do not become approved release inputs by being inherited.
- The dependency manifest contains historical cryptography advisory information;
  it is preserved, not a current vulnerability audit or production approval.

## Release checklist

- [x] Audit new tracked source/docs for private host paths, JWT/service-token/private
  key literals and runtime/binary artifacts; manually review any pattern findings.
- [x] Keep `.venv`, wheel caches, runtime databases, credentials/keys, unredacted logs,
  local contexts and raw JUnit files outside Git. Demo output contains safe synthetic
  identifiers and no request headers/session material.
- [x] Keep frozen historical evidence unchanged; record inherited private-path
  findings instead of sanitizing originals in place.
- [x] Preserve the exact dependency lock and inventory license-file provenance.
- [ ] Resolve first-party license scope for every proposed release file.
- [ ] Build a separately authorized scoped source package with its own root README,
  license/attribution and self-contained evidence pointers; validate its fresh setup.
- [ ] Audit all package members and any published Git history, including indirect
  private-path exposure and dataset permission, beyond these bounded patterns.
- [ ] Resolve Linux/cache distribution policy if claiming portable installation.
- [ ] Recheck dependency advisories and production suitability for an actual deployment.
- [ ] Obtain release approval and course submission instructions, then publish only
  the approved scope. This task performs no publication action.

The proposed scope has no retained credentials, databases or wheel artifacts.
Inherited files contain private host paths; names/categories are recorded without
values. A public release must exclude those files or use a separately reviewed
derived package while preserving the originals.
