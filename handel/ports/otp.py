"""OTP delivery port (REL-05).

Handel generates and checks codes itself (``domain/policy/otp.py``). This port only
delivers a code: preferably to the user's verified Telegram chat, otherwise through an
SMS gateway. Implementations never store the code.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict


class OtpRoute(StrEnum):
    TELEGRAM = "telegram"
    SMS = "sms"
    MEMORY = "memory"


class OtpDestination(BaseModel):
    model_config = ConfigDict(frozen=True)

    route: OtpRoute
    address: str


class OtpDelivery(Protocol):
    async def deliver(self, to: OtpDestination, code: str, purpose: str, challenge_id: str) -> str:
        """Send the code; return the provider's delivery reference."""
        ...
