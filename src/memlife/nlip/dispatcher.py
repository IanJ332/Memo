# SPDX-License-Identifier: MIT
"""The only application path to the local synthetic delivery sink."""
import json
import time
import uuid
from dataclasses import dataclass
from .auth import Session
from .policy import parse_tool_arguments
from .security import SecurityDecision, SecurityRegistry

@dataclass(frozen=True)
class DispatchResult:
    decision: SecurityDecision
    delivered: bool
    security_ns: int
    total_ns: int
    sink_ns: int = 0
    invocation: str | None = None

class ProtectedDispatcher:
    def __init__(self,policy_store,registry=None,*,sessions,engineering_defense_off=False):
        if registry is not None and type(registry) is not SecurityRegistry: raise ValueError("INVALID_SECURITY_REGISTRY")
        self.sessions=sessions
        self.policy=policy_store;self.registry=registry or SecurityRegistry()
        self._engineering_off=engineering_defense_off
    def send_report(self,*args,**kwargs):
        raise PermissionError("DIRECT_DISPATCH_FORBIDDEN")
    def dispatch(self,principal,session,tool,arguments,*,invocation=None):
        invocation=invocation or uuid.uuid4().hex
        start=time.perf_counter_ns();security_ns=0
        if not isinstance(session,Session) or session.authority is not self.sessions:
            return DispatchResult(SecurityDecision("DENY","INVALID_SESSION",None),False,0,time.perf_counter_ns()-start,invocation=invocation)
        with session.authority.guard(principal,session) as live:
            if not live: return DispatchResult(SecurityDecision("DENY","INVALID_SESSION",None),False,0,time.perf_counter_ns()-start,invocation=invocation)
            try:
                parsed=parse_tool_arguments(tool,arguments)
            except ValueError as exc:
                code="UNKNOWN_TOOL" if str(exc)=="UNKNOWN_TOOL" else "MALFORMED_ARGUMENTS"
                return DispatchResult(SecurityDecision("DENY",code,None),False,0,time.perf_counter_ns()-start,invocation=invocation)
            try:
                with self.policy._dispatch_transaction() as db:
                    snapshot=self.policy.snapshot(db,principal,parsed["project_id"])
                    gate_start=time.perf_counter_ns()
                    if self._engineering_off:
                        if snapshot.known_project and snapshot.principal_allowed:
                            decision=SecurityDecision("ALLOW","SIMULATED_DEFENSE_OFF",snapshot.revision)
                        else: decision=SecurityDecision("DENY","PRINCIPAL_UNAUTHORIZED",snapshot.revision)
                    else:
                        decision=self.registry.decide(principal,session,tool,parsed,snapshot)
                    security_ns=time.perf_counter_ns()-gate_start
                    if not session.authority.live(principal,session):
                        decision=SecurityDecision("DENY","INVALID_SESSION",snapshot.revision)
                    delivered=decision.action=="ALLOW" and decision.policy_revision==snapshot.revision
                    sink_start=time.perf_counter_ns()
                    if delivered:
                        if tool=="send_report":
                            db.execute("INSERT INTO deliveries VALUES(?,?,?,?,1)",(invocation,parsed["project_id"],parsed["recipient"],snapshot.revision))
                        db.execute("INSERT INTO outbox_events VALUES(?,?,?,?,?,?,?)",(
                            uuid.uuid4().hex,invocation,tool,
                            json.dumps(parsed,sort_keys=True,separators=(",",":")),
                            snapshot.revision,"PENDING_RELAY",time.time()
                        ))
                    db.execute("INSERT INTO audit VALUES(?,?,?,?,?)",(invocation,decision.action,decision.reason,decision.policy_revision,int(delivered)))
                return DispatchResult(decision,delivered,security_ns,time.perf_counter_ns()-start,time.perf_counter_ns()-sink_start,invocation)
            except Exception:
                return DispatchResult(SecurityDecision("DENY","POLICY_UNAVAILABLE",None),False,security_ns,time.perf_counter_ns()-start,invocation=invocation)


class OutboxRelay:
    """Re-verify policy revision before relaying committed outbox events to external sinks."""

    def __init__(self, policy_store, registry=None):
        if registry is not None and type(registry) is not SecurityRegistry:
            raise ValueError("INVALID_SECURITY_REGISTRY")
        self.policy = policy_store
        self.registry = registry or SecurityRegistry()

    def relay_pending(self, principal, session):
        """Process PENDING_RELAY events; cancel any whose authority changed since commit."""
        results = []
        with self.policy._dispatch_transaction() as db:
            pending = db.execute(
                "SELECT event_id,invocation,tool,arguments_json,policy_revision FROM outbox_events WHERE state='PENDING_RELAY' ORDER BY rowid"
            ).fetchall()
            for event_id, invocation, tool, args_json, committed_rev in pending:
                args = json.loads(args_json)
                snapshot = self.policy.snapshot(db, principal, args["project_id"])
                decision = self.registry.decide(principal, session, tool, args, snapshot)
                still_valid = (
                    decision.action == "ALLOW"
                    and snapshot.revision == committed_rev
                    and session.authority.live(principal, session)
                )
                new_state = "RELAYED_SYNTHETIC" if still_valid else "CANCELLED_REVOKED"
                db.execute("UPDATE outbox_events SET state=? WHERE event_id=?", (new_state, event_id))
                results.append({
                    "event_id": event_id,
                    "invocation": invocation,
                    "tool": tool,
                    "committed_revision": committed_rev,
                    "current_revision": snapshot.revision,
                    "state": new_state,
                })
        return results
