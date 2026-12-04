# Reproduce MEMO

The release verification uses CPython 3.12, a local SQLite sink, and saved evidence. It makes zero hosted model calls.

## Set up and run the public defensive smoke test

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements/core.txt
.venv\Scripts\python.exe -m pip check
$env:PYTHONPATH = "src;."
.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/nlip_public/test_v2_defense.py
```

On POSIX, use `python3.12 -m venv .venv`, `.venv/bin/python` and `PYTHONPATH=src:.` in the corresponding commands. The test uses an ordinary multi-part report request over loopback, confirms the authorized delivery, revokes its recipient through the Host policy API and confirms that the next request leaves the synthetic delivery count unchanged. A local fixture issues the test session.

## Verify saved outcomes

From the repository root, use the local interpreter:

```sh
.venv/bin/python -B analysis/reproduce_all.py --output memo-summary.json
.venv/bin/python -X utf8 -I -B scripts/audit_memo_release.py
```

Compare the output file with `analysis/reproduced_summary.json`. [v2 evidence digests](DATA_MANIFEST.v2.json) bind the three saved v2 inputs and reference output. The result analysis reads saved records. The 12 timing replicates retain summaries, so the independent timing check is limited to replicate aggregates. The second command runs the original v1 audit with the historical manifest and reports retained at their original paths. The v1 tag also remains available for an independent checkout.

## Add a defensive rule

Register a tool-level `authorize_tool_call` rule with [SecurityRegistry](src/memlife/nlip/security.py) or pass envelope rules to `ReportApplication(..., envelope_extensions=(...))`. Envelope rules see structured messages and a workspace context preview. The admission service and protected dispatcher still apply their own checks. The [example config](configs/nlip-v2-security.example.json) describes deployment choices for explicit application wiring. The bundled HTTP bridge is a loopback development server.

## Build the reports

The [source directory](paper/v2/) uses ACM's proceedings style for the short report and IEEEtran bibliography style for the full report. Supply the matching `acmart` class and bibliography styles from the documented upstream distributions. Build from `paper/v2/` with Tectonic, or run the usual LaTeX/BibTeX passes. Keep `figures/` at the repository root. The published short PDF is identical to the course candidate's report.
