"""In-house feature flags, per environment and per cluster (architecture §12.4).

A flag's master value comes from settings: a feature whose relaxation is not configured
can never be switched on by a flag. A flags file (TOML, ``HANDEL_FLAGS_FILE``) can then
narrow it per environment and per cluster::

    [staging]
    calls = false

    [production.clusters.coimbatore]
    calls = true

Lookup order: cluster override, then environment override, then the master value.
"""

from __future__ import annotations

import tomllib
from enum import StrEnum
from pathlib import Path
from typing import Any

from handel.config import LLMFamily, Provider, Settings, SpeechFamily
from handel.ports.payments import PaymentsMode


class Flag(StrEnum):
    CALLS = "calls"
    WHATSAPP = "whatsapp"
    ESCROW_PARTNER = "escrow_partner"
    SELF_HOSTED_LLM = "self_hosted_llm"
    SELF_HOSTED_SPEECH = "self_hosted_speech"
    HOSTED_LLM = "hosted_llm"
    HOSTED_SPEECH = "hosted_speech"


class FlagFileError(ValueError):
    pass


def _masters(settings: Settings) -> dict[Flag, bool]:
    llm = {settings.llm_provider(f) for f in LLMFamily}
    speech = {settings.speech_provider(f) for f in SpeechFamily}
    return {
        Flag.CALLS: settings.calls_enabled,
        Flag.WHATSAPP: settings.whatsapp_enabled,
        Flag.ESCROW_PARTNER: settings.payments_mode is PaymentsMode.PARTNER,
        Flag.SELF_HOSTED_LLM: Provider.SELF_HOSTED in llm,
        Flag.SELF_HOSTED_SPEECH: Provider.SELF_HOSTED in speech,
        Flag.HOSTED_LLM: Provider.HOSTED in llm,
        Flag.HOSTED_SPEECH: Provider.HOSTED in speech,
    }


def _bools(table: dict[str, Any], where: str) -> dict[Flag, bool]:
    out: dict[Flag, bool] = {}
    for key, value in table.items():
        if key == "clusters":
            continue
        try:
            flag = Flag(key)
        except ValueError:
            raise FlagFileError(f"unknown flag {key!r} in {where}") from None
        if not isinstance(value, bool):
            raise FlagFileError(f"flag {key!r} in {where} must be true or false")
        out[flag] = value
    return out


class Flags:
    def __init__(
        self,
        masters: dict[Flag, bool],
        env_overrides: dict[Flag, bool] | None = None,
        cluster_overrides: dict[str, dict[Flag, bool]] | None = None,
    ) -> None:
        self._masters = masters
        self._env = env_overrides or {}
        self._clusters = cluster_overrides or {}

    @classmethod
    def from_settings(cls, settings: Settings, data: dict[str, Any] | None = None) -> Flags:
        if data is None and settings.flags_file is not None:
            data = load_file(settings.flags_file)
        table = (data or {}).get(settings.env.value, {})
        clusters = {
            name: _bools(values, f"{settings.env.value}.clusters.{name}")
            for name, values in table.get("clusters", {}).items()
        }
        return cls(_masters(settings), _bools(table, settings.env.value), clusters)

    def enabled(self, flag: Flag, cluster: str | None = None) -> bool:
        if not self._masters.get(flag, False):
            return False
        if cluster is not None and flag in self._clusters.get(cluster, {}):
            return self._clusters[cluster][flag]
        return self._env.get(flag, True)


def load_file(path: Path) -> dict[str, Any]:
    with path.open("rb") as fh:
        return tomllib.load(fh)
