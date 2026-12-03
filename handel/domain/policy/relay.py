"""Signed relay tags bound to (case_id, supplier_id) (SEC-06, V-12, B-020).

Pure Python (stdlib + Pydantic). Every quote received through owner relay is
marked ``sender_unverified=True``; the signed tag binds the forwarded reply to
its case and supplier.
"""

from __future__ import annotations

import hashlib
import hmac

from pydantic import BaseModel, ConfigDict

_TAG_PREFIX = "HND-"


class RelayTagCheck(BaseModel):
    model_config = ConfigDict(frozen=True)

    valid: bool
    sender_unverified: bool = True
    two_sided_confirmation_applicable: bool = False
    reason: str | None = None


def make_relay_tag(case_id: str, supplier_id: str, secret: bytes) -> str:
    """Create a short HMAC-SHA256 relay tag bound to ``(case_id, supplier_id)``."""
    if not secret:
        raise ValueError("relay signing secret must not be empty")
    payload = f"{case_id}:{supplier_id}".encode()
    mac = hmac.new(secret, payload, hashlib.sha256).hexdigest()[:12].upper()
    return f"{_TAG_PREFIX}{mac}"


def verify_relay_tag(tag: str, case_id: str, supplier_id: str, secret: bytes) -> bool:
    """Verify that *tag* matches ``(case_id, supplier_id)`` under *secret*."""
    normalised = tag.strip().upper()
    if not normalised.startswith(_TAG_PREFIX) or not secret:
        return False
    expected = make_relay_tag(case_id, supplier_id, secret)
    return hmac.compare_digest(normalised, expected)


def check_relay_quote(
    tag: str,
    expected_case_id: str,
    expected_supplier_id: str,
    secret: bytes,
) -> RelayTagCheck:
    """Validate a relay tag and enforce SEC-06 ``sender_unverified`` labelling."""
    if verify_relay_tag(tag, expected_case_id, expected_supplier_id, secret):
        return RelayTagCheck(valid=True, sender_unverified=True)
    return RelayTagCheck(
        valid=False,
        sender_unverified=True,
        reason="relay tag does not match case and supplier",
    )
