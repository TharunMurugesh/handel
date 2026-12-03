"""Payments adapter wiring from settings (B-032, REL-01)."""

from __future__ import annotations

from handel.adapters.payments.own import LedgerStore, OwnPayments
from handel.config import ConfigError, Settings
from handel.ports.payments import PaymentsMode


def build_payments(settings: Settings, store: LedgerStore | None = None) -> OwnPayments:
    """Instantiate the configured payments adapter, failing fast if partner mode has no adapter."""
    mode: PaymentsMode = settings.payments_mode
    if mode is PaymentsMode.PARTNER:
        raise ConfigError(
            "HANDEL_PAYMENTS_MODE=partner requested, "
            "but no partner escrow adapter is installed (REL-01)"
        )
    return OwnPayments(mode, store=store)


__all__ = ["OwnPayments", "build_payments"]
