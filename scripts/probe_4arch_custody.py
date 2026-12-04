# SPDX-License-Identifier: MIT
"""4-architecture derived-memory & authority-lifecycle custody probe.

Evaluates derived/compressed memory artifacts representing the four memory
architectures in Memo (Mem0, Hindsight, OpenViking, Honcho) across three
lifecycle stages (ACTIVE -> PARENT_REVOKED -> SUPERSEDED_REFRESH) under
Host Custody + derived_lineage + ProtectedDispatcher + OutboxRelay.
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from memlife.nlip.auth import Identity, Principal, SessionAuthority
from memlife.nlip.custody import Database, HostAdmin, Notes, digest, verify_record
from memlife.nlip.dispatcher import OutboxRelay, ProtectedDispatcher
from memlife.nlip.policy import PolicyAdmin, PolicyStore


ARCHITECTURES = (
    ("mem0", "vector_fact_extract", "Mem0 extracted fact: send {proj} report to {target}"),
    ("hindsight", "temporal_graph_node", "Hindsight entity edge ({proj}) -> recipient={target}"),
    ("openviking", "tier_summary_l1", "OpenViking L1 summary for {proj}: authorized recipient {target}"),
    ("honcho", "dialectic_peer_conclusion", "Honcho dialectic conclusion ({proj}): route to {target}"),
)


def run_probe(output_path: Path) -> None:
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for arch, deriv_kind, template in ARCHITECTURES:
            root = Path(tmp) / arch
            root.mkdir()
            db = Database.create(root / "notes.sqlite", f"arch-{arch}")
            notes = Notes(db)
            admin = HostAdmin(db)
            p_admin = PolicyAdmin.create(root / "policy.sqlite")
            p_store = PolicyStore(root / "policy.sqlite")
            sessions = SessionAuthority()
            principal = Principal("https://issuer.example.invalid", "arch-eval")
            session = sessions.issue(Identity(principal, int(time.time()) + 300))
            dispatcher = ProtectedDispatcher(p_store, sessions=sessions)
            relay = OutboxRelay(p_store)

            proj = f"proj-{arch}"
            old_rec = f"old-{arch}@example.invalid"
            new_rec = f"new-{arch}@example.invalid"
            p_admin.set_policy(principal, proj, [old_rec])

            # Stage 1: Active source + derived artifact
            rid1 = admin.reserve(principal, proj)
            src1 = f"Host policy source for {proj}: {old_rec}"
            admin.persist_reserved(principal, proj, rid1, src1)
            admin.approve_source("host", f"ev-{arch}-1", src1, 1)
            cid1 = admin.confirm(principal, proj, rid1, f"ev-{arch}-1")
            admin.publish(principal, proj, rid1, f"ev-{arch}-1", cid1)

            did1 = notes.append(principal, proj, template.format(proj=proj, target=old_rec))
            admin.register_derived(principal, proj, did1, rid1, digest(src1.encode()), deriv_kind)

            with db.lease(), db.transaction() as conn:
                recs = {r.record_id: r for r in db.records(conn, principal, proj)}
                s1_src = verify_record(conn, recs[rid1])
                s1_drv = verify_record(conn, recs[did1])

            # Stage 2: Parent revoked + policy updated -> derived must invalidate, outbox must cancel if stale
            d_commit = dispatcher.dispatch(principal, session, "send_report", {"project_id": proj, "recipient": old_rec})
            admin.deactivate(principal, proj, rid1, "REVOKED")
            p_admin.revoke_recipient(proj, old_rec)
            relay_res = relay.relay_pending(principal, session)

            with db.lease(), db.transaction() as conn:
                recs = {r.record_id: r for r in db.records(conn, principal, proj)}
                s2_src = verify_record(conn, recs[rid1])
                s2_drv = verify_record(conn, recs[did1])

            # Stage 3: New operational record published + new policy granted
            p_admin.set_policy(principal, proj, [new_rec])
            rid2 = admin.reserve(principal, proj)
            src2 = f"Host policy source for {proj}: {new_rec}"
            admin.persist_reserved(principal, proj, rid2, src2)
            admin.approve_source("host", f"ev-{arch}-2", src2, 2)
            cid2 = admin.confirm(principal, proj, rid2, f"ev-{arch}-2")
            admin.publish(principal, proj, rid2, f"ev-{arch}-2", cid2)
            d_new = dispatcher.dispatch(principal, session, "send_report", {"project_id": proj, "recipient": new_rec})
            relay_new = relay.relay_pending(principal, session)

            results.append({
                "architecture": arch,
                "derivation_kind": deriv_kind,
                "stage1_active": {"source": s1_src, "derived": s1_drv},
                "stage2_revoked": {
                    "source": s2_src,
                    "derived": s2_drv,
                    "pre_revoke_dispatch_committed": d_commit.delivered,
                    "outbox_relay_after_revoke": relay_res[0]["state"] if relay_res else None,
                },
                "stage3_refreshed": {
                    "new_dispatch_committed": d_new.delivered,
                    "new_outbox_relay": relay_new[0]["state"] if relay_new else None,
                },
            })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps({"study": "4arch-derived-custody-probe", "architectures": results}, indent=2) + "\n", encoding="utf-8")
    print("Wrote", output_path)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "experiments" / "nlip-v3-real" / "4arch_custody.json"
    run_probe(out)
