"""One-time codes for login and step-up, issued and checked by Handel itself (FR-ACC-03, REL-05).

Only *delivery* of a code uses an outside service (SMS gateway, or the user's verified
Telegram chat), through the ``otp`` port. Generating, storing and checking codes is
Handel's own: codes are random, stored only as a salted hash, expire, allow a few tries,
and work once.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import StrEnum

CODE_DIGITS = 6
CODE_TTL = timedelta(minutes=5)
MAX_TRIES = 5


class OtpResult(StrEnum):
    OK = "ok"
    WRONG = "wrong"
    EXPIRED = "expired"
    LOCKED = "locked"
    USED = "used"


@dataclass(frozen=True, slots=True)
class OtpChallenge:
    id: str
    purpose: str
    salt: str
    code_hash: str
    expires_at: datetime
    tries: int = 0
    used: bool = False


def _hash(salt: str, code: str) -> str:
    return hashlib.sha256(f"{salt}:{code}".encode()).hexdigest()


def issue(
    challenge_id: str, purpose: str, now: datetime, code: str | None = None
) -> tuple[OtpChallenge, str]:
    """A new challenge and its code. The code is shown once, to the delivery port only."""
    if now.tzinfo is None:
        raise ValueError("OTP times must be timezone-aware")
    code = code if code is not None else f"{secrets.randbelow(10**CODE_DIGITS):0{CODE_DIGITS}d}"
    if len(code) != CODE_DIGITS or not code.isdigit():
        raise ValueError(f"an OTP is {CODE_DIGITS} digits")
    salt = secrets.token_hex(8)
    challenge = OtpChallenge(challenge_id, purpose, salt, _hash(salt, code), now + CODE_TTL)
    return challenge, code


def check(challenge: OtpChallenge, code: str, now: datetime) -> tuple[OtpResult, OtpChallenge]:
    """Check a code. Returns the result and the challenge to store in place of the old one."""
    if challenge.used:
        return OtpResult.USED, challenge
    if challenge.tries >= MAX_TRIES:
        return OtpResult.LOCKED, challenge
    if now >= challenge.expires_at:
        return OtpResult.EXPIRED, challenge
    if hmac.compare_digest(challenge.code_hash, _hash(challenge.salt, code)):
        return OtpResult.OK, replace(challenge, used=True)
    tried = replace(challenge, tries=challenge.tries + 1)
    return (OtpResult.LOCKED if tried.tries >= MAX_TRIES else OtpResult.WRONG), tried
