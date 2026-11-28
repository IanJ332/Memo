<!-- SPDX-License-Identifier: MIT -->
# Submission qualification, 14 October 2026

**SUBMISSION_FORMAT_VERIFIED / DRAFT / PUBLICATION_HOLD.** Four main-content pages, one separate references page, five total. This verifies the supplied ACM and length constraints; it does not replace the unavailable complete original Track 3 handout or resolve missing scientific results.

Current artifacts: [PDF](../paper.pdf), [source](../paper.tex), [bibliography](../references.bib), [build receipt](build-receipt.json), [PDF checks](pdf-inspection.json), [compiler diagnostics](compiler-diagnostics.txt), [claims table](claims-evidence.csv), [evidence audit](evidence-audit.json), [performance applicability](performance-applicability.md), [presentation review](presentation-review.md), [publication checklist](publication-checklist.md), [course matrix](compliance-matrix.md), [decisions](decision-register.md), and [missing results](../missing-results.md).

The original `manifest.json`, `compilation.json`, test/wire/demo/performance receipts, PPTX and raw performance attempts remain historical and unchanged. The original manifest describes the original package at `2243dadc`; the new qualification manifest describes these updates. Historical unavailable-PDF statements are superseded by this qualification, not retroactively rewritten as successful observations.

## Rebuild the PDF

Keep the source open in the built-in LaTeX editor. Its final compilation passed. The export script uses the same bundled engine because the editor compiler API returns diagnostics without exporting a saved PDF. No TeX installation or plugin was installed.

Prepare a writable copy of the app compiler's existing Tectonic cache, with the bundle identity and acmart class hash in `build-receipt.json`. The editor's initial compilation populated missing official template resources; export runs use `--only-cached` and do not download them. In this qualification, the copy is `/tmp/memlife-paper-qualification/cache`.

```sh
MEMLIFE_TECTONIC=/Applications/ChatGPT.app/Contents/Resources/tectonic/tectonic MEMLIFE_TEX_CACHE=/tmp/memlife-paper-qualification/cache sh scripts/build_nlip_paper.sh
```

The script uses an owned temporary build directory, fixed metadata epoch and Tectonic deterministic mode. Two independent directory builds produced identical PDF bytes. A different engine/cache/platform is outside that byte-identity qualification. Raw logs/auxiliary files go to ignored `.local/paper-qualification/`; the PDF goes to the documented delivery path. Failure before successful export leaves the previous PDF in place; compare source and PDF hashes against the current receipt before relying on it.

## Check evidence without executing experiments

From the repository root, using its existing `.venv`:

```sh
.venv/bin/python -I -B scripts/test_nlip_submission_audit.py
.venv/bin/python -I -B scripts/audit_nlip_submission.py --output /tmp/nlip-submission-audit.json
sh -n scripts/build_nlip_paper.sh
node --check scripts/inspect_nlip_paper.mjs
```

Seven focused controls cover actual receipts and tampered counts, sample allocation, missing processes, paired inputs and evidence hashes. They are separate from the historical 1,214-ID inventory. The audit imports no application/model modules. Original private JUnit files are verified when available; a clean checkout retains their sanitized counts and hashes in the committed evidence audit. The full 1,195-pass suite was not rerun.

For PDF inspection, set `MEMLIFE_QA_NODE_MODULES` to the bundled QA node_modules directory containing `pdf-lib` 1.17.1 and `pdfjs-dist` 5.6.205, then run:

```sh
node scripts/inspect_nlip_paper.mjs docs/course/delivery-v1/paper.pdf /tmp/nlip-pdf-inspection.json
```

Render with Poppler `pdftoppm -r 90 -png docs/course/delivery-v1/paper.pdf /tmp/nlip-paper`. Inspect every page; programmatic bounds alone do not establish readable layout.

## Demo and result reproduction

The established one-command demo remains `sh scripts/demo_nlip_course.sh`, with `MEMLIFE_BOOTSTRAP_PYTHON` set to a repository `.venv/bin/python` and `MEMLIFE_WHEELHOUSE` to the approved 19-wheel cache. Its historical clean-checkout receipt passed all five scenarios. The launcher denies external networking and uses only loopback for synthetic traffic. The runbook remains authoritative for its prerequisites. This qualification does not run the demo again or start Keycloak.

`performance.json` names the immutable raw attempt. The audit checks all 1,320 rows and reproduces the reported nearest-rank summaries from those rows; it does not remeasure HTTP latency. A future separately desired deterministic remeasurement is `sandbox-exec -f scripts/nlip_loopback.sb .venv/bin/python -I -B scripts/measure_nlip_delivery.py run`, which creates a new attempt; it must never replace the preserved attempt. That command is documentation, not an execution performed here.

No model, held-out study, provider or Jetstream request occurred. No ledger was reopened, no protocol was frozen, and no push, publication or merge occurred.
