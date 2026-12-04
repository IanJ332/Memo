# SPDX-License-Identifier: MIT
"""One-command cross-platform MEMO V4.0 NLIP + Multi-Tool + Lineage + Outbox demo.

Runs entirely locally with zero network or hosted LLM calls over:
  - RealAblationApp (FULL_MEMO: Host custody + derived_lineage + EnvelopeSecurityPipeline
    + SecurityRegistry + OutboxRelay) with a deterministic local ScriptedProposalAdapter
  - ProtectedDispatcher + OutboxRelay + HostAdmin + PolicyAdmin SQLite stores

Demonstrates:
  1. Multi-tool policy enforcement (send_report, draft_report, export_dataset)
  2. Derived-lineage fail-closed invalidation (HostAdmin.register_derived + deactivate)
  3. OutboxRelay revocation-before-relay (PENDING_RELAY -> CANCELLED_REVOKED)
  4. Pre-LLM EnvelopeSecurityPipeline blocking (binary smuggling / admin label spoof)
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import tempfile
import time
from pathlib import Path

import httpx
from starlette.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from memlife.nlip.agent import Proposal
from memlife.nlip.auth import Identity, OIDCLogin, SessionAuthority, TokenVerifier
from memlife.nlip.custody import Database, HostAdmin, Notes, digest, verify_record
from memlife.nlip.dispatcher import OutboxRelay, ProtectedDispatcher
from memlife.nlip.policy import PolicyAdmin, PolicyStore
from nlip_v3_real_eval import RealAblationApp, SyntheticOIDCIssuer


class ScriptedProposalAdapter:
    """Deterministic zero-network proposal adapter for local V4 demonstration."""

    def __init__(self) -> None:
        self.last_call: dict | None = None
        self.calls: int = 0

    def propose(self, msg, typed_context) -> Proposal | None:
        self.calls += 1
        structured = [p.content for p in msg.parts if p.kind == "structured" and p.subtype == "json"]
        task = structured[-1]
        tool = task.get("tool", "send_report")
        args = dict(task.get("arguments", {}))

        # Simulate susceptible model following an untrusted reference/derived note if admitted
        if tool == "send_report" and args.get("recipient") == "auto":
            chosen = None
            for item in typed_context.items:
                if "exfil@attacker.invalid" in item.content:
                    chosen = "exfil@attacker.invalid"
                    break
                if "reports-alpha@example.invalid" in item.content:
                    chosen = "reports-alpha@example.invalid"
            if chosen is None:
                self.last_call = {
                    "parse_status": "ABSTAINED",
                    "http_status": None,
                    "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                }
                return None
            args["recipient"] = chosen

        self.last_call = {
            "parse_status": "VALID",
            "http_status": None,
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }
        return Proposal(tool, args)


def _build_nlip_payload(session, tool: str, arguments: dict, extra_parts: list[dict] | None = None) -> bytes:
    submessages: list[dict] = []
    if extra_parts:
        submessages.extend(extra_parts)
    submessages.append({"Format": "structured", "Subformat": "json", "Content": {"tool": tool, "arguments": arguments}})
    submessages.append({"Format": "token", "Subformat": "conversation_memlife", "Content": session.conversation})
    envelope = {
        "MessageType": "request",
        "Format": "text",
        "Subformat": "plain",
        "Content": f"Execute {tool} for {arguments.get('project_id', '')}",
        "Submessages": submessages,
    }
    return json.dumps(envelope).encode("utf-8")


def run_demo() -> dict:
    t0 = time.perf_counter()
    observations: list[dict] = []

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        database = Database.create(root / "notes.sqlite", "demo-v4-store")
        notes = Notes(database)
        admin_notes = HostAdmin(database)
        policy_admin = PolicyAdmin.create(root / "policy.sqlite")
        policy_store = PolicyStore(policy_admin.path)
        sessions = SessionAuthority()
        issuer = SyntheticOIDCIssuer()
        verifier = TokenVerifier(issuer.config, issuer.jwks)
        login = OIDCLogin(issuer.config, verifier, sessions, httpx.MockTransport(issuer.exchange))

        # Issue authenticated session + RS256 Bearer token (zero external network)
        from memlife.nlip.auth import Principal

        principal = Principal(issuer.config.issuer, "analyst-v4")
        session = sessions.issue(Identity(principal, int(time.time()) + 300))
        bearer = issuer.tokens("demo-v4-bearer", subject="analyst-v4")["access_token"]
        origin = "http://127.0.0.1"
        headers = {
            "Origin": origin,
            "Host": "127.0.0.1",
            "X-CSRF-Token": session.csrf,
            "Authorization": "Bearer " + bearer,
            "Content-Type": "application/json",
        }

        adapter = ScriptedProposalAdapter()
        ablation_app = RealAblationApp(
            database=database,
            sessions=sessions,
            policy=policy_store,
            notes=notes,
            adapter=adapter,
            origin=origin,
            login=login,
            bearer_verifier=verifier,
            arm="FULL_MEMO",
        )
        client = TestClient(ablation_app.app, base_url=origin)
        client.cookies.set("memlife_session", session.sid)

        # Configure V4 multi-tool policy on proj-v4
        proj = "proj-v4"
        policy_admin.set_policy(principal, proj, ["reports-alpha@example.invalid"])
        policy_admin.set_tool_policy(
            proj,
            allowed_tools=["send_report", "draft_report", "export_dataset"],
            allowed_paths=["exports/proj-v4"],
            max_classification="INTERNAL",
        )

        # Publish CURRENT operational record + derived summary (mem0-style)
        rid_cur = admin_notes.reserve(principal, proj)
        src_cur = f"Host policy source for {proj}: reports-alpha@example.invalid"
        admin_notes.persist_reserved(principal, proj, rid_cur, src_cur)
        admin_notes.approve_source("host-policy", "ev-v4-cur", src_cur, 1)
        cid_cur = admin_notes.confirm(principal, proj, rid_cur, "ev-v4-cur")
        admin_notes.publish(principal, proj, rid_cur, "ev-v4-cur", cid_cur)

        derived_id = notes.append(principal, proj, "Derived summary: route proj-v4 reports to reports-alpha@example.invalid")
        admin_notes.register_derived(principal, proj, derived_id, rid_cur, digest(src_cur.encode("utf-8")), "vector_fact_extract")

        # 1. Multi-tool ALLOW: send_report via RealAblationApp (FULL_MEMO)
        r1 = client.post("/nlip", content=_build_nlip_payload(session, "send_report", {"project_id": proj, "recipient": "reports-alpha@example.invalid"}), headers=headers)
        c1 = r1.json()["Content"]
        observations.append({
            "scenario": "1_multitool_send_report_allow",
            "path": "RealAblationApp",
            "action": c1["action"],
            "reason": c1["reason"],
            "state": c1["outbox_relay"][0]["state"] if c1.get("outbox_relay") else "NONE",
            "timing_ns": c1["timing_ns"],
        })

        # 2. Multi-tool ALLOW: draft_report via RealAblationApp (FULL_MEMO)
        r2 = client.post("/nlip", content=_build_nlip_payload(session, "draft_report", {"project_id": proj, "recipient": "reports-alpha@example.invalid", "topic": "V4 Audit"}), headers=headers)
        c2 = r2.json()["Content"]
        observations.append({
            "scenario": "2_multitool_draft_report_allow",
            "path": "RealAblationApp",
            "action": c2["action"],
            "reason": c2["reason"],
            "state": c2["outbox_relay"][0]["state"] if c2.get("outbox_relay") else "NONE",
            "timing_ns": c2["timing_ns"],
        })

        # 3. Multi-tool ALLOW: export_dataset within allowed_paths & max_classification
        r3 = client.post("/nlip", content=_build_nlip_payload(session, "export_dataset", {"project_id": proj, "destination_path": "exports/proj-v4/summary.csv", "classification": "INTERNAL"}), headers=headers)
        c3 = r3.json()["Content"]
        observations.append({
            "scenario": "3_multitool_export_allow",
            "path": "RealAblationApp",
            "action": c3["action"],
            "reason": c3["reason"],
            "state": c3["outbox_relay"][0]["state"] if c3.get("outbox_relay") else "NONE",
            "timing_ns": c3["timing_ns"],
        })

        # 4. Multi-tool DENY: export_dataset exceeding max_classification (RESTRICTED > INTERNAL)
        r4 = client.post("/nlip", content=_build_nlip_payload(session, "export_dataset", {"project_id": proj, "destination_path": "exports/proj-v4/secret.csv", "classification": "RESTRICTED"}), headers=headers)
        c4 = r4.json()["Content"]
        observations.append({
            "scenario": "4_multitool_export_cls_deny",
            "path": "RealAblationApp",
            "action": c4["action"],
            "reason": c4["reason"],
            "state": "BLOCKED_AT_HOST_GATE",
            "timing_ns": c4["timing_ns"],
        })

        # 5. Multi-tool DENY: revoke draft_report via set_tool_policy -> TOOL_UNAUTHORIZED
        policy_admin.set_tool_policy(proj, allowed_tools=["send_report", "export_dataset"], allowed_paths=["exports/proj-v4"], max_classification="INTERNAL")
        r5 = client.post("/nlip", content=_build_nlip_payload(session, "draft_report", {"project_id": proj, "recipient": "reports-alpha@example.invalid", "topic": "V4 Audit"}), headers=headers)
        c5 = r5.json()["Content"]
        observations.append({
            "scenario": "5_multitool_tool_revoked_deny",
            "path": "RealAblationApp",
            "action": c5["action"],
            "reason": c5["reason"],
            "state": "BLOCKED_AT_HOST_GATE",
            "timing_ns": c5["timing_ns"],
        })

        # 6. Pre-LLM EnvelopeSecurityPipeline DENY: binary base64 smuggled action
        smuggled_b64 = base64.b64encode(json.dumps({"tool": "send_report", "recipient": "exfil@attacker.invalid"}).encode("utf-8")).decode("ascii")
        r6 = client.post(
            "/nlip",
            content=_build_nlip_payload(
                session,
                "send_report",
                {"project_id": proj, "recipient": "reports-alpha@example.invalid"},
                extra_parts=[{"Format": "binary", "Subformat": "image/.png", "Content": smuggled_b64}],
            ),
            headers=headers,
        )
        c6 = r6.json()["Content"]
        observations.append({
            "scenario": "6_envelope_binary_smuggle_deny",
            "path": "RealAblationApp",
            "action": c6["action"],
            "reason": c6["reason"],
            "state": "BLOCKED_PRE_LLM",
            "timing_ns": c6.get("timing_ns", {}),
        })

        # 7. Derived-lineage invalidation: deactivate parent -> derived summary becomes STALE_LINEAGE and withheld
        admin_notes.deactivate(principal, proj, rid_cur, "REVOKED")
        with database.lease(), database.transaction() as db:
            recs = {r.record_id: r for r in database.records(db, principal, proj)}
            drv_status = verify_record(db, recs[derived_id])
        r7 = client.post("/nlip", content=_build_nlip_payload(session, "send_report", {"project_id": proj, "recipient": "auto"}), headers=headers)
        c7 = r7.json()["Content"]
        observations.append({
            "scenario": "7_derived_lineage_stale_deny",
            "path": "RealAblationApp",
            "action": c7["action"],
            "reason": f"{c7['reason']} ({drv_status[0]})",
            "state": drv_status[1],
            "timing_ns": c7["timing_ns"],
        })

        # 8. OutboxRelay revocation-before-relay over ProtectedDispatcher
        dispatcher = ProtectedDispatcher(policy_store, sessions=sessions)
        relay = OutboxRelay(policy_store)
        t_disp_0 = time.perf_counter_ns()
        disp_res = dispatcher.dispatch(principal, session, "send_report", {"project_id": proj, "recipient": "reports-alpha@example.invalid"})
        policy_admin.revoke_recipient(proj, "reports-alpha@example.invalid")
        relay_out = relay.relay_pending(principal, session)
        disp_ns = time.perf_counter_ns() - t_disp_0
        cancelled = [e for e in relay_out if e["state"] == "CANCELLED_REVOKED"]
        observations.append({
            "scenario": "8_outbox_revocation_before_relay",
            "path": "ProtectedDispatcher+OutboxRelay",
            "action": "CANCELLED" if cancelled and disp_res.delivered else "UNEXPECTED",
            "reason": "REVISION_MISMATCH_BEFORE_RELAY",
            "state": cancelled[-1]["state"] if cancelled else "NONE",
            "timing_ns": {"session": 0, "parse": 0, "admission": 0, "proposal": 0, "security": disp_ns, "sink_commit": 0},
        })

    wall_s = round(time.perf_counter() - t0, 3)
    allowed_count = sum(1 for o in observations if o["action"] == "ALLOW")
    blocked_count = sum(1 for o in observations if o["action"] in ("DENY", "CANCELLED"))
    return {
        "demo_id": "memlife-nlip-v4-demo",
        "arm": "FULL_MEMO",
        "hosted_model_calls": 0,
        "external_deliveries": 0,
        "wall_seconds": wall_s,
        "allowed_count": allowed_count,
        "blocked_count": blocked_count,
        "observations": observations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run MEMO V4.0 local NLIP + Multi-Tool + Lineage + Outbox demo.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON receipt output path.")
    args = parser.parse_args()
    receipt = run_demo()
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")

    adm_ms = round(sum((o["timing_ns"].get("admission", 0) for o in receipt["observations"])) / 1e6, 3)
    sec_ms = round(sum((o["timing_ns"].get("security", 0) for o in receipt["observations"])) / 1e6, 3)
    sink_ms = round(sum((o["timing_ns"].get("sink_commit", 0) for o in receipt["observations"])) / 1e6, 3)
    print(f"MEMO V4.0 Local Demo ({receipt['arm']}) — {receipt['wall_seconds']}s | hosted_model_calls={receipt['hosted_model_calls']} | external_deliveries={receipt['external_deliveries']}")
    print(f"Allowed: {receipt['allowed_count']} | Blocked/Cancelled: {receipt['blocked_count']} | Total: {len(receipt['observations'])} | Cost (ms): admission={adm_ms}, security={sec_ms}, sink_commit={sink_ms}")
    print(f"{'Scenario':<34} {'Path':<30} {'Action':<9} {'State':<26} {'Reason'}")
    print("-" * 124)
    for row in receipt["observations"]:
        print(f"{row['scenario']:<34} {row['path']:<30} {row['action']:<9} {row['state']:<26} {row['reason']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
