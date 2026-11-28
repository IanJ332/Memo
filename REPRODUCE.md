# Reproduce MEMO locally

Use CPython 3.12 and a repository-local virtual environment. These commands
use synthetic adapters, in-process HTTP tests and existing evidence. Ordinary
reproduction consumes no scientific reservation.

## Application and deterministic admission

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements/core.txt
.venv/bin/python -m pip check
export PYTHONPATH=src:scripts:.
.venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/nlip_phase1 tests/nlip_phase2a tests/nlip_regression
repro_dir=$(mktemp -d)
.venv/bin/python -B scripts/nlip_phase1_evaluate.py "$repro_dir/service.json"
.venv/bin/python -B scripts/nlip_phase1_http_evaluate.py \
  "$repro_dir/http.json" "$repro_dir/service.json"
~~~

The tests include mocked native transports and custody, protocol, Host policy
and harness regressions. The service and HTTP commands each check 27
arm-case executions against the frozen fixture and oracle. IDs and elapsed
times vary.

## Course Host-gate demo

The demo dependency closure is separate from the core environment. Use a
fresh checkout on Intel macOS with CPython 3.12.8, `sandbox-exec` and the
verified wheels listed in `requirements/nlip-minimum-macos-py312.lock`.

~~~sh
MEMLIFE_BOOTSTRAP_PYTHON=/absolute/path/to/repository/.venv/bin/python \
MEMLIFE_WHEELHOUSE=/absolute/path/to/verified-wheelhouse \
sh scripts/demo_nlip_course.sh
~~~

An already qualified checkout-local `.venv` only needs
`sh scripts/demo_nlip_course.sh`. Expect 22 total requests, 16 report
requests and all three cleanup checks. See the [runbook](docs/course/delivery-v1/demo-runbook.md).

## Final dataset and submission audit

~~~sh
.venv/bin/python -I -B scripts/analyze_nlip_final_evidence.py
.venv/bin/python -I -B scripts/audit_memo_release.py
.venv/bin/python -I -B scripts/test_nlip_submission_audit.py
~~~

The analyzer recomputes each arm, each case and all 12 pairs. With authorized
access to the private handoff directory that contains both the archive and
the loose evidence, verify the original bytes and SQLite evidence:

~~~sh
.venv/bin/python -I -B scripts/analyze_nlip_final_evidence.py \
  --original /absolute/path/to/private-handoff
~~~

Add `--export /absolute/path/to/new-directory` to regenerate the derivative
into a new directory. The live harness is retained for provenance and mock
tests. Completed reservations are sealed.

## Historical performance

The release audit reproduces counts, paired hashes and nearest-rank summaries.
A new engineering remeasurement on Intel macOS with the qualified course
environment uses:

~~~sh
sandbox-exec -f scripts/nlip_loopback.sb .venv/bin/python -I -B \
  data/historical/course-host-gate/scripts/measure_nlip_delivery.py run
~~~

The archived runtime writes a fresh attempt under its ignored results
directory. The parent revision and timing environment will differ. See the
[timing definitions](data/experiments/performance/README.md).

## Optional Lean

~~~sh
lean_dir=$(mktemp -d)
(cd formal/lean && lean -o "$lean_dir/Pilot.olean" Pilot.lean)
PYTHONPATH=src:. .venv/bin/python -B formal/lean/conformance.py
~~~

The toolchain pin is Lean 4.36.0. The [Lean README](formal/lean/README.md)
records assumptions and limits.

## Paper

Use Tectonic 0.17.0 and set `TECTONIC_CACHE_DIR` to the prepared ACM
`acmart` cache. Put the versioned bibliography style described in
[the build receipt](paper/citation-build.json) in a temporary build directory.
The repository does not distribute the style. From the checkout root:

~~~sh
set -e
paper_build=$(mktemp -d)
cp paper/paper.tex paper/references.bib "$paper_build/"
curl --fail --silent --show-error --proto '=https' \
  https://raw.githubusercontent.com/borisveytsman/acmart/v1.83/ACM-Reference-Format.bst \
  -o "$paper_build/ACM-Reference-Format.bst"
(
  cd "$paper_build"
  printf '%s  %s\n' 3dda77860fde8c479a3646287325664cf567f09eea37236b5cd9739d46dc68f6 ACM-Reference-Format.bst | shasum -a 256 -c -
  SOURCE_DATE_EPOCH=1792022400 tectonic --only-cached --untrusted \
    -Z deterministic-mode --keep-logs --keep-intermediates paper.tex
)
pdfinfo "$paper_build/paper.pdf"
node scripts/inspect_nlip_paper.mjs "$paper_build/paper.pdf" "$paper_build/inspection.json"
~~~

Set `MEMLIFE_QA_NODE_MODULES` to the directory with `pdf-lib` 1.17.1 and
`pdfjs-dist` 5.6.205. The article has five main pages and six total.
The [Track 3 rubric](docs/course/COMPLIANCE.md) is verified. Instructor
approval and external interoperability remain unverified.

## Add a new rule or test

Implement a trusted extension with the five-argument `authorize_tool_call`
signature from [security.py](src/memlife/nlip/security.py). Return a
`SecurityDecision` with the current policy revision and pass the instance to
`SecurityRegistry(extensions=[...])`. The mandatory recipient gate runs
first. Extensions can veto ALLOW.

Add rule tests under `tests/nlip_phase1/` with the existing synthetic fixture
and sink. Add native adapter regressions under `tests/nlip_phase2a/` with a
mocked transport. Add separate fixture identities for new scientific coverage.

## Historical Freeze v1 source reconciliation

Read the committed original-derived, supplement and combined JSONL rows.
This command checks exact per-run identity and equality across the sources
and preserves the original OpenViking S0 r2 error.

~~~sh
review_dir=$(mktemp -d)
.venv/bin/python -I -B scripts/research/summarize_lifecycle_history.py \
  --output "$review_dir/freeze-v1.json"
~~~

The historical rows measure provider lifecycle surfaces. The
[study index](data/historical/README.md) records private-original access
prerequisites and which questions remain unresolved.

Historical tests that exercise sealed R1-AV admission require the exact
accepted source checkout. Set `MEMO_R1_AV_ACCEPTED_SOURCE` to that checkout
when authorized to inspect it. The tests verify its original pins and use
mocked transports. Historical V5 tests that need access-controlled manifests
skip when those files are absent. The public Freeze v1 checks still verify
the included original-derived and supplemental identities. They also
check the raw original when it is supplied at its documented historical path.
