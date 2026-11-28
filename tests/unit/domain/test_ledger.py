"""Own payments ledger (spec §8.16, RULE-LG1 to RULE-LG6)."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from handel.domain.model.money import Money
from handel.domain.rules import ledger as lg
from handel.domain.rules.ledger import AccountKind, Book, Journal, JournalKind, LedgerError, Posting

ORDER = "order-1"
T = Money.rupees(10_000)


def placed() -> Book:
    return Book(ORDER).post(lg.place("j-place", ORDER, T))


def test_place_hold_release_with_fee() -> None:
    book = placed().post(lg.hold("j-hold", ORDER, T, reference="sim-1"))
    book = book.post(lg.release("j-rel", ORDER, T, Money.rupees(150)))
    b = book.balances()
    assert b.total == T
    assert b.due == Money.zero()
    assert b.held == Money.zero()
    assert b.released == Money.rupees(9_850)
    assert b.fees == Money.rupees(150)
    assert b.paid == T
    assert book.protected is True


def test_partial_refund_after_dispute() -> None:
    book = placed().post(lg.hold("h", ORDER, T))
    book = book.post(lg.refund("r", ORDER, Money.rupees(2_000)))
    book = book.post(lg.release("rel", ORDER, Money.rupees(8_000), Money.rupees(100)))
    b = book.balances()
    assert (b.refunded, b.released, b.fees, b.held) == (
        Money.rupees(2_000),
        Money.rupees(7_900),
        Money.rupees(100),
        Money.zero(),
    )
    assert b.paid == T


def test_direct_payment_then_fee_invoice() -> None:
    book = placed().post(lg.direct_payment("d", ORDER, T, proof_ref="upi-utr-123"))
    book = book.post(lg.fee_invoice("f", ORDER, Money.rupees(150)))
    b = book.balances()
    assert book.protected is False
    assert b.direct_paid == T
    assert b.fee_invoiced == Money.rupees(150)
    assert b.paid == T
    assert book.find("d") is not None
    assert book.find("d").reference == "upi-utr-123"  # type: ignore[union-attr]


def test_cancel_unpaid_balance() -> None:
    book = placed().post(lg.hold("h", ORDER, Money.rupees(4_000)))
    book = book.post(lg.cancel("c", ORDER, Money.rupees(6_000)))
    b = book.balances()
    assert b.cancelled == Money.rupees(6_000)
    assert b.due == Money.zero()
    assert b.held == Money.rupees(4_000)


def test_release_all_as_fee_and_release_without_fee() -> None:
    small = Money(500)
    book = placed().post(lg.hold("h", ORDER, small + small))
    book = book.post(lg.release("all-fee", ORDER, small, small))
    book = book.post(lg.release("no-fee", ORDER, small, Money.zero()))
    assert book.balances().fees == small
    assert book.balances().released == small
    assert len(book.find("all-fee").postings) == 2  # type: ignore[union-attr]
    assert len(book.find("no-fee").postings) == 2  # type: ignore[union-attr]


def test_protected_is_unknown_before_any_payment() -> None:
    assert placed().protected is None


def test_same_journal_twice_is_a_no_op() -> None:
    book = placed()
    assert book.post(lg.place("j-place", ORDER, T)) is book


def test_reusing_a_journal_id_with_other_content_fails() -> None:
    with pytest.raises(LedgerError, match="reused"):
        placed().post(lg.place("j-place", ORDER, Money.rupees(1)))


def test_journal_shape_rules() -> None:
    with pytest.raises(LedgerError, match="id"):
        Journal("", ORDER, JournalKind.PLACE, ())
    with pytest.raises(LedgerError, match="two postings"):
        Journal("j", ORDER, JournalKind.PLACE, (Posting(AccountKind.HELD, T),))
    with pytest.raises(LedgerError, match="zero postings"):
        Journal(
            "j",
            ORDER,
            JournalKind.PLACE,
            (Posting(AccountKind.HELD, Money.zero()), Posting(AccountKind.ORDER, Money.zero())),
        )
    with pytest.raises(LedgerError, match="sum to zero"):
        Journal(
            "j",
            ORDER,
            JournalKind.PLACE,
            (Posting(AccountKind.HELD, T), Posting(AccountKind.ORDER, Money(-1))),
        )


@pytest.mark.parametrize(
    "build",
    [
        lambda: lg.place("j", ORDER, Money.zero()),
        lambda: lg.cancel("j", ORDER, Money(-1)),
        lambda: lg.hold("j", ORDER, Money.zero()),
        lambda: lg.direct_payment("j", ORDER, Money.zero(), "p"),
        lambda: lg.release("j", ORDER, Money.zero(), Money.zero()),
        lambda: lg.refund("j", ORDER, Money(-5)),
        lambda: lg.fee_invoice("j", ORDER, Money.zero()),
    ],
)
def test_amounts_must_be_positive(build: object) -> None:
    with pytest.raises(LedgerError, match="positive"):
        build()  # type: ignore[operator]


def test_direct_payment_needs_proof() -> None:
    with pytest.raises(LedgerError, match="proof"):
        lg.direct_payment("j", ORDER, T, "")


def test_fee_bounds_on_release() -> None:
    with pytest.raises(LedgerError, match="fee"):
        lg.release("j", ORDER, T, Money(-1))
    with pytest.raises(LedgerError, match="fee"):
        lg.release("j", ORDER, T, T + Money(1))


def test_book_rules() -> None:
    with pytest.raises(LedgerError, match="another order"):
        Book("other").post(lg.place("j", ORDER, T))
    with pytest.raises(LedgerError, match="first journal"):
        Book(ORDER).post(lg.hold("h", ORDER, T))
    with pytest.raises(LedgerError, match="placed once"):
        placed().post(lg.place("j2", ORDER, T))
    with pytest.raises(LedgerError, match="still due"):
        placed().post(lg.hold("h", ORDER, T + Money(1)))
    with pytest.raises(LedgerError, match="still due"):
        placed().post(lg.direct_payment("d", ORDER, T + Money(1), "p"))
    with pytest.raises(LedgerError, match="still due"):
        placed().post(lg.cancel("c", ORDER, T + Money(1)))
    with pytest.raises(LedgerError, match="more than is held"):
        placed().post(lg.release("r", ORDER, Money(1), Money.zero()))
    with pytest.raises(LedgerError, match="more than is held"):
        placed().post(lg.refund("r", ORDER, Money(1)))


def test_escrow_and_direct_payment_never_mix() -> None:
    half = Money.rupees(5_000)
    held = placed().post(lg.hold("h", ORDER, half))
    with pytest.raises(LedgerError, match="escrow order"):
        held.post(lg.direct_payment("d", ORDER, half, "p"))
    direct = placed().post(lg.direct_payment("d", ORDER, half, "p"))
    with pytest.raises(LedgerError, match="paid directly"):
        direct.post(lg.hold("h", ORDER, half))


def test_fee_invoices_only_on_direct_orders() -> None:
    with pytest.raises(LedgerError, match="invoiced only"):
        placed().post(lg.fee_invoice("f", ORDER, Money(100)))
    with pytest.raises(LedgerError, match="invoiced only"):
        placed().post(lg.hold("h", ORDER, T)).post(lg.fee_invoice("f", ORDER, Money(100)))


def test_replay_rebuilds_and_rechecks() -> None:
    journals = [
        lg.place("p", ORDER, T),
        lg.hold("h", ORDER, T),
        lg.release("r", ORDER, T, Money(100)),
    ]
    assert (
        lg.replay(ORDER, journals).balances()
        == Book(ORDER).post(journals[0]).post(journals[1]).post(journals[2]).balances()
    )
    with pytest.raises(LedgerError):
        lg.replay(ORDER, [journals[1]])


amounts = st.integers(min_value=1, max_value=50_000_000).map(Money)
ops = st.lists(
    st.tuples(
        st.sampled_from(["hold", "direct", "release", "refund", "cancel", "fee"]),
        amounts,
        st.integers(min_value=0, max_value=100),
    ),
    max_size=25,
)


def attempt(book: Book, n: int, op: str, amount: Money, fee_pct: int) -> Book:
    jid = f"j{n}"
    try:
        if op == "hold":
            return book.post(lg.hold(jid, ORDER, amount))
        if op == "direct":
            return book.post(lg.direct_payment(jid, ORDER, amount, f"proof-{n}"))
        if op == "release":
            return book.post(lg.release(jid, ORDER, amount, amount.scale(fee_pct).divide(100)))
        if op == "refund":
            return book.post(lg.refund(jid, ORDER, amount))
        if op == "cancel":
            return book.post(lg.cancel(jid, ORDER, amount))
        return book.post(lg.fee_invoice(jid, ORDER, amount))
    except LedgerError:
        return book


@settings(max_examples=300)
@given(total=amounts, steps=ops)
def test_any_sequence_keeps_the_book_balanced_and_conserved(
    total: Money, steps: list[tuple[str, Money, int]]
) -> None:
    book = Book(ORDER).post(lg.place("p", ORDER, total))
    for n, (op, amount, fee_pct) in enumerate(steps):
        before = book
        book = attempt(book, n, op, amount, fee_pct)
        assert book is before or len(book.journals) == len(before.journals) + 1
        all_accounts = Money.total([book.balance(a) for a in AccountKind])
        assert all_accounts == Money.zero()
        b = book.balances()
        for value in (b.due, b.held, b.direct_paid, b.released, b.fees, b.refunded, b.cancelled):
            assert not value.is_negative()
        assert b.due + b.paid + b.cancelled == b.total
        assert not (b.held + b.released + b.refunded != Money.zero() and b.direct_paid.paise > 0)
