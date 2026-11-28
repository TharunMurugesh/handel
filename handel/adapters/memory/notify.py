"""In-memory notifier: records email and SMS and honours idempotency keys."""

from __future__ import annotations

from handel.ports.notify import Notification, NotifyResult


class InMemoryNotifier:
    def __init__(self) -> None:
        self.sent: list[Notification] = []
        self._by_key: dict[str, NotifyResult] = {}

    async def send(self, notification: Notification) -> NotifyResult:
        existing = self._by_key.get(notification.idempotency_key)
        if existing is not None:
            return existing.model_copy(update={"duplicate": True})
        self.sent.append(notification)
        result = NotifyResult(
            idempotency_key=notification.idempotency_key, provider_ref=f"mem-n-{len(self.sent)}"
        )
        self._by_key[notification.idempotency_key] = result
        return result
