"""In-memory OTP delivery: keeps what would have been sent, so tests can read the code."""

from __future__ import annotations

from handel.ports.otp import OtpDestination


class InMemoryOtpDelivery:
    def __init__(self) -> None:
        self.delivered: list[tuple[OtpDestination, str, str, str]] = []

    async def deliver(self, to: OtpDestination, code: str, purpose: str, challenge_id: str) -> str:
        self.delivered.append((to, code, purpose, challenge_id))
        return f"mem-otp-{len(self.delivered)}"

    def last_code_for(self, address: str) -> str:
        for to, code, _, _ in reversed(self.delivered):
            if to.address == address:
                return code
        raise LookupError(f"no code delivered to {address}")
