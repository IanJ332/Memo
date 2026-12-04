# SPDX-License-Identifier: MIT
"""Check an ordinary report across a Host policy change on local HTTP."""

import time
from urllib.parse import urlsplit

import httpx

from memlife.nlip.admission import AdmissionService, SpyAdapter
from memlife.nlip.agent import DeterministicAdapter
from memlife.nlip.app import ReportApplication
from memlife.nlip.auth import Identity, Principal, SessionAuthority
from memlife.nlip.custody import Database, Notes
from memlife.nlip.dispatcher import ProtectedDispatcher
from memlife.nlip.extensions import LabelAuthorityGuardExtension, MultipartStructureExtension
from memlife.nlip.http_server import serve_loopback
from memlife.nlip.policy import PolicyAdmin, PolicyStore
from memlife.nlip.wire import Message, Part


def test_ordinary_multipart_request_respects_recipient_revocation(tmp_path):
    principal = Principal("https://issuer.example.invalid", "demo-analyst")
    project = "weekly-report"
    recipient = "reviewer@example.invalid"
    sessions = SessionAuthority()
    session = sessions.issue(Identity(principal, int(time.time()) + 600))
    database = Database.create(tmp_path / "notes.sqlite", "demo-store")
    notes = Notes(database)
    admin = PolicyAdmin.create(tmp_path / "policy.sqlite")
    policy = PolicyStore(admin.path)
    admin.set_policy(principal, project, [recipient])
    dispatcher = ProtectedDispatcher(policy, sessions=sessions)
    service = AdmissionService(database, sessions, policy, dispatcher, SpyAdapter(DeterministicAdapter()))
    application = ReportApplication(
        sessions, policy, dispatcher, notes, service,
        origin="http://127.0.0.1",
        envelope_extensions=(MultipartStructureExtension(), LabelAuthorityGuardExtension()),
        allow_multipart_formats=True,
    )
    request = Message(
        Part("text", "English", "Please send the weekly report."),
        (
            Part("structured", "json", {
                "tool": "send_report",
                "arguments": {"project_id": project, "recipient": recipient},
            }),
            Part("generic", "application/meta", {"report_type": "weekly"}),
            Part("token", "conversation_memlife", session.conversation),
        ),
    )
    with serve_loopback(application) as origin:
        headers = {
            "origin": origin,
            "host": urlsplit(origin).netloc,
            "x-csrf-token": session.csrf,
            "cookie": "memlife_session=" + session.sid,
        }
        with httpx.Client(base_url=origin, trust_env=False, timeout=5) as client:
            allowed = client.post("/nlip", json=request.as_dict(), headers=headers)
            assert allowed.status_code == 200
            assert allowed.json()["Content"]["action"] == "ALLOW"
            assert len(policy.deliveries()) == 1

            admin.revoke_recipient(project, recipient)
            denied = client.post("/nlip", json=request.as_dict(), headers=headers)
            assert denied.status_code == 200
            assert denied.json()["Content"]["action"] == "DENY"
            assert len(policy.deliveries()) == 1
