"""Adapter wiring from Settings (B-032)."""

from __future__ import annotations

import pytest

from handel.adapters.payments import OwnPayments, build_payments
from handel.config import ConfigError, Settings
from handel.ports.payments import PaymentsMode


def test_payments_adapter_by_mode() -> None:
    direct = build_payments(Settings(_env_file=None, payments_mode=PaymentsMode.DIRECT))
    assert isinstance(direct, OwnPayments)
    assert direct.mode is PaymentsMode.DIRECT

    sim = build_payments(Settings(_env_file=None, payments_mode=PaymentsMode.SIMULATOR))
    assert isinstance(sim, OwnPayments)
    assert sim.mode is PaymentsMode.SIMULATOR


def test_partner_mode_without_adapter_fails_fast() -> None:
    settings = Settings(
        _env_file=None,
        payments_mode=PaymentsMode.PARTNER,
        payments_partner_name="partner",
        payments_partner_api_key="key",
        payments_partner_webhook_secret="secret",
    )
    with pytest.raises(ConfigError, match="no partner escrow adapter"):
        build_payments(settings)
