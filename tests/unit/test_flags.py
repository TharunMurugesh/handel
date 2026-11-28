"""Feature flags: settings set the ceiling; flag files narrow per environment and cluster."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from handel.config import Environment, Provider, Settings
from handel.flags import Flag, FlagFileError, Flags
from handel.ports.payments import PaymentsMode


def make(**kw: Any) -> Settings:
    return Settings(_env_file=None, **kw)  # type: ignore[call-arg]


CALLS_ON = {
    "calls_enabled": True,
    "vobiz_auth_id": "a",
    "vobiz_auth_token": "t",
    "vobiz_number": "+910000000000",
    "public_base_url": "https://example.invalid",
}


def test_everything_off_by_default() -> None:
    flags = Flags.from_settings(make())
    assert not any(flags.enabled(f) for f in Flag)


def test_a_flag_file_cannot_enable_an_unconfigured_feature() -> None:
    flags = Flags.from_settings(make(), {"local": {"calls": True}})
    assert not flags.enabled(Flag.CALLS)


def test_master_values_follow_settings() -> None:
    s = make(
        payments_mode=PaymentsMode.SIMULATOR,
        llm_provider_understanding=Provider.SELF_HOSTED,
        speech_provider_stt=Provider.HOSTED,
        **CALLS_ON,
    )
    flags = Flags.from_settings(s)
    assert flags.enabled(Flag.CALLS)
    assert flags.enabled(Flag.SELF_HOSTED_LLM)
    assert flags.enabled(Flag.HOSTED_SPEECH)
    assert not flags.enabled(Flag.ESCROW_PARTNER)
    assert not flags.enabled(Flag.HOSTED_LLM)


def test_environment_then_cluster_overrides() -> None:
    s = make(env=Environment.STAGING, **CALLS_ON)
    data = {
        "staging": {"calls": False, "clusters": {"pilot": {"calls": True}}},
        "local": {"calls": True},
    }
    flags = Flags.from_settings(s, data)
    assert not flags.enabled(Flag.CALLS)
    assert not flags.enabled(Flag.CALLS, cluster="other")
    assert flags.enabled(Flag.CALLS, cluster="pilot")


def test_flags_file_is_read_from_settings(tmp_path: Path) -> None:
    path = tmp_path / "flags.toml"
    path.write_text("[local.clusters.pilot]\ncalls = false\n")
    flags = Flags.from_settings(make(flags_file=path, **CALLS_ON))
    assert flags.enabled(Flag.CALLS)
    assert not flags.enabled(Flag.CALLS, cluster="pilot")


def test_bad_flag_files_are_rejected() -> None:
    with pytest.raises(FlagFileError, match="unknown flag"):
        Flags.from_settings(make(), {"local": {"teleport": True}})
    with pytest.raises(FlagFileError, match="true or false"):
        Flags.from_settings(make(), {"local": {"clusters": {"x": {"calls": "yes"}}}})
