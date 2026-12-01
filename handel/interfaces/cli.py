"""Operator commands. Usage: ``python -m handel.interfaces.cli audit-verify``."""

from __future__ import annotations

import argparse
import asyncio
import sys

from pydantic import ValidationError

from handel.adapters.postgres import audit
from handel.adapters.postgres.db import make_engine
from handel.config import Settings, get_settings


def _check_config() -> int:
    try:
        settings = Settings()
    except ValidationError as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 1
    print(
        f"config OK: env={settings.env.value} "
        f"model_mode={settings.model_mode.value} "
        f"payments={settings.payments_mode.value}"
    )
    return 0


async def _audit_verify() -> int:
    engine = make_engine(get_settings().database_url)
    try:
        async with engine.connect() as conn:
            result = await audit.verify(conn)
    finally:
        await engine.dispose()
    if result.ok:
        print(f"audit chain OK: {result.checked} events verified")
        return 0
    print(f"audit chain BROKEN at event {result.first_bad_id}: {result.reason}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="handel")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("audit-verify", help="check the audit log's hash chain for tampering")
    sub.add_parser("check-config", help="validate settings and list any missing configuration")
    args = parser.parse_args(argv)
    if args.command == "audit-verify":
        return asyncio.run(_audit_verify())
    if args.command == "check-config":
        return _check_config()
    return 2  # pragma: no cover


if __name__ == "__main__":
    sys.exit(main())
