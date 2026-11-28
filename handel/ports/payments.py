"""Payments port: escrow-capable, backed by Handel's own ledger (spec M-23, REL-01, ADR-022).

Three implementations sit behind it:

- ``direct``: the parties pay each other (UPI or bank transfer). Handel records the buyer's
  proof of payment and the seller's confirmation in its own ledger; the order is labelled
  *unprotected* (FR-PAY-06). Hold, release and refund don't apply.
- ``simulator``: Handel's own escrow simulator for tests and staging. It behaves like a
  licensed partner (hold, release, refund, statement) without moving real money.
- ``partner``: a licensed escrow partner (bank or RBI-authorised payment aggregator),
  added later as an adapter. Handel never receives customer funds (BIZ-05).

Every call carries an ``instruction_id``; repeating a call with the same id has no further
effect (RULE-E6, RULE-LG2). Amounts are always ``Money`` (integer paise).
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict

from handel.domain.model.money import Money
from handel.domain.rules.ledger import Balances

_FROZEN = ConfigDict(frozen=True, arbitrary_types_allowed=True)


class PaymentsMode(StrEnum):
    DIRECT = "direct"
    SIMULATOR = "simulator"
    PARTNER = "partner"


class PaymentsUnsupportedError(RuntimeError):
    """The operation doesn't exist in this mode (e.g. ``hold`` for direct payments)."""


class PaymentRejectedError(ValueError):
    """The instruction would break a ledger rule; nothing was recorded."""


class PaymentOrder(BaseModel):
    model_config = _FROZEN

    order_id: str
    buyer_unit_id: str
    seller_unit_id: str
    total: Money
    mode: PaymentsMode
    partner_ref: str | None = None


class PaymentProof(BaseModel):
    """A buyer's proof of a direct payment, waiting for the seller to confirm it."""

    model_config = _FROZEN

    proof_id: str
    order_id: str
    amount: Money
    evidence_key: str
    submitted_at: datetime
    confirmed_by: str | None = None


class Statement(BaseModel):
    model_config = _FROZEN

    order_id: str
    mode: PaymentsMode
    protected: bool | None
    balances: Balances
    journal_ids: tuple[str, ...]
    pending_proofs: tuple[PaymentProof, ...] = ()


class Payments(Protocol):
    mode: PaymentsMode

    async def create_order(
        self,
        order_id: str,
        buyer_unit_id: str,
        seller_unit_id: str,
        total: Money,
        instruction_id: str,
    ) -> PaymentOrder: ...

    async def record_payment_proof(
        self, order_id: str, amount: Money, evidence_key: str, instruction_id: str, at: datetime
    ) -> PaymentProof: ...

    async def confirm_payment(
        self, order_id: str, proof_id: str, confirmed_by: str
    ) -> Statement: ...

    async def hold(self, order_id: str, amount: Money, instruction_id: str) -> Statement: ...

    async def release(
        self, order_id: str, gross: Money, fee: Money, instruction_id: str
    ) -> Statement: ...

    async def refund(self, order_id: str, amount: Money, instruction_id: str) -> Statement: ...

    async def statement(self, order_id: str) -> Statement: ...
