"""Audit anchor port: chain heads kept where a database admin can't rewrite them (SEC-09, ADR-010).

Handel's own implementation writes each anchor once to a write-once location it controls
(an object-locked bucket, or append-only files replicated to a second location) and signs
it, so an exported anchor can be checked without trusting the database.
"""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from pydantic import BaseModel, ConfigDict


class AnchorRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    seq: int
    last_event_id: int
    head_hash: str
    anchored_at: datetime
    signature: str = ""


class AnchorExistsError(FileExistsError):
    """An anchor with this sequence number was already written; anchors are never replaced."""


class Anchor(Protocol):
    async def put(self, record: AnchorRecord) -> AnchorRecord:
        """Write once and return the stored (signed) record."""
        ...

    async def list(self) -> list[AnchorRecord]: ...
