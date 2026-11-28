"""Notification port for transactional email and SMS (REL-05).

Used for login magic links, receipts and alerts outside the chat channels. Messages carry
an idempotency key like chat messages do (spec M-16).
"""

from __future__ import annotations

from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field


class NotifyKind(StrEnum):
    EMAIL = "email"
    SMS = "sms"


class Notification(BaseModel):
    model_config = ConfigDict(frozen=True)

    kind: NotifyKind
    to: str = Field(min_length=3)
    subject: str | None = None
    body: str = Field(min_length=1)
    idempotency_key: str = Field(min_length=1)


class NotifyResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    idempotency_key: str
    provider_ref: str
    duplicate: bool = False


class Notifier(Protocol):
    async def send(self, notification: Notification) -> NotifyResult: ...
