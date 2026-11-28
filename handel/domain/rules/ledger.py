"""Handel's own double-entry payments ledger, one book per order (spec §8.16, RULE-LG1 to RULE-LG6).

The ledger records what is due, paid, held, released, refunded and charged as fees for
every order, in integer paise. It is Handel's record, whether the money itself moves
directly between the parties (REL-01 ``direct``), through Handel's own escrow simulator,
or through a licensed escrow partner. Handel never holds the funds (BIZ-05).

Postings are signed: positive is a debit, negative a credit. Every journal sums to zero,
so the book is balanced by construction (RULE-LG1). Balances are derived from journals,
never stored (RULE-LG6).

Journals and their postings (``T`` order total, ``A`` amount, ``F`` fee):

- ``place``: buyer_due +T, order -T
- ``cancel``: order +A, buyer_due -A (an unpaid amount is no longer owed)
- ``hold``: held +A, buyer_due -A (funds held by escrow, simulator or partner)
- ``direct_payment``: direct_paid +A, buyer_due -A (unprotected, confirmed by the seller)
- ``release``: held -A, seller_released +(A-F), fee +F
- ``refund``: buyer_refunded +A, held -A
- ``fee_invoice``: fee +F, seller_fee_due -F (fee on an unprotected order, invoiced)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from handel.domain.model.money import Money


class AccountKind(StrEnum):
    ORDER = "order"
    BUYER_DUE = "buyer_due"
    HELD = "held"
    DIRECT_PAID = "direct_paid"
    SELLER_RELEASED = "seller_released"
    FEE = "fee"
    SELLER_FEE_DUE = "seller_fee_due"
    BUYER_REFUNDED = "buyer_refunded"


class JournalKind(StrEnum):
    PLACE = "place"
    CANCEL = "cancel"
    HOLD = "hold"
    DIRECT_PAYMENT = "direct_payment"
    RELEASE = "release"
    REFUND = "refund"
    FEE_INVOICE = "fee_invoice"


class LedgerError(ValueError):
    """A journal that would break a ledger rule. The book is left unchanged."""


@dataclass(frozen=True, slots=True)
class Posting:
    account: AccountKind
    amount: Money


@dataclass(frozen=True, slots=True)
class Journal:
    """One balanced money event. ``id`` is the instruction or event ID (idempotency key)."""

    id: str
    order_id: str
    kind: JournalKind
    postings: tuple[Posting, ...]
    reference: str | None = None

    def __post_init__(self) -> None:
        if not self.id or not self.order_id:
            raise LedgerError("a journal needs an id and an order id")
        if len(self.postings) < 2:
            raise LedgerError("RULE-LG1: a journal has at least two postings")
        if any(p.amount.paise == 0 for p in self.postings):
            raise LedgerError("RULE-LG1: no zero postings")
        if Money.total([p.amount for p in self.postings]).paise != 0:
            raise LedgerError("RULE-LG1: postings must sum to zero")

    def amount_on(self, account: AccountKind) -> Money:
        return Money.total([p.amount for p in self.postings if p.account is account])


def _positive(amount: Money, what: str) -> None:
    if amount.paise <= 0:
        raise LedgerError(f"{what} must be positive")


def place(journal_id: str, order_id: str, total: Money) -> Journal:
    _positive(total, "order total")
    return Journal(
        journal_id,
        order_id,
        JournalKind.PLACE,
        (Posting(AccountKind.BUYER_DUE, total), Posting(AccountKind.ORDER, -total)),
    )


def cancel(journal_id: str, order_id: str, amount: Money) -> Journal:
    _positive(amount, "cancelled amount")
    return Journal(
        journal_id,
        order_id,
        JournalKind.CANCEL,
        (Posting(AccountKind.ORDER, amount), Posting(AccountKind.BUYER_DUE, -amount)),
    )


def hold(journal_id: str, order_id: str, amount: Money, reference: str | None = None) -> Journal:
    _positive(amount, "held amount")
    return Journal(
        journal_id,
        order_id,
        JournalKind.HOLD,
        (Posting(AccountKind.HELD, amount), Posting(AccountKind.BUYER_DUE, -amount)),
        reference,
    )


def direct_payment(journal_id: str, order_id: str, amount: Money, proof_ref: str) -> Journal:
    _positive(amount, "paid amount")
    if not proof_ref:
        raise LedgerError("RULE-LG5: a direct payment needs a proof-of-payment reference")
    return Journal(
        journal_id,
        order_id,
        JournalKind.DIRECT_PAYMENT,
        (Posting(AccountKind.DIRECT_PAID, amount), Posting(AccountKind.BUYER_DUE, -amount)),
        proof_ref,
    )


def release(journal_id: str, order_id: str, gross: Money, fee: Money) -> Journal:
    _positive(gross, "released amount")
    if fee.paise < 0 or fee > gross:
        raise LedgerError("RULE-LG4: the fee is between zero and the released amount")
    postings = [Posting(AccountKind.HELD, -gross)]
    if gross - fee != Money.zero():
        postings.append(Posting(AccountKind.SELLER_RELEASED, gross - fee))
    if fee != Money.zero():
        postings.append(Posting(AccountKind.FEE, fee))
    return Journal(journal_id, order_id, JournalKind.RELEASE, tuple(postings))


def refund(journal_id: str, order_id: str, amount: Money) -> Journal:
    _positive(amount, "refunded amount")
    return Journal(
        journal_id,
        order_id,
        JournalKind.REFUND,
        (Posting(AccountKind.BUYER_REFUNDED, amount), Posting(AccountKind.HELD, -amount)),
    )


def fee_invoice(journal_id: str, order_id: str, fee: Money) -> Journal:
    _positive(fee, "invoiced fee")
    return Journal(
        journal_id,
        order_id,
        JournalKind.FEE_INVOICE,
        (Posting(AccountKind.FEE, fee), Posting(AccountKind.SELLER_FEE_DUE, -fee)),
    )


@dataclass(frozen=True, slots=True)
class Balances:
    """What every party can see for one order (FR-PAY-02, FR-PAY-05)."""

    total: Money
    due: Money
    held: Money
    direct_paid: Money
    released: Money
    fees: Money
    fee_invoiced: Money
    refunded: Money
    cancelled: Money

    @property
    def paid(self) -> Money:
        return (
            self.held
            + self.released
            + self.fees
            - self.fee_invoiced
            + self.refunded
            + (self.direct_paid)
        )


@dataclass(frozen=True, slots=True)
class Book:
    """An order's journals, append-only (RULE-LG2). ``post`` returns a new book."""

    order_id: str
    journals: tuple[Journal, ...] = field(default_factory=tuple)

    def balance(self, account: AccountKind) -> Money:
        return Money.total([j.amount_on(account) for j in self.journals])

    def balances(self) -> Balances:
        placed = Money.total(
            [
                j.amount_on(AccountKind.BUYER_DUE)
                for j in self.journals
                if j.kind is JournalKind.PLACE
            ]
        )
        return Balances(
            total=placed,
            due=self.balance(AccountKind.BUYER_DUE),
            held=self.balance(AccountKind.HELD),
            direct_paid=self.balance(AccountKind.DIRECT_PAID),
            released=self.balance(AccountKind.SELLER_RELEASED),
            fees=self.balance(AccountKind.FEE),
            fee_invoiced=-self.balance(AccountKind.SELLER_FEE_DUE),
            refunded=self.balance(AccountKind.BUYER_REFUNDED),
            cancelled=placed + self.balance(AccountKind.ORDER),
        )

    @property
    def protected(self) -> bool | None:
        """True once escrow holds funds, False once paid directly, None before any payment."""
        kinds = {j.kind for j in self.journals}
        if JournalKind.HOLD in kinds:
            return True
        if JournalKind.DIRECT_PAYMENT in kinds:
            return False
        return None

    def find(self, journal_id: str) -> Journal | None:
        return next((j for j in self.journals if j.id == journal_id), None)

    def post(self, journal: Journal) -> Book:
        if journal.order_id != self.order_id:
            raise LedgerError("journal belongs to another order")
        existing = self.find(journal.id)
        if existing is not None:
            if existing == journal:
                return self
            raise LedgerError(f"RULE-LG2: journal id {journal.id} reused with different content")
        self._check(journal)
        return Book(self.order_id, (*self.journals, journal))

    def _check(self, journal: Journal) -> None:
        placed = any(j.kind is JournalKind.PLACE for j in self.journals)
        if journal.kind is JournalKind.PLACE:
            if placed:
                raise LedgerError("RULE-LG3: an order is placed once")
            return
        if not placed:
            raise LedgerError("RULE-LG3: the first journal places the order")
        b = self.balances()
        kind = journal.kind
        takes_due = kind in (JournalKind.HOLD, JournalKind.DIRECT_PAYMENT, JournalKind.CANCEL)
        if takes_due and -journal.amount_on(AccountKind.BUYER_DUE) > b.due:
            raise LedgerError("RULE-LG4: more than the amount still due")
        if kind is JournalKind.HOLD and self.protected is False:
            raise LedgerError("RULE-LG5: an order paid directly can't also use escrow")
        if kind is JournalKind.DIRECT_PAYMENT and self.protected is True:
            raise LedgerError("RULE-LG5: an escrow order can't also be paid directly")
        takes_held = kind in (JournalKind.RELEASE, JournalKind.REFUND)
        if takes_held and -journal.amount_on(AccountKind.HELD) > b.held:
            raise LedgerError("RULE-LG4: more than is held")
        if kind is JournalKind.FEE_INVOICE and self.protected is not False:
            raise LedgerError("RULE-LG5: fees are invoiced only on orders paid directly")


def replay(order_id: str, journals: list[Journal] | tuple[Journal, ...]) -> Book:
    """Rebuild a book from stored journals, re-checking every rule on the way."""
    book = Book(order_id)
    for journal in journals:
        book = book.post(journal)
    return book
