"""CLI operator commands (B-007)."""

from __future__ import annotations

import pytest

from handel.interfaces.cli import main


def test_check_config_ok_offline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("HANDEL_ENV", "local")
    monkeypatch.setenv("HANDEL_MODEL_MODE", "replay")
    monkeypatch.setenv("HANDEL_PAYMENTS_MODE", "direct")
    code = main(["check-config"])
    assert code == 0
    out = capsys.readouterr().out
    assert "config OK" in out


def test_check_config_lists_missing_settings(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("HANDEL_PAYMENTS_MODE", "partner")
    monkeypatch.delenv("HANDEL_PAYMENTS_PARTNER_NAME", raising=False)
    monkeypatch.delenv("HANDEL_PAYMENTS_PARTNER_API_KEY", raising=False)
    monkeypatch.delenv("HANDEL_PAYMENTS_PARTNER_WEBHOOK_SECRET", raising=False)
    code = main(["check-config"])
    assert code == 1
    err = capsys.readouterr().err
    assert "HANDEL_PAYMENTS_PARTNER_NAME" in err
    assert "HANDEL_PAYMENTS_PARTNER_API_KEY" in err
    assert "HANDEL_PAYMENTS_PARTNER_WEBHOOK_SECRET" in err
