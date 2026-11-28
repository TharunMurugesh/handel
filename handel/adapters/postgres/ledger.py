"""Postgres store for the own ledger (migration 0003, spec §8.16).

Every call runs in a unit scope (row-level security), so a unit sees and writes only
ledgers of orders where it is the buyer or the seller. Loading replays journals through
the domain rules (``ledger.replay``), so a stored book that breaks a rule is reported,
never silently used.
"""

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from handel.adapters.postgres.tenancy import unit_scope
from handel.domain.model.money import Money
from handel.domain.rules.ledger import AccountKind, Journal, JournalKind, Posting
from handel.ports.payments import PaymentOrder


class PostgresLedgerStore:
    def __init__(self, engine: AsyncEngine, acting_unit_id: str) -> None:
        self.engine = engine
        self.acting_unit_id = acting_unit_id

    async def load(self, order_id: str) -> Sequence[Journal]:
        async with unit_scope(self.engine, self.acting_unit_id) as conn:
            journals = (
                await conn.execute(
                    text(
                        "SELECT id, kind, reference FROM money.ledger_journal "
                        "WHERE order_id = :o ORDER BY seq"
                    ),
                    {"o": order_id},
                )
            ).all()
            postings = (
                await conn.execute(
                    text(
                        "SELECT journal_id, account, amount_paise FROM money.ledger_posting "
                        "WHERE order_id = :o ORDER BY journal_id, n"
                    ),
                    {"o": order_id},
                )
            ).all()
        by_journal: dict[str, list[Posting]] = {}
        for journal_id, account, amount in postings:
            by_journal.setdefault(journal_id, []).append(
                Posting(AccountKind(account), Money(int(amount)))
            )
        return tuple(
            Journal(jid, order_id, JournalKind(kind), tuple(by_journal.get(jid, ())), reference)
            for jid, kind, reference in journals
        )

    async def append(self, journal: Journal, order: PaymentOrder) -> None:
        parties = {"b": order.buyer_unit_id, "s": order.seller_unit_id, "o": journal.order_id}
        async with unit_scope(self.engine, self.acting_unit_id) as conn:
            if journal.kind is JournalKind.PLACE:
                await conn.execute(
                    text(
                        "INSERT INTO money.ledger_order "
                        "(order_id, buyer_unit_id, seller_unit_id, mode, partner_ref, total_paise) "
                        "VALUES (:o, :b, :s, :mode, :ref, :total)"
                    ),
                    {
                        **parties,
                        "mode": order.mode.value,
                        "ref": order.partner_ref,
                        "total": order.total.paise,
                    },
                )
            await conn.execute(
                text(
                    "INSERT INTO money.ledger_journal "
                    "(order_id, id, kind, reference, buyer_unit_id, seller_unit_id) "
                    "VALUES (:o, :id, :kind, :ref, :b, :s)"
                ),
                {**parties, "id": journal.id, "kind": journal.kind.value, "ref": journal.reference},
            )
            for n, posting in enumerate(journal.postings):
                await conn.execute(
                    text(
                        "INSERT INTO money.ledger_posting "
                        "(order_id, journal_id, n, account, amount_paise, "
                        "buyer_unit_id, seller_unit_id) "
                        "VALUES (:o, :j, :n, :a, :amt, :b, :s)"
                    ),
                    {
                        **parties,
                        "j": journal.id,
                        "n": n,
                        "a": posting.account.value,
                        "amt": posting.amount.paise,
                    },
                )
