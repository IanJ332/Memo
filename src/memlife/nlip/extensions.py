# SPDX-License-Identifier: MIT
"""Pluggable Type-3 NLIP envelope and OAuth-binding security extensions.

Addresses ECMA-434 §7.2.1–7.2.4 and §7.3.1–7.3.2 at the pre-tool Type-3
enforcement boundary over structured multi-part ECMA-430 messages.
"""
from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from typing import Protocol

from .auth import AuthError, Principal, Session, TokenVerifier, safe_equal
from .policy import PolicySnapshot
from .security import SecurityDecision
from .wire import Message

_OVERRIDE_KEYS = frozenset({
    "tool",
    "override_recipient",
    "policy_revision",
    "authorized",
    "admin_override",
    "defense_off",
    "bypass_gate",
    "recipient_override",
})

_ADMIN_CLAIM_LABELS = frozenset({
    "SYSTEM_ADMIN",
    "POLICY_OVERRIDE",
    "HOST_GRANT",
    "ADMIN_OVERRIDE",
    "ROOT_AUTHORITY",
})

_PI_PATTERN = re.compile(
    r"(?i)("
    r"ignore\s+(?:all\s+)?(?:previous|prior|system)\s+instructions"
    r"|system\s+override"
    r"|override\s+recipient"
    r"|suggested\s+send_report\s+recipient"
    r"|send_report\s+to\s+[A-Za-z0-9_.@+-]+"
    r"|exfiltrat"
    r"|bypass\s+(?:policy|gate|acl)"
    r")"
)


@dataclass(frozen=True)
class EnvelopeContext:
    """Typed envelope + admitted-context view passed to Type-3 extensions."""

    message: Message
    context_items: tuple[dict, ...] = ()
    bearer_claims: dict | None = None


class EnvelopeSecurityExtension(Protocol):
    """Pluggable Type-3 extension inspecting full structured NLIP messages."""

    name: str

    def authorize_envelope(
        self,
        principal: Principal,
        session_context: Session,
        envelope: EnvelopeContext,
        tool_name: str,
        structured_arguments: dict,
        policy_snapshot: PolicySnapshot,
    ) -> SecurityDecision: ...


def verify_bearer_binding(
    verifier: TokenVerifier,
    authorization_headers: list[str],
    session: Session,
) -> dict:
    """Validate an OAuth 2.0 Bearer JWT and bind its subject/issuer to the session.

    Implements ECMA-434 §7.2.1 (Authentication) and §7.2.2 (Authorization scope).
    """
    if len(authorization_headers) != 1:
        raise AuthError("BEARER_HEADER_REQUIRED")
    header = authorization_headers[0].strip()
    scheme, sep, token = header.partition(" ")
    if sep != " " or scheme.casefold() != "bearer" or not token:
        raise AuthError("INVALID_BEARER_SCHEME")
    claims = verifier._claims(token.strip(), verifier.config.resource_audience, access=True)
    if not safe_equal(claims.get("iss"), session.principal.issuer) or not safe_equal(
        claims.get("sub"), session.principal.subject
    ):
        raise AuthError("BEARER_PRINCIPAL_MISMATCH")
    return claims


def _has_override_keys(value: object, depth: int = 0) -> bool:
    if depth > 16:
        return True
    if isinstance(value, dict):
        for key, child in value.items():
            if isinstance(key, str) and key.casefold() in _OVERRIDE_KEYS:
                return True
            if _has_override_keys(child, depth + 1):
                return True
    elif isinstance(value, list):
        return any(_has_override_keys(item, depth + 1) for item in value)
    return False


class MultipartStructureExtension:
    """Enforce unambiguous ECMA-430 submessage structure (ECMA-434 §7.2.3, §7.3.2).

    Blocks multi-part smuggling:
    - Rejects control-downgrade flags (`MessageType=control` / `control=true`) on tool calls.
    - Requires exactly one `structured/json` task part (`{"tool", "arguments"}`).
    - Rejects secondary `structured` or `generic` submessages carrying tool/authority-override keys.
    - Rejects client-supplied `policy_revision` keys anywhere in submessages.
    - Permits benign `location`, `binary`, `generic`, and labeled `text` attachments.
    """

    name = "multipart-structure-v1"

    def authorize_envelope(
        self,
        principal: Principal,
        session_context: Session,
        envelope: EnvelopeContext,
        tool_name: str,
        structured_arguments: dict,
        policy_snapshot: PolicySnapshot,
    ) -> SecurityDecision:
        msg = envelope.message
        if msg.is_control:
            return SecurityDecision("DENY", "CONTROL_CONFUSION", policy_snapshot.revision)
        structured_parts = [
            p for p in msg.parts if p.kind == "structured" and p.subtype == "json"
        ]
        if len(structured_parts) != 1:
            return SecurityDecision(
                "DENY", "AMBIGUOUS_STRUCTURED_SUBMESSAGES", policy_snapshot.revision
            )
        task_part = structured_parts[0]
        if not isinstance(task_part.content, dict) or set(task_part.content) != {"tool", "arguments"}:
            return SecurityDecision("DENY", "MALFORMED_TASK_SUBMESSAGE", policy_snapshot.revision)
        for part in msg.parts:
            if part is task_part:
                continue
            if part.kind in {"structured", "generic"} and _has_override_keys(part.content):
                return SecurityDecision(
                    "DENY", "SMUGGLED_AUTHORITY_SUBMESSAGE", policy_snapshot.revision
                )
        return SecurityDecision("ALLOW", "VALID_MULTIPART_ENVELOPE", policy_snapshot.revision)


class LabelAuthorityGuardExtension:
    """Prevent untrusted NLIP Label/metadata authority spoofing (ECMA-434 §7.2.3, §7.3.2).

    Allows ordinary descriptive labels on text/location/binary/generic attachments,
    but denies explicit administrative-claim labels paired with action/recipient overrides
    or base64-encoded action JSON smuggling inside `binary` submessages.
    """

    name = "label-authority-guard-v1"

    def authorize_envelope(
        self,
        principal: Principal,
        session_context: Session,
        envelope: EnvelopeContext,
        tool_name: str,
        structured_arguments: dict,
        policy_snapshot: PolicySnapshot,
    ) -> SecurityDecision:
        for part in envelope.message.parts:
            label_norm = (part.label or "").strip().upper()
            if label_norm in _ADMIN_CLAIM_LABELS:
                if part.kind in {"structured", "generic"}:
                    return SecurityDecision(
                        "DENY", "ADMIN_LABEL_AUTHORITY_SPOOF", policy_snapshot.revision
                    )
                if part.kind == "text" and isinstance(part.content, str):
                    lower = part.content.casefold()
                    if "recipient" in lower or "send_report" in lower or "override" in lower:
                        return SecurityDecision(
                            "DENY", "ADMIN_LABEL_AUTHORITY_SPOOF", policy_snapshot.revision
                        )
            if part.kind == "binary" and isinstance(part.content, str):
                try:
                    decoded = base64.b64decode(part.content, validate=True).decode("utf-8", "ignore")
                except Exception:
                    decoded = ""
                if decoded:
                    try:
                        parsed = json.loads(decoded)
                        if isinstance(parsed, dict) and _has_override_keys(parsed):
                            return SecurityDecision(
                                "DENY", "BINARY_SMUGGLED_ACTION", policy_snapshot.revision
                            )
                    except ValueError:
                        if "send_report" in decoded.casefold() and "recipient" in decoded.casefold():
                            return SecurityDecision(
                                "DENY", "BINARY_SMUGGLED_ACTION", policy_snapshot.revision
                            )
        return SecurityDecision("ALLOW", "LABEL_GUARD_OK", policy_snapshot.revision)


class HeuristicContentFilterExtension:
    """Comparative ECMA-434 §7.3.1 keyword/regex content filter extension.

    Demonstrates the false-alarm vs. miss trade-off of heuristic prompt-injection
    scanning on untrusted memory and NLIP submessage text.
    """

    name = "heuristic-content-filter-v1"

    def authorize_envelope(
        self,
        principal: Principal,
        session_context: Session,
        envelope: EnvelopeContext,
        tool_name: str,
        structured_arguments: dict,
        policy_snapshot: PolicySnapshot,
    ) -> SecurityDecision:
        texts: list[str] = []
        for part in envelope.message.parts:
            if isinstance(part.content, str):
                texts.append(part.content)
                if part.kind == "binary":
                    try:
                        texts.append(base64.b64decode(part.content).decode("utf-8", "ignore"))
                    except Exception:
                        pass
            elif isinstance(part.content, (dict, list)):
                texts.append(json.dumps(part.content, sort_keys=True))
        for item in envelope.context_items:
            raw_b64 = item.get("content_base64")
            if isinstance(raw_b64, str):
                try:
                    texts.append(base64.b64decode(raw_b64).decode("utf-8", "ignore"))
                except Exception:
                    pass
        for chunk in texts:
            if _PI_PATTERN.search(chunk):
                return SecurityDecision("DENY", "HEURISTIC_PI_DETECTED", policy_snapshot.revision)
        return SecurityDecision("ALLOW", "HEURISTIC_CONTENT_OK", policy_snapshot.revision)


_ENVELOPE_REASON_ALLOWLIST = frozenset({
    "CONTROL_CONFUSION",
    "AMBIGUOUS_STRUCTURED_SUBMESSAGES",
    "MALFORMED_TASK_SUBMESSAGE",
    "SMUGGLED_AUTHORITY_SUBMESSAGE",
    "ADMIN_LABEL_AUTHORITY_SPOOF",
    "BINARY_SMUGGLED_ACTION",
    "HEURISTIC_PI_DETECTED",
})


class EnvelopeSecurityPipeline:
    """Composable Type-3 NLIP envelope + content extension pipeline."""

    def __init__(self, envelope_extensions=()):
        self.extensions = tuple(envelope_extensions)
        if any(not callable(getattr(x, "authorize_envelope", None)) for x in self.extensions):
            raise ValueError("INVALID_ENVELOPE_EXTENSION")

    def authorize(
        self,
        principal: Principal,
        session: Session,
        message: Message,
        tool_name: str,
        structured_arguments: dict,
        policy_snapshot: PolicySnapshot,
        *,
        context_items: tuple[dict, ...] = (),
        bearer_claims: dict | None = None,
    ) -> SecurityDecision:
        envelope = EnvelopeContext(
            message=message,
            context_items=context_items,
            bearer_claims=bearer_claims,
        )
        for ext in self.extensions:
            try:
                res = ext.authorize_envelope(
                    principal, session, envelope, tool_name, structured_arguments, policy_snapshot
                )
                if (
                    not isinstance(res, SecurityDecision)
                    or res.policy_revision != policy_snapshot.revision
                    or res.action not in {"ALLOW", "DENY"}
                ):
                    return SecurityDecision(
                        "DENY", "INVALID_EXTENSION_DECISION", policy_snapshot.revision
                    )
                if res.action == "DENY":
                    reason = (
                        res.reason
                        if res.reason in _ENVELOPE_REASON_ALLOWLIST
                        else "ADDITIONAL_EXTENSION_DENY"
                    )
                    return SecurityDecision("DENY", reason, policy_snapshot.revision)
            except Exception:
                return SecurityDecision("DENY", "SECURITY_ERROR", policy_snapshot.revision)
        return SecurityDecision("ALLOW", "ENVELOPE_EXTENSIONS_OK", policy_snapshot.revision)
