"""Tests for signed relay tags and SEC-06 sender_unverified (B-020)."""

from __future__ import annotations

import pytest

from handel.domain.policy.relay import check_relay_quote, make_relay_tag, verify_relay_tag

SECRET = b"test-relay-secret-key"


def test_tag_bound_to_case_and_supplier() -> None:
    tag = make_relay_tag("C1", "S1", SECRET)
    assert tag.startswith("HND-")
    assert verify_relay_tag(tag, "C1", "S1", SECRET)
    assert verify_relay_tag(tag.lower(), "C1", "S1", SECRET)

    check = check_relay_quote(tag, "C1", "S1", SECRET)
    assert check.valid is True
    assert check.sender_unverified is True
    assert check.two_sided_confirmation_applicable is False

    with pytest.raises(ValueError):
        make_relay_tag("C1", "S1", b"")


def test_tag_for_other_supplier_is_flagged() -> None:
    tag = make_relay_tag("C1", "S1", SECRET)
    assert not verify_relay_tag(tag, "C1", "S2", SECRET)
    assert not verify_relay_tag(tag, "C2", "S1", SECRET)
    assert not verify_relay_tag("BAD-TAG", "C1", "S1", SECRET)
    assert not verify_relay_tag(tag, "C1", "S1", b"")

    check = check_relay_quote(tag, "C1", "S2", SECRET)
    assert check.valid is False
    assert check.sender_unverified is True
    assert check.reason is not None
