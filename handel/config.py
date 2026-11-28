"""Runtime settings, read from environment variables prefixed ``HANDEL_``.

Secrets live only in the environment (``.env`` locally, never committed).

Settings come in two groups (architecture §11.2, ADR-021):

- **Core**: what Handel itself needs (database, storage, keys, environment, model mode).
  With core settings alone and every relaxation off, the full stack runs offline on
  fakes and recorded fixtures (NF-15).
- **Relaxations** REL-01 to REL-07: one block per outside service Handel is allowed to use.
  Each block is off while its settings are empty. Turning a feature on without the settings
  it needs fails at startup with a message naming the missing settings.
"""

from __future__ import annotations

from enum import StrEnum
from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    LOCAL = "local"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"


class ModelMode(StrEnum):
    """How the LLM and speech ports behave (architecture §11.2, §12.4).

    - ``replay``: answer only from recorded fixtures; a missing fixture is an error.
      Default everywhere; the other modes are chosen deliberately because they spend money.
    - ``record``: call the live provider and save the answer as a fixture.
    - ``live``: call the live provider, save nothing.
    """

    REPLAY = "replay"
    RECORD = "record"
    LIVE = "live"


class Provider(StrEnum):
    """Who answers a model or speech task family (REL-02, REL-03)."""

    FIXTURE = "fixture"
    SELF_HOSTED = "self_hosted"
    HOSTED = "hosted"


class LLMFamily(StrEnum):
    """LLM task families routed separately (architecture §7.2)."""

    UNDERSTANDING = "understanding"
    EXTRACTION = "extraction"
    PLANNING = "planning"
    WRITING = "writing"
    CALLS = "calls"


class SpeechFamily(StrEnum):
    STT = "stt"
    TTS = "tts"


class StorageBackend(StrEnum):
    MEMORY = "memory"
    FILESYSTEM = "filesystem"
    S3 = "s3"


class PaymentsMode(StrEnum):
    """REL-01. ``direct``: unprotected payments between the parties, recorded in Handel's
    own ledger. ``simulator``: Handel's own escrow simulator (tests, staging).
    ``partner``: a licensed escrow partner behind the payments port."""

    DIRECT = "direct"
    SIMULATOR = "simulator"
    PARTNER = "partner"


class OtpProvider(StrEnum):
    """REL-05. ``telegram`` confirms login through the verified Telegram identity."""

    MEMORY = "memory"
    TELEGRAM = "telegram"
    GATEWAY = "gateway"


class ConfigError(ValueError):
    """A feature is switched on without the settings it needs."""


def _empty(value: SecretStr | str) -> bool:
    raw = value.get_secret_value() if isinstance(value, SecretStr) else value
    return not raw.strip()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="HANDEL_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    env: Environment = Environment.LOCAL
    database_url: str = "postgresql+asyncpg://handel:handel@localhost:5432/handel"
    model_mode: ModelMode = ModelMode.REPLAY
    fixtures_dir: Path = Path("tests/fixtures")
    flags_file: Path | None = None

    worker_heartbeat_seconds: float = 30.0
    worker_poll_seconds: float = 0.5
    job_lease_seconds: float = 60.0
    outbox_lease_seconds: float = 30.0

    phone_encryption_key: SecretStr = SecretStr("")
    phone_hash_key: SecretStr = SecretStr("")

    storage_backend: StorageBackend = StorageBackend.FILESYSTEM
    storage_dir: Path = Path("var/storage")
    anchor_dir: Path = Path("var/anchors")
    s3_endpoint_url: str = ""
    s3_bucket: str = "handel-media"
    s3_access_key: SecretStr = SecretStr("")
    s3_secret_key: SecretStr = SecretStr("")

    payments_mode: PaymentsMode = PaymentsMode.DIRECT
    payments_partner_name: str = ""
    payments_partner_api_key: SecretStr = SecretStr("")
    payments_partner_webhook_secret: SecretStr = SecretStr("")

    llm_provider_understanding: Provider = Provider.FIXTURE
    llm_provider_extraction: Provider = Provider.FIXTURE
    llm_provider_planning: Provider = Provider.FIXTURE
    llm_provider_writing: Provider = Provider.FIXTURE
    llm_provider_calls: Provider = Provider.FIXTURE
    llm_self_hosted_base_url: str = ""
    llm_self_hosted_model: str = ""
    anthropic_api_key: SecretStr = SecretStr("")

    speech_provider_stt: Provider = Provider.FIXTURE
    speech_provider_tts: Provider = Provider.FIXTURE
    speech_self_hosted_base_url: str = ""
    sarvam_api_key: SecretStr = SecretStr("")

    telegram_bot_token: SecretStr = SecretStr("")
    telegram_webhook_secret: SecretStr = SecretStr("")
    whatsapp_enabled: bool = False
    whatsapp_access_token: SecretStr = SecretStr("")

    otp_provider: OtpProvider = OtpProvider.MEMORY
    sms_gateway_api_key: SecretStr = SecretStr("")
    email_relay_url: str = ""

    calls_enabled: bool = False
    vobiz_auth_id: SecretStr = SecretStr("")
    vobiz_auth_token: SecretStr = SecretStr("")
    vobiz_number: str = ""
    public_base_url: str = ""

    @field_validator("flags_file", mode="before")
    @classmethod
    def _blank_path_is_none(cls, value: object) -> object:
        return None if isinstance(value, str) and not value.strip() else value

    def llm_provider(self, family: LLMFamily) -> Provider:
        provider: Provider = getattr(self, f"llm_provider_{family.value}")
        return provider

    def speech_provider(self, family: SpeechFamily) -> Provider:
        provider: Provider = getattr(self, f"speech_provider_{family.value}")
        return provider

    def missing_settings(self) -> list[str]:
        """Every setting an enabled feature needs but doesn't have, as ``HANDEL_`` names."""
        need: list[str] = []

        def require(*names: str) -> None:
            for name in names:
                if _empty(getattr(self, name)):
                    need.append(f"HANDEL_{name.upper()}")

        live = self.model_mode is not ModelMode.REPLAY
        llm = {self.llm_provider(f) for f in LLMFamily}
        speech = {self.speech_provider(f) for f in SpeechFamily}
        if live and Provider.HOSTED in llm:
            require("anthropic_api_key")
        if live and Provider.SELF_HOSTED in llm:
            require("llm_self_hosted_base_url", "llm_self_hosted_model")
        if live and Provider.HOSTED in speech:
            require("sarvam_api_key")
        if live and Provider.SELF_HOSTED in speech:
            require("speech_self_hosted_base_url")
        if self.storage_backend is StorageBackend.S3:
            require("s3_endpoint_url", "s3_bucket", "s3_access_key", "s3_secret_key")
        if self.payments_mode is PaymentsMode.PARTNER:
            require(
                "payments_partner_name",
                "payments_partner_api_key",
                "payments_partner_webhook_secret",
            )
        if self.whatsapp_enabled:
            require("whatsapp_access_token")
        if self.otp_provider is OtpProvider.GATEWAY:
            require("sms_gateway_api_key")
        if self.otp_provider is OtpProvider.TELEGRAM:
            require("telegram_bot_token")
        if self.calls_enabled:
            require("vobiz_auth_id", "vobiz_auth_token", "vobiz_number", "public_base_url")
        if self.env is Environment.PRODUCTION:
            require("phone_encryption_key", "phone_hash_key")
        return need

    def production_problems(self) -> list[str]:
        if self.env is not Environment.PRODUCTION:
            return []
        problems = []
        if self.model_mode is not ModelMode.LIVE:
            problems.append("HANDEL_MODEL_MODE must be live in production (no fixtures)")
        fixture_families = [
            f"llm:{f.value}" for f in LLMFamily if self.llm_provider(f) is Provider.FIXTURE
        ]
        fixture_families += [
            f"speech:{f.value}" for f in SpeechFamily if self.speech_provider(f) is Provider.FIXTURE
        ]
        if fixture_families:
            problems.append(f"fixture providers are not allowed in production: {fixture_families}")
        if self.storage_backend is StorageBackend.MEMORY:
            problems.append("HANDEL_STORAGE_BACKEND=memory loses data; not allowed in production")
        if self.payments_mode is PaymentsMode.SIMULATOR:
            problems.append("the escrow simulator is not allowed in production")
        if self.otp_provider is OtpProvider.MEMORY:
            problems.append("HANDEL_OTP_PROVIDER=memory is not allowed in production")
        return problems

    @model_validator(mode="after")
    def _fail_fast(self) -> Settings:
        missing = self.missing_settings()
        problems = self.production_problems()
        if missing or problems:
            lines = []
            if missing:
                lines.append("missing settings for enabled features: " + ", ".join(missing))
            lines += problems
            raise ConfigError("; ".join(lines))
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
