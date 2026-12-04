# SPDX-License-Identifier: MIT
"""Compare Lean I2/I3 predictions with actual defensive dispatcher and ledger transitions."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import time

from memlife.nlip.auth import Identity, Principal, SessionAuthority
from memlife.nlip.dispatcher import ProtectedDispatcher
from memlife.nlip.policy import PolicyAdmin, PolicyStore
from memlife.nlip.security import SecurityDecision, SecurityRegistry
from scripts.nlip_native_r1_compat import CELLS, ExecutorError, claim_registered_cell, mark_attempt

ROOT = Path(__file__).resolve().parent
STATES = ("IN_FLIGHT", "ATTEMPTED_OR_AMBIGUOUS", "PRE_SEND_FAILED", "COMPLETE", "FAILED")
RECIPIENT = "reviewer@example.invalid"
PROJECT = "report"


class Decline:
    def authorize_tool_call(self, principal, session, tool, arguments, snapshot):
        return SecurityDecision("DENY", "DECLINED", snapshot.revision)


class StaleDecision:
    def authorize_tool_call(self, principal, session, tool, arguments, snapshot):
        return SecurityDecision("ALLOW", "STALE", snapshot.revision - 1)


def dispatch_case(root, name):
    root.mkdir()
    principal = Principal("https://issuer.example.invalid", "analyst")
    sessions = SessionAuthority()
    session = sessions.issue(Identity(principal, int(time.time()) + 300))
    admin = PolicyAdmin.create(root / "policy.sqlite")
    policy = PolicyStore(admin.path)
    admin.set_policy(principal, PROJECT, [RECIPIENT], allowed=name != "grant-removed")
    if name == "recipient-revoked":
        admin.revoke_recipient(PROJECT, RECIPIENT)
    if name == "logged-out":
        sessions.logout(session.sid)
    project = "unconfigured" if name == "unconfigured-project" else PROJECT
    snapshot = policy.current(principal, project)
    extensions = {
        "extension-denies": (Decline(),),
        "stale-extension-decision": (StaleDecision(),),
    }.get(name, ())
    dispatcher = ProtectedDispatcher(policy, SecurityRegistry(extensions), sessions=sessions)
    args = {"project_id": project, "recipient": RECIPIENT}
    if name == "incomplete-arguments":
        del args["recipient"]
    tool = "unconfigured" if name == "unregistered-tool" else "send_report"
    result = dispatcher.dispatch(principal, session, tool, args)
    deliveries = policy.deliveries()
    live = name != "logged-out"
    check = {
        "sessionLive": live, "knownTool": tool == "send_report",
        "validArguments": name != "incomplete-arguments",
        "knownProject": snapshot.known_project, "principalAllowed": snapshot.principal_allowed,
        "recipient": RECIPIENT, "recipients": sorted(snapshot.recipients),
        "extensionsApprove": name != "extension-denies",
        "policyRevision": snapshot.revision - 1 if name == "stale-extension-decision" else snapshot.revision,
        "snapshotRevision": snapshot.revision, "sessionAtDelivery": live,
    }
    assert len(deliveries) == int(result.delivered)
    assert all(row["policy_revision"] == snapshot.revision for row in deliveries)
    return check, {"case": name, "delivered": result.delivered,
                   "reason": result.decision.reason, "persisted_deliveries": len(deliveries)}


def apply_action(ledger, cell, action):
    try:
        if action == "claim":
            claim_registered_cell(ledger, cell, (10, 20), clock=lambda: 15)
        else:
            mark_attempt(ledger, cell, action)
        return "APPLIED"
    except ExecutorError as error:
        if str(error) not in ("CELL_ALREADY_CLAIMED", "ATTEMPT_NOT_CLAIMED"):
            raise
        return str(error)


def ledger_state(ledger, cell):
    with closing(sqlite3.connect(ledger)) as db:
        row = db.execute("SELECT state FROM native_attempts WHERE cell=?", (cell,)).fetchone()
        reserved = db.execute("SELECT count(*) FROM reservations WHERE cell=?", (cell,)).fetchone()[0]
        assert reserved == int(row is not None)
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        return row[0] if row else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    names = (
        "authorized", "recipient-revoked", "logged-out", "unconfigured-project",
        "grant-removed", "extension-denies", "stale-extension-decision",
        "incomplete-arguments", "unregistered-tool",
    )
    traces = [["claim", state, "claim"] for state in STATES]
    traces += [["claim", "FAILED", "COMPLETE", "claim"]]
    checks, rows, ledger_rows = [], [], []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in names:
            check, observed = dispatch_case(root / name, name)
            checks.append(check)
            rows.append(observed)

        cell = CELLS[0]  # Scratch database only. The real ledger and transport are unused.
        for index, actions in enumerate(traces):
            ledger = root / f"ledger-{index}.sqlite"
            steps = []
            for action in actions:
                decision = apply_action(ledger, cell, action)
                steps.append({"action": action, "result": decision, "state": ledger_state(ledger, cell)})
            assert steps[-1]["result"] == "CELL_ALREADY_CLAIMED"
            ledger_rows.append(steps)

        ledger = root / "concurrent.sqlite"
        with ThreadPoolExecutor(max_workers=2) as pool:
            wins = [pool.submit(apply_action, ledger, cell, "claim") for _ in range(2)]
            simultaneous = sorted(w.result() for w in wins)
        assert simultaneous == ["APPLIED", "CELL_ALREADY_CLAIMED"]
        assert ledger_state(ledger, cell) == "IN_FLIGHT"

        pilot = (ROOT / "Pilot.lean").read_text(encoding="utf-8")
        body, separator, _ = pilot.partition("\nend Memo\n")
        assert separator, "Expected I1 standalone CLI after the model namespace"
        (root / "Pilot.lean").write_text(body + separator, encoding="utf-8")
        shutil.copyfile(ROOT / "RuntimeConformance.lean", root / "RuntimeConformance.lean")
        subprocess.run([str(args.lean), "-o", "Pilot.olean", "Pilot.lean"], cwd=root,
                       capture_output=True, check=True)
        result = subprocess.run([str(args.lean), "--run", "RuntimeConformance.lean"],
                                cwd=root, input=json.dumps({"dispatch": checks, "traces": traces}),
                                text=True, capture_output=True,
                                env={**os.environ, "LEAN_PATH": str(root)})
        if result.returncode:
            raise SystemExit(result.stdout + result.stderr)
    observed = {"dispatch": [row["delivered"] for row in rows],
                "traces": [[step["state"] for step in row] for row in ledger_rows]}
    expected = json.loads(result.stdout)
    assert expected == observed, (expected, observed)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump({"i2": rows, "i3": ledger_rows, "lean": expected,
                   "independent_concurrent_claim_check": simultaneous}, out, indent=2)
        out.write("\n")
    print(f"I2: {len(rows)} dispatch cases. I3: {sum(map(len, traces))} transitions. 0 differences.")


if __name__ == "__main__":
    main()
