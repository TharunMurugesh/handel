"""Own distance (RULE-G1) and own one-time codes (REL-05: only delivery is outside)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from hypothesis import given
from hypothesis import strategies as st

from handel.domain.policy import otp
from handel.domain.policy.otp import OtpResult
from handel.domain.rules.distance import GeoPoint, straight_line

COIMBATORE = GeoPoint(Decimal("11.0168"), Decimal("76.9558"))
TIRUPPUR = GeoPoint(Decimal("11.1085"), Decimal("77.3411"))
NOW = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)


def test_straight_line_distance_is_labelled_approx() -> None:
    d = straight_line(COIMBATORE, TIRUPPUR)
    assert 42 <= d.km <= 44
    assert d.approx is True
    assert d.method == "straight_line"
    assert d.label().endswith("km approx.")


def test_same_point_is_zero() -> None:
    assert straight_line(COIMBATORE, COIMBATORE).metres == 0


def test_label_without_approx() -> None:
    d = straight_line(COIMBATORE, TIRUPPUR)
    exact = type(d)(metres=d.metres, approx=False, method="road")
    assert exact.label() == f"{exact.km} km"


def test_points_are_validated() -> None:
    with pytest.raises(ValueError, match="latitude"):
        GeoPoint(Decimal(91), Decimal(0))
    with pytest.raises(ValueError, match="longitude"):
        GeoPoint(Decimal(0), Decimal(-181))


coords = st.tuples(
    st.decimals(min_value=-89, max_value=89, places=4),
    st.decimals(min_value=-179, max_value=179, places=4),
).map(lambda t: GeoPoint(*t))


@given(a=coords, b=coords)
def test_distance_is_symmetric_and_bounded(a: GeoPoint, b: GeoPoint) -> None:
    ab, ba = straight_line(a, b), straight_line(b, a)
    assert abs(ab.metres - ba.metres) <= 1
    assert 0 <= ab.metres <= 20_016_000


def test_otp_issue_and_check_once() -> None:
    challenge, code = otp.issue("c1", "login", NOW)
    assert len(code) == 6 and code.isdigit()
    assert code not in challenge.code_hash
    result, used = otp.check(challenge, code, NOW + timedelta(minutes=1))
    assert result is OtpResult.OK and used.used
    assert otp.check(used, code, NOW)[0] is OtpResult.USED


def test_otp_wrong_then_locked() -> None:
    challenge, code = otp.issue("c1", "login", NOW, code="123456")
    for _ in range(otp.MAX_TRIES - 1):
        result, challenge = otp.check(challenge, "000000", NOW)
        assert result is OtpResult.WRONG
    result, challenge = otp.check(challenge, "000000", NOW)
    assert result is OtpResult.LOCKED
    assert otp.check(challenge, code, NOW)[0] is OtpResult.LOCKED


def test_otp_expires() -> None:
    challenge, code = otp.issue("c1", "step_up", NOW)
    assert otp.check(challenge, code, NOW + otp.CODE_TTL)[0] is OtpResult.EXPIRED


def test_otp_rejects_bad_input() -> None:
    with pytest.raises(ValueError, match="timezone"):
        otp.issue("c", "login", datetime(2026, 12, 1, 9))
    with pytest.raises(ValueError, match="6 digits"):
        otp.issue("c", "login", NOW, code="12ab56")
    with pytest.raises(ValueError, match="6 digits"):
        otp.issue("c", "login", NOW, code="12345")
