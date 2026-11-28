"""Handel's own payments: direct payments recorded in the own ledger, and the own escrow simulator.

Both run on the domain ledger (``domain/rules/ledger.py``). Neither moves real money:
in ``direct`` mode the parties pay each other and Handel records proof and confirmation;
in ``simulator`` mode Handel plays the part of a licensed escrow partner for tests and
staging (REL-01). Journals are kept in a ``LedgerStore``; the in-memory store is the
default, the Postgres store (``adapters/postgres/ledger.py``) persists them.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import datetime
from typing import Protocol

from handel.domain.model.money import Money
from handel.domain.rules import ledger as lg
from handel.domain.rules.ledger import Book, Journal, LedgerError
from handel.ports.payments import (
    PaymentOrder,
    PaymentProof,
    PaymentRejectedError,
    PaymentsMode,
    PaymentsUnsupportedError,
    Statement,
)


class LedgerStore(Protocol):
    async def load(self, order_id: str) -> Sequence[Journal]: ...

    async def append(self, journal: Journal, order: PaymentOrder) -> None: ...


class InMemoryLedgerStore:
    def __init__(self) -> None:
        self.journals: dict[str, list[Journal]] = {}

    async def load(self, order_id: str) -> Sequence[Journal]:
        return tuple(self.journals.get(order_id, ()))

    async def append(self, journal: Journal, order: PaymentOrder) -> None:
        self.journals.setdefault(journal.order_id, []).append(journal)


class OwnPayments:
    def __init__(self, mode: PaymentsMode, store: LedgerStore | None = None) -> None:
        if mode is PaymentsMode.PARTNER:
            raise ValueError("partner escrow is a separate adapter (REL-01)")
        self.mode = mode
        self.store: LedgerStore = store or InMemoryLedgerStore()
        self.orders: dict[str, PaymentOrder] = {}
        self.proofs: dict[str, dict[str, PaymentProof]] = {}

    def _order(self, order_id: str) -> PaymentOrder:
        try:
            return self.orders[order_id]
        except KeyError:
            raise PaymentRejectedError(f"unknown order {order_id}") from None

    def _require(self, mode: PaymentsMode, what: str) -> None:
        if self.mode is not mode:
            raise PaymentsUnsupportedError(f"{what} is not available in {self.mode} mode")

    async def _book(self, order_id: str) -> Book:
        return lg.replay(order_id, list(await self.store.load(order_id)))

    async def _post(self, order: PaymentOrder, build: Callable[[], Journal]) -> Book:
        try:
            journal = build()
            book = await self._book(order.order_id)
            posted = book.post(journal)
        except LedgerError as exc:
            raise PaymentRejectedError(str(exc)) from exc
        if posted is not book:
            await self.store.append(journal, order)
        return posted

    def _statement(self, order: PaymentOrder, book: Book) -> Statement:
        pending = tuple(
            p for p in self.proofs.get(order.order_id, {}).values() if p.confirmed_by is None
        )
        return Statement(
            order_id=order.order_id,
            mode=self.mode,
            protected=book.protected,
            balances=book.balances(),
            journal_ids=tuple(j.id for j in book.journals),
            pending_proofs=pending,
        )

    async def create_order(
        self,
        order_id: str,
        buyer_unit_id: str,
        seller_unit_id: str,
        total: Money,
        instruction_id: str,
    ) -> PaymentOrder:
        order = PaymentOrder(
            order_id=order_id,
            buyer_unit_id=buyer_unit_id,
            seller_unit_id=seller_unit_id,
            total=total,
            mode=self.mode,
            partner_ref=f"sim-{order_id}" if self.mode is PaymentsMode.SIMULATOR else None,
        )
        existing = self.orders.get(order_id)
        if existing is not None and existing != order:
            raise PaymentRejectedError(f"order {order_id} already exists with other terms")
        self.orders[order_id] = order
        await self._post(order, lambda: lg.place(instruction_id, order_id, total))
        return order

    async def record_payment_proof(
        self, order_id: str, amount: Money, evidence_key: str, instruction_id: str, at: datetime
    ) -> PaymentProof:
        self._require(PaymentsMode.DIRECT, "recording a direct payment")
        self._order(order_id)
        if amount.paise <= 0 or not evidence_key:
            raise PaymentRejectedError("a payment proof needs a positive amount and evidence")
        proofs = self.proofs.setdefault(order_id, {})
        proof = PaymentProof(
            proof_id=instruction_id,
            order_id=order_id,
            amount=amount,
            evidence_key=evidence_key,
            submitted_at=at,
        )
        existing = proofs.get(instruction_id)
        if existing is not None:
            if existing.model_copy(update={"confirmed_by": None}) != proof:
                raise PaymentRejectedError(f"proof {instruction_id} reused with other content")
            return existing
        proofs[instruction_id] = proof
        return proof

    async def confirm_payment(self, order_id: str, proof_id: str, confirmed_by: str) -> Statement:
        """The seller confirms money arrived; only then does the ledger record it (RULE-LG5)."""
        self._require(PaymentsMode.DIRECT, "confirming a direct payment")
        order = self._order(order_id)
        if confirmed_by != order.seller_unit_id:
            raise PaymentRejectedError("only the receiving seller can confirm a direct payment")
        proof = self.proofs.get(order_id, {}).get(proof_id)
        if proof is None:
            raise PaymentRejectedError(f"unknown payment proof {proof_id}")
        book = await self._post(
            order,
            lambda: lg.direct_payment(
                f"{proof_id}:confirmed", order_id, proof.amount, proof.evidence_key
            ),
        )
        self.proofs[order_id][proof_id] = proof.model_copy(update={"confirmed_by": confirmed_by})
        return self._statement(order, book)

    async def hold(self, order_id: str, amount: Money, instruction_id: str) -> Statement:
        self._require(PaymentsMode.SIMULATOR, "holding funds")
        order = self._order(order_id)
        reference = f"{order.partner_ref}:{instruction_id}"
        book = await self._post(order, lambda: lg.hold(instruction_id, order_id, amount, reference))
        return self._statement(order, book)

    async def release(
        self, order_id: str, gross: Money, fee: Money, instruction_id: str
    ) -> Statement:
        self._require(PaymentsMode.SIMULATOR, "releasing funds")
        order = self._order(order_id)
        book = await self._post(order, lambda: lg.release(instruction_id, order_id, gross, fee))
        return self._statement(order, book)

    async def refund(self, order_id: str, amount: Money, instruction_id: str) -> Statement:
        self._require(PaymentsMode.SIMULATOR, "refunding funds")
        order = self._order(order_id)
        book = await self._post(order, lambda: lg.refund(instruction_id, order_id, amount))
        return self._statement(order, book)

    async def statement(self, order_id: str) -> Statement:
        order = self._order(order_id)
        return self._statement(order, await self._book(order_id))
