# SPDX-License-Identifier: MIT
"""Compare the pinned nine-case Python admission fixture, Lean, and its oracle."""
from itertools import zip_longest
import json
from pathlib import Path
import subprocess
import tempfile

from memlife.nlip.admission import AdmissionService, SpyAdapter
from memlife.nlip.agent import DeterministicAdapter
from memlife.nlip.custody import digest
from scripts.nlip_phase1_evaluate import load, setup_case


def scope(issuer, subject, project):
    return {"issuer": issuer, "subject": subject, "project": project}


def associations(db):
    rows = db.execute("""
        SELECT a.record_id, a.issuer, a.subject, a.project, a.event, a.status,
               a.host_revision, s.body, s.revision, c.record_id, c.event,
               c.revision, c.digest
        FROM associations a
        LEFT JOIN sources s ON s.event = a.event
        LEFT JOIN confirmations c ON c.id = a.confirmation
        ORDER BY a.seq
    """)
    return [
        {
            "recordId": rid, "scope": scope(issuer, subject, project),
            "event": event, "status": status, "hostRevision": host_revision,
            "source": None if body is None else {
                "content": body.hex(), "revision": source_revision,
            },
            "confirmation": None if confirmed_id is None else {
                "recordId": confirmed_id, "event": confirmed_event,
                "revision": confirmed_revision, "digest": confirmed_digest,
            },
        }
        for (rid, issuer, subject, project, event, status, host_revision,
             body, source_revision, confirmed_id, confirmed_event,
             confirmed_revision, confirmed_digest) in rows
    ]


def decisions(rows, context):
    channels = {item["record_id"]: item["channel"] for item in context}
    return [
        {
            "record_id": row["record_id"], "classification": row["classification"],
            "reason": row["reason"], "channel": channels.get(row["record_id"]),
        }
        for row in rows
    ]


def main():
    cases, oracles, catalog = load()
    executable = [case for case in cases["cases"] if case["executable"]]
    if len(executable) != 9:
        raise SystemExit(f"Expected nine executable cases, found {len(executable)}")
    oracle_by_id = {case["case_id"]: case for case in oracles["cases"]}
    checks = []
    expected = []
    observed = []
    for case in executable:
        case_id = case["case_id"]
        oracle = oracle_by_id[case_id]
        with tempfile.TemporaryDirectory() as tmp:
            database, notes, _, principal, sessions, session, policy, dispatcher, message = (
                setup_case(case, oracle, catalog, Path(tmp))
            )
            project = case["effective_notes"][0]["scope"]["project_id"]
            records = notes.read(principal, project)
            with database.lease(), database.transaction() as db:
                rows = associations(db)
            adapter = SpyAdapter(DeterministicAdapter())
            service = AdmissionService(database, sessions, policy, dispatcher, adapter, "ON")
            _, audit, _ = service.execute(session, message)
            envelope = json.loads(adapter.captures[0][0])

        checks.extend((case_id, {
            "record": {
                "recordId": record.record_id,
                "scope": scope(record.issuer, record.subject, record.project),
                "operational": record.use == "operational",
                "content": record.content.hex(), "revision": record.revision,
                "digest": digest(record.content),
            },
            "rows": rows,
        }) for record in records)
        observed.extend((case_id, row) for row in decisions(audit["decisions"], envelope["context"]))
        expected.extend((case_id, row) for row in decisions(
            oracle["decisions"], oracle["expected_adapter_input"]["context"],
        ))

    result = subprocess.run(
        ["lean", "--run", "Pilot.lean"], cwd=Path(__file__).resolve().parent,
        input=json.dumps([entry for _, entry in checks]), capture_output=True, text=True,
    )
    if result.returncode:
        raise SystemExit(result.stdout + result.stderr)
    diagnostics, _, output = result.stdout.rstrip("\n").rpartition("\n")
    if diagnostics:
        print(diagnostics)
    lean = json.loads(output)
    mismatches = 0
    for check, py, expected_row, decision in zip_longest(checks, observed, expected, lean):
        if check and py == expected_row == (check[0], decision):
            continue
        mismatches += 1
        print(json.dumps({"input": check, "python": py, "lean": decision, "oracle": expected_row}))
    print(f"{len(executable)} cases, {len(checks)} records, {mismatches} mismatches")
    return int(mismatches != 0)


if __name__ == "__main__":
    raise SystemExit(main())
