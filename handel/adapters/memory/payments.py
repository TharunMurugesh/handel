"""In-memory payments fake: the own escrow simulator, plus failure injection for recovery tests."""

from __future__ import annotations

from handel.adapters.payments.own import OwnPayments
from handel.domain.model.money import Money
from handel.ports.payments import PaymentsMode, Statement


class PartnerUnavailableError(RuntimeError):
    pass


class InMemoryPayments(OwnPayments):
    def __init__(self, mode: PaymentsMode = PaymentsMode.SIMULATOR) -> None:
        super().__init__(mode)
        self.fail_next = 0
        self.calls: list[tuple[str, str]] = []

    def _maybe_fail(self, what: str, instruction_id: str) -> None:
        self.calls.append((what, instruction_id))
        if self.fail_next > 0:
            self.fail_next -= 1
            raise PartnerUnavailableError(f"simulated outage during {what}")

    async def hold(self, order_id: str, amount: Money, instruction_id: str) -> Statement:
        self._maybe_fail("hold", instruction_id)
        return await super().hold(order_id, amount, instruction_id)

    async def release(
        self, order_id: str, gross: Money, fee: Money, instruction_id: str
    ) -> Statement:
        self._maybe_fail("release", instruction_id)
        return await super().release(order_id, gross, fee, instruction_id)

    async def refund(self, order_id: str, amount: Money, instruction_id: str) -> Statement:
        self._maybe_fail("refund", instruction_id)
        return await super().refund(order_id, amount, instruction_id)
