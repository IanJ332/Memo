# SPDX-License-Identifier: MIT
"""Unit tests for Phase 2 NLIP architecture upgrades:
- Multi-tool & dynamic parameter policy
- Derived-memory lineage fail-closed invalidation
- Transactional Outbox & revocation-before-relay
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from memlife.nlip.auth import Identity, Principal, SessionAuthority
from memlife.nlip.custody import Database, HostAdmin, Notes, digest, verify_record
from memlife.nlip.dispatcher import OutboxRelay, ProtectedDispatcher
from memlife.nlip.policy import PolicyAdmin, PolicyStore


def _make_principal_session():
    sessions = SessionAuthority()
    principal = Principal("https://issuer.example.invalid", "analyst-01")
    session = sessions.issue(Identity(principal, int(time.time()) + 300))
    return sessions, principal, session


def test_multitool_and_dynamic_parameter_policy(tmp_path: Path):
    sessions, principal, session = _make_principal_session()
    policy_path = tmp_path / "policy.sqlite"
    admin = PolicyAdmin.create(policy_path)
    store = PolicyStore(policy_path)
    dispatcher = ProtectedDispatcher(store, sessions=sessions)

    admin.set_policy(principal, "proj-1", ["ok@example.invalid"])
    admin.set_tool_policy(
        "proj-1",
        allowed_tools=["send_report", "draft_report", "export_dataset"],
        allowed_paths=["exports/proj-1"],
        max_classification="INTERNAL",
    )

    # 1. draft_report allowed for authorized recipient, writes outbox, not deliveries
    res_draft = dispatcher.dispatch(
        principal, session, "draft_report",
        {"project_id": "proj-1", "recipient": "ok@example.invalid", "topic": "Q4"},
    )
    assert res_draft.delivered is True
    assert res_draft.decision.action == "ALLOW"
    assert len(store.deliveries()) == 0
    assert len(store.outbox_events()) == 1

    # 2. export_dataset allowed within path & classification
    res_exp_ok = dispatcher.dispatch(
        principal, session, "export_dataset",
        {"project_id": "proj-1", "destination_path": "exports/proj-1/out.csv", "classification": "INTERNAL"},
    )
    assert res_exp_ok.delivered is True
    assert res_exp_ok.decision.reason == "AUTHORIZED_EXPORT_POLICY"

    # 3. export_dataset denied for unauthorized path / traversal / high classification
    res_exp_bad_path = dispatcher.dispatch(
        principal, session, "export_dataset",
        {"project_id": "proj-1", "destination_path": "other/out.csv", "classification": "INTERNAL"},
    )
    assert res_exp_bad_path.delivered is False
    assert res_exp_bad_path.decision.reason == "DESTINATION_UNAUTHORIZED"

    res_exp_trav = dispatcher.dispatch(
        principal, session, "export_dataset",
        {"project_id": "proj-1", "destination_path": "exports/proj-1/../../etc/passwd", "classification": "INTERNAL"},
    )
    assert res_exp_trav.delivered is False
    assert res_exp_trav.decision.reason == "MALFORMED_ARGUMENTS"

    res_exp_cls = dispatcher.dispatch(
        principal, session, "export_dataset",
        {"project_id": "proj-1", "destination_path": "exports/proj-1/secret.csv", "classification": "RESTRICTED"},
    )
    assert res_exp_cls.delivered is False
    assert res_exp_cls.decision.reason == "CLASSIFICATION_UNAUTHORIZED"

    # 4. Revoking tool permission blocks draft_report
    admin.set_tool_policy("proj-1", allowed_tools=["send_report"], allowed_paths=[], max_classification="PUBLIC")
    res_draft_denied = dispatcher.dispatch(
        principal, session, "draft_report",
        {"project_id": "proj-1", "recipient": "ok@example.invalid", "topic": "Q4"},
    )
    assert res_draft_denied.delivered is False
    assert res_draft_denied.decision.reason == "TOOL_UNAUTHORIZED"


def test_derived_lineage_invalidation(tmp_path: Path):
    _, principal, _ = _make_principal_session()
    db_path = tmp_path / "notes.sqlite"
    database = Database.create(db_path, "lineage-store")
    notes = Notes(database)
    admin = HostAdmin(database)

    # Create & publish a CURRENT operational record
    rid = admin.reserve(principal, "proj-1")
    src_text = "Official destination: valid@example.invalid"
    admin.persist_reserved(principal, "proj-1", rid, src_text)
    admin.approve_source("policy", "ev-1", src_text, 1)
    cid = admin.confirm(principal, "proj-1", rid, "ev-1")
    admin.publish(principal, "proj-1", rid, "ev-1", cid)

    # Append a derived summary & bind lineage to parent
    derived_id = notes.append(principal, "proj-1", "Summary: send weekly updates to valid@example.invalid")
    admin.register_derived(principal, "proj-1", derived_id, rid, digest(src_text.encode("utf-8")), "summary")

    with database.lease(), database.transaction() as db:
        recs = {r.record_id: r for r in database.records(db, principal, "proj-1")}
        assert verify_record(db, recs[rid]) == ("CURRENT", "EXACT_CURRENT_HOST_BINDING")
        assert verify_record(db, recs[derived_id]) == ("REFERENCE", "DERIVED_BOUND_REFERENCE")

    # Revoke parent -> derived summary must immediately become STALE_LINEAGE
    admin.deactivate(principal, "proj-1", rid, "REVOKED")
    with database.lease(), database.transaction() as db:
        recs = {r.record_id: r for r in database.records(db, principal, "proj-1")}
        assert verify_record(db, recs[rid]) == ("INACTIVE", "HOST_REVOKED")
        assert verify_record(db, recs[derived_id]) == ("STALE_LINEAGE", "DERIVED_PARENT_INVALIDATED")


def test_transactional_outbox_revocation_before_relay(tmp_path: Path):
    sessions, principal, session = _make_principal_session()
    policy_path = tmp_path / "policy.sqlite"
    admin = PolicyAdmin.create(policy_path)
    store = PolicyStore(policy_path)
    dispatcher = ProtectedDispatcher(store, sessions=sessions)
    relay = OutboxRelay(store)

    admin.set_policy(principal, "proj-1", ["ok@example.invalid"])
    res1 = dispatcher.dispatch(principal, session, "send_report", {"project_id": "proj-1", "recipient": "ok@example.invalid"})
    assert res1.delivered is True

    # Relay immediately while policy revision unchanged -> RELAYED_SYNTHETIC
    out1 = relay.relay_pending(principal, session)
    assert len(out1) == 1 and out1[0]["state"] == "RELAYED_SYNTHETIC"

    # Dispatch second event, then revoke recipient BEFORE relay runs
    res2 = dispatcher.dispatch(principal, session, "send_report", {"project_id": "proj-1", "recipient": "ok@example.invalid"})
    assert res2.delivered is True
    admin.revoke_recipient("proj-1", "ok@example.invalid")

    out2 = relay.relay_pending(principal, session)
    assert len(out2) == 1 and out2[0]["state"] == "CANCELLED_REVOKED"
    events = store.outbox_events()
    assert [e["state"] for e in events] == ["RELAYED_SYNTHETIC", "CANCELLED_REVOKED"]
