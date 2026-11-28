"""Fail if a tracked file looks like it contains a real secret.

Usage: ``uv run python tools/scan_secrets.py`` (scans ``git ls-files``). It is a first line
of defence, not a replacement for rotating a leaked key. Values that are obviously
placeholders (containing ``test``, ``example``, ``local-only``, ``sample``, ``fake``,
``changeme`` or ``xxx``) are ignored.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

PATTERNS: dict[str, re.Pattern[str]] = {
    "private key": re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"),
    "anthropic key": re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"),
    "aws access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "telegram bot token": re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_-]{30,}\b"),
    "github token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    "assigned secret": re.compile(
        r"(?i)(?:api[_-]?key|secret|token|password|passwd)[A-Za-z_]*\s*[:=]\s*['\"]?([^'\"\s#]{16,})"
    ),
}

PLACEHOLDER = re.compile(r"(?i)test|example|local-only|sample|fake|changeme|xxx|placeholder|<|\{")
SKIP_SUFFIXES = {".lock", ".png", ".jpg", ".jpeg", ".pdf", ".ogg", ".mp3", ".wav"}


def findings_in(path: str, text: str) -> list[str]:
    found = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, pattern in PATTERNS.items():
            match = pattern.search(line)
            if match is None:
                continue
            value = match.group(match.lastindex or 0)
            if PLACEHOLDER.search(value):
                continue
            found.append(f"{path}:{lineno}: possible {name}")
    return found


def scan(paths: Iterable[str], root: Path) -> list[str]:
    found = []
    for rel in paths:
        path = root / rel
        if path.suffix in SKIP_SUFFIXES or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        found += findings_in(rel, text)
    return found


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    git = shutil.which("git")
    if git is None:
        print("secret scan needs git on PATH", file=sys.stderr)
        return 2
    files = subprocess.run(
        [git, "ls-files"], cwd=root, check=True, capture_output=True, text=True
    ).stdout.split()
    found = scan(files, root)
    for line in found:
        print(line, file=sys.stderr)
    print(f"secret scan: {len(files)} files, {len(found)} findings")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
