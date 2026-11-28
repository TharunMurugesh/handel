"""Channel port: channel-neutral messaging (spec §5.1, architecture §6).

Adapters (Telegram, relay, WhatsApp) translate these types to each app.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

MAX_BUTTONS = 4


class ChannelKind(StrEnum):
    TELEGRAM = "telegram"
    RELAY = "relay"
    WHATSAPP = "whatsapp"
    MEMORY = "memory"


class ContentKind(StrEnum):
    TEXT = "text"
    VOICE = "voice"
    IMAGE = "image"
    DOCUMENT = "document"
    BUTTON = "button"


class Address(BaseModel):
    """Where a person is reachable on one channel."""

    model_config = ConfigDict(frozen=True)

    channel: ChannelKind
    chat_id: str


class Button(BaseModel):
    model_config = ConfigDict(frozen=True)

    label: str = Field(min_length=1, max_length=40)
    payload: str = Field(min_length=1, max_length=64)


class OutboundMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    to: Address
    kind: ContentKind = ContentKind.TEXT
    text: str | None = None
    media_key: str | None = None
    buttons: tuple[Button, ...] = Field(default=(), max_length=MAX_BUTTONS)
    idempotency_key: str = Field(min_length=1)


class InboundMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    channel: ChannelKind
    update_id: str
    sender: Address
    kind: ContentKind
    received_at: datetime
    text: str | None = None
    media_key: str | None = None
    button_payload: str | None = None
    forwarded_from: str | None = None


class SendResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    idempotency_key: str
    provider_message_id: str
    duplicate: bool = False


class Channel(Protocol):
    kind: ChannelKind

    async def send(self, message: OutboundMessage) -> SendResult: ...
