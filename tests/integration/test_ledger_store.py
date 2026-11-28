"""Own ledger on a real Postgres: persisted, balanced by the database, append-only, two-party RLS."""

from __future__ import annotations

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine

from handel.adapters.payments.own import OwnPayments
from handel.adapters.postgres.ledger import PostgresLedgerStore
from handel.adapters.postgres.tenancy import unit_scope
from handel.domain.model.money import Money
from handel.ports.payments import PaymentsMode

pytestmark = pytest.mark.integration

TOTAL = Money.rupees(12_500)


async def test_simulated_escrow_order_survives_a_restart(engine: AsyncEngine) -> None:
    pay = OwnPayments(PaymentsMode.SIMULATOR, PostgresLedgerStore(engine, "buyer-1"))
    await pay.create_order("O1", "buyer-1", "seller-1", TOTAL, "p")
    await pay.hold("O1", TOTAL, "h")
    await pay.hold("O1", TOTAL, "h")
    await pay.release("O1", TOTAL, Money.rupees(150), "r")

    fresh = PostgresLedgerStore(engine, "seller-1")
    journals = await fresh.load("O1")
    assert [j.id for j in journals] == ["p", "h", "r"]
    assert sum(len(j.postings) for j in journals) == 7


async def test_other_units_cannot_see_the_ledger(engine: AsyncEngine) -> None:
    pay = OwnPayments(PaymentsMode.DIRECT, PostgresLedgerStore(engine, "buyer-1"))
    await pay.create_order("O2", "buyer-1", "seller-1", TOTAL, "p")
    assert await PostgresLedgerStore(engine, "stranger").load("O2") == ()
    with pytest.raises(DBAPIError):
        async with unit_scope(engine, "stranger") as conn:
            await conn.execute(
                text(
                    "INSERT INTO money.ledger_journal "
                    "(order_id, id, kind, buyer_unit_id, seller_unit_id) "
                    "VALUES ('O2', 'x', 'hold', 'buyer-1', 'seller-1')"
                )
            )


async def test_database_refuses_unbalanced_journals_and_edits(engine: AsyncEngine) -> None:
    pay = OwnPayments(PaymentsMode.SIMULATOR, PostgresLedgerStore(engine, "buyer-1"))
    await pay.create_order("O3", "buyer-1", "seller-1", TOTAL, "p")
    with pytest.raises(DBAPIError, match="unbalanced"):
        async with unit_scope(engine, "buyer-1") as conn:
            await conn.execute(
                text(
                    "INSERT INTO money.ledger_journal (order_id, id, kind, buyer_unit_id, "
                    "seller_unit_id) VALUES ('O3', 'bad', 'hold', 'buyer-1', 'seller-1')"
                )
            )
            await conn.execute(
                text(
                    "INSERT INTO money.ledger_posting (order_id, journal_id, n, account, "
                    "amount_paise, buyer_unit_id, seller_unit_id) "
                    "VALUES ('O3', 'bad', 0, 'held', 100, 'buyer-1', 'seller-1')"
                )
            )
    with pytest.raises(DBAPIError, match="append-only"):
        async with engine.begin() as conn:
            await conn.execute(text("UPDATE money.ledger_posting SET amount_paise = 1"))
    assert [j.id for j in await PostgresLedgerStore(engine, "buyer-1").load("O3")] == ["p"]
