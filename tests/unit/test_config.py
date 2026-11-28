"""Settings: offline by default (NF-15), fail fast when a relaxation is half-configured."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from handel.config import (
    Environment,
    LLMFamily,
    ModelMode,
    OtpProvider,
    Provider,
    Settings,
    SpeechFamily,
    StorageBackend,
)
from handel.ports.payments import PaymentsMode


def make(**kw: Any) -> Settings:
    return Settings(_env_file=None, **kw)  # type: ignore[call-arg]


def error_text(**kw: Any) -> str:
    with pytest.raises(ValidationError) as info:
        make(**kw)
    return str(info.value)


def test_defaults_need_no_external_keys() -> None:
    s = make()
    assert s.missing_settings() == []
    assert s.model_mode is ModelMode.REPLAY
    assert all(s.llm_provider(f) is Provider.FIXTURE for f in LLMFamily)
    assert all(s.speech_provider(f) is Provider.FIXTURE for f in SpeechFamily)
    assert s.payments_mode is PaymentsMode.DIRECT
    assert s.calls_enabled is False
    assert s.storage_backend is StorageBackend.FILESYSTEM


def test_env_example_loads_offline() -> None:
    example = Path(__file__).resolve().parents[2] / ".env.example"
    s = Settings(_env_file=example)  # type: ignore[call-arg]
    assert s.flags_file is None
    assert s.missing_settings() == []


def test_calls_need_telephony_settings() -> None:
    text = error_text(calls_enabled=True)
    for name in ("VOBIZ_AUTH_ID", "VOBIZ_AUTH_TOKEN", "VOBIZ_NUMBER", "PUBLIC_BASE_URL"):
        assert f"HANDEL_{name}" in text


def test_hosted_llm_needs_a_key_only_when_it_will_be_called() -> None:
    make(llm_provider_understanding=Provider.HOSTED)
    text = error_text(llm_provider_understanding=Provider.HOSTED, model_mode=ModelMode.LIVE)
    assert "HANDEL_ANTHROPIC_API_KEY" in text
    make(
        llm_provider_understanding=Provider.HOSTED,
        model_mode=ModelMode.LIVE,
        anthropic_api_key="k",
    )


def test_self_hosted_llm_and_speech_need_endpoints() -> None:
    text = error_text(
        llm_provider_extraction=Provider.SELF_HOSTED,
        speech_provider_stt=Provider.SELF_HOSTED,
        speech_provider_tts=Provider.HOSTED,
        model_mode=ModelMode.RECORD,
    )
    assert "HANDEL_LLM_SELF_HOSTED_BASE_URL" in text
    assert "HANDEL_LLM_SELF_HOSTED_MODEL" in text
    assert "HANDEL_SPEECH_SELF_HOSTED_BASE_URL" in text
    assert "HANDEL_SARVAM_API_KEY" in text


def test_partner_payments_storage_whatsapp_and_otp_need_settings() -> None:
    text = error_text(
        payments_mode=PaymentsMode.PARTNER,
        storage_backend=StorageBackend.S3,
        whatsapp_enabled=True,
        otp_provider=OtpProvider.GATEWAY,
    )
    for name in (
        "PAYMENTS_PARTNER_NAME",
        "PAYMENTS_PARTNER_API_KEY",
        "S3_ENDPOINT_URL",
        "S3_ACCESS_KEY",
        "WHATSAPP_ACCESS_TOKEN",
        "SMS_GATEWAY_API_KEY",
    ):
        assert f"HANDEL_{name}" in text
    assert "HANDEL_TELEGRAM_BOT_TOKEN" in error_text(otp_provider=OtpProvider.TELEGRAM)


def test_production_refuses_fixtures_fakes_and_missing_keys() -> None:
    text = error_text(env=Environment.PRODUCTION)
    assert "HANDEL_PHONE_ENCRYPTION_KEY" in text
    assert "MODEL_MODE must be live" in text
    assert "fixture providers are not allowed" in text
    assert "OTP_PROVIDER=memory" in text
    assert "memory loses data" in error_text(
        env=Environment.PRODUCTION, storage_backend=StorageBackend.MEMORY
    )
    assert "escrow simulator" in error_text(
        env=Environment.PRODUCTION, payments_mode=PaymentsMode.SIMULATOR
    )


def test_a_complete_production_configuration_passes() -> None:
    families: dict[str, Any] = {f"llm_provider_{f.value}": Provider.SELF_HOSTED for f in LLMFamily}
    families |= {f"speech_provider_{f.value}": Provider.SELF_HOSTED for f in SpeechFamily}
    s = make(
        env=Environment.PRODUCTION,
        model_mode=ModelMode.LIVE,
        phone_encryption_key="e",
        phone_hash_key="h",
        anchor_signing_key="a",
        llm_self_hosted_base_url="http://llm:8000/v1",
        llm_self_hosted_model="open-model",
        speech_self_hosted_base_url="http://speech:9000",
        otp_provider=OtpProvider.TELEGRAM,
        telegram_bot_token="t",
        **families,
    )
    assert s.production_problems() == []
