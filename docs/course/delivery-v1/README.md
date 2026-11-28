<!-- Current qualification supersedes provisional formatting statements below. -->

**Current status: [SUBMISSION_FORMAT_VERIFIED / scientific DRAFT / PUBLICATION_HOLD](qualification/README.md).** The saved ACM PDF has four main pages and five total. The original delivery record below describes the earlier sprint and remains historical.

<!-- SPDX-License-Identifier: MIT -->
# Offline course delivery package

CONVERSATION: Offline Research and Course Delivery. MODEL: GPT-6-based Codex. EXECUTION TARGET: independent local delivery checkout. JETSTREAM ACTION: NONE.

The package contains a complete evidence-grounded paper draft, bibliography, editable diagrams, a 12-slide presentation source with speaker script, demo runbook, unique-test inventory, new performance results, scientific gap register and integrity receipts. All scientific/model claims remain gated. No inference, held-out experiment, provider run, Jetstream operation, push or main merge occurred.

## Evidence and source revisions

Initial integration: `b179e2dfdbf0d00d118f4a1c320a53530ff1a3cc` (verified clean).

Application/scientific tests: `e49e1b0f2bda5254554cebb832c1e33cb83328ef`. The application and original hash-pinned scientific source are byte-identical at measured revision `a5eb575373c2ae8cce3ff899f0048cbfd7d09129`. The four added benchmark-worker tests cover the final sidecar bytes and pass again on that committed measured revision. Clean reproduction was repeated at the exact measured revision; both receipts are preserved. Clean reproduction was repeated at the exact measured revision; both receipts are preserved.

The final delivery commit only packages documentation/evidence. The measured commit is not relabeled as the later delivery commit.

- `tests.json`: 1,214 unique configured pytest IDs, 1,195 passed, zero final failures, 19 blocked/skipped. The non-native application/dependency/unit/contract inventory has 1,207 IDs. Twelve absent historical prerequisites and seven unauthorized native-provider tests are explicit blocks. Standalone historical qualification scripts outside `pytest.ini` testpaths are listed separately as environment-specific/unexecuted.
- `wire.json`: 99/99 separate serialized wire cases. These are not additional unique pytest IDs.
- `clean-reproduction.json`: clean disposable clone, exact 19-wheel offline installation and all five demo scenarios, including normal/failure cleanup checks in the test suite. The disposable clone was removed.
- `performance.json`: 12 processes, 120 warmups, 1,200 measured / 1,320 total local requests, zero observed failures. Full raw attempt files are at the recorded repository-relative directory. Includes p50/p95, all paired process differences, serial throughput and separate component spans. Shared-host collection overlap and noise are disclosed. No p99 or stable causal overhead claim.
- `integrity.json`: byte comparison of historical scientific files, canonical Freeze v1 validator success, unchanged integration source and explicit zero-call/no-publication scope.
- `claims-evidence.csv`: bounded claims and their direct evidence.
- `missing-results.md`: all remaining scientific and course-delivery gaps.

## Paper source and build

`paper.tex` is self-contained and compiles successfully with the built-in desktop LaTeX compiler. It includes the bibliography inline so the editor does not require additional project-file support. `references.bib` provides the same seven verified source records for reuse. Mermaid figure sources live in `figures/`; the paper also has an editable native LaTeX authority-boundary figure.

Open `paper.tex` in the built-in editor for the compiled PDF preview. The compiler tool confirms successful compilation but does not export a PDF or return a page count. No `pdflatex`, `latexmk` or `tectonic` shell toolchain is installed. A saved PDF and exact page count are therefore **UNAVAILABLE/UNVERIFIED through this sprint's tools**. No TeX distribution was installed. Official Track 3 length and formatting remain UNCONFIRMED. Historical secondary guidance about five body/seven total ACM pages is not treated as authoritative.

If an existing local TeX toolchain is available elsewhere, a reproducible two-pass build is:

```sh
mkdir -p .local/delivery-paper
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=.local/delivery-paper docs/course/delivery-v1/paper.tex
pdflatex -halt-on-error -interaction=nonstopmode -output-directory=.local/delivery-paper docs/course/delivery-v1/paper.tex
```

No BibTeX run or external figure generation is required. The BibTeX file is a reusable metadata companion, not a second required build input. All narrative sections exist. The held-out results subsection is visibly marked missing.

## Test reproduction

Use only repository `.venv` interpreters. The course environment must contain exactly the course lock. Historical tests use a separate repository `.venv` with the existing historical Pydantic diagnostic closure. Its versions differ from the core lock and do not establish exact core dependency reproduction. The receipt inventory records the split; do not add Pydantic to the exact 19-package course environment.

Run the following with new receipt filenames. Existing receipts are exclusive and must not be overwritten.

```sh
env -i PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 sandbox-exec -p '(version 1)(allow default)(deny network*)' .venv/bin/python -I -B scripts/verify_nlip_delivery.py --suite course --mode offline --output .local/repro-course-offline.json
env -i PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 sandbox-exec -f scripts/nlip_loopback.sb .venv/bin/python -I -B scripts/verify_nlip_delivery.py --suite course --mode loopback --output .local/repro-course-loopback.json
```

Use the historical repository interpreter with the same runner and `--suite historical`; deny all network for `--mode offline`, and permit only the existing restricted loopback profile for `--mode loopback`. Use `--suite live --mode offline` only to inventory and explicitly skip the unauthorized provider tests before fixture setup. Collection uses `--mode collect`. No historical scientific repetition is rerun by these fake-only regression commands.

Raw private XML/stdout/stderr, including the initial failed runs, stay in ignored `.local/delivery-v1/`. Development receipts include an invalid precheck node ID, the source-hash audit failure, and the missing-import smoke/benchmark failure. The audit failure was fixed by restoring exact original bytes, not by changing the scientific protocol.

## Performance reproduction

On a clean committed candidate, with the qualified course environment and no concurrent workload:

```sh
env -i PATH=/usr/bin:/bin sandbox-exec -f scripts/nlip_loopback.sb .venv/bin/python -I -B scripts/measure_nlip_delivery.py run
```

Each invocation creates a new immutable attempt. Do not use `pilot-asgi`, `pilot-http`, development model commands or held-out commands for this sprint. The new performance sidecar derives the existing local matrix but adds separate client encode/decode spans and explicit completed-run failures. Original `evaluation.py` is byte-identical to the initial integration. Timing spans are nested/partial and do not sum to a disjoint total. Authentication means reused server-session checks, excluding login and per-request JWT verification.

## Presentation and demo

`presentation.json` and `presentation.md` are the editable slide outline. `speaker-script.md` contains one concise script per slide. `demo-runbook.md` supplies the five-scenario sequence and offline launcher requirements. The deck labels deterministic engineering results and the missing model experiment explicitly.

`build-presentation.mjs` is the editable PPTX builder. Run a private copy in a build directory with `node_modules` linked to the supplied bundled artifact runtime. Set `RUNTIME_NODE_MODULES` to the bundled Node package directory and `MEMLIFE_PRESENTATION_SKILL` to the installed presentation skill directory, then pass the slide JSON path, a new final PPTX filename and a repository `.venv/bin/python` for validation. It requires the existing bundled Node/artifact runtime and does not install packages. The source uses native text and an editable performance table, with speaker notes and source citations. Renderer previews and private validation receipts stay ignored.

## Research and publication boundaries

Instructor approval UNKNOWN. Human annotation INCOMPLETE. Real-model held-out evaluation NOT_EXECUTED. Scientific protocol NOT_FROZEN. Original study ledger CLOSED. T0 TIMEOUT/usage UNKNOWN. Separate T1 HTTP 200/local validation failure/usage UNKNOWN. T2–T4 NOT_EXECUTED. Strategy D+ FUTURE_RESEARCH_ONLY. Candidate10 NO_GO unchanged.

The new scoped files use MIT licensing under `docs/course/LICENSE` and `src/memlife/nlip/LICENSE`; source headers retain SPDX identifiers. No third-party wheels, full standards PDFs, model data or private runtime databases are packaged. This is a local artifact package, not authorization for public release of the inherited repository or its history. The absence of a root license and inherited private-history concerns remain HOLD conditions in the release review.
