"""Fail if any installed Python distribution has a licence outside the policy (docs/licenses.md).

Run inside the environment synced from the lock file (``uv sync --frozen``), so the
installed set is exactly the locked set. Usage: ``uv run python tools/check_licenses.py``.

Allowed in the codebase: MIT, BSD, Apache-2.0, ISC, PSF, MPL-2.0, Unlicense, 0BSD, and LGPL
(dynamically linked). GPL and AGPL are never allowed as Python imports. A licence the
checker can't read is a failure until someone reviews it and adds it to ``REVIEWED``.
"""

from __future__ import annotations

import importlib.metadata as md
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass

ALLOWED = {
    "MIT",
    "BSD-2-CLAUSE",
    "BSD-3-CLAUSE",
    "APACHE-2.0",
    "ISC",
    "PSF-2.0",
    "MPL-2.0",
    "UNLICENSE",
    "0BSD",
    "LGPL",
}

ALIASES = {
    "MIT LICENSE": "MIT",
    "BSD": "BSD-3-CLAUSE",
    "BSD LICENSE": "BSD-3-CLAUSE",
    "BSD 2-CLAUSE LICENSE": "BSD-2-CLAUSE",
    "BSD 3-CLAUSE LICENSE": "BSD-3-CLAUSE",
    "APACHE 2.0": "APACHE-2.0",
    "APACHE LICENSE 2.0": "APACHE-2.0",
    "APACHE SOFTWARE LICENSE": "APACHE-2.0",
    "APACHE LICENSE": "APACHE-2.0",
    "PSFL": "PSF-2.0",
    "PYTHON SOFTWARE FOUNDATION LICENSE": "PSF-2.0",
    "MOZILLA PUBLIC LICENSE 2.0 (MPL 2.0)": "MPL-2.0",
    "ISC LICENSE (ISCL)": "ISC",
}

FORBIDDEN_MARKERS = ("AGPL", "GPL-2", "GPL-3", "GNU GENERAL PUBLIC", "AFFERO", "SSPL", "BUSL")

REVIEWED: dict[str, str] = {"handel": "Handel's own code (proprietary)"}


@dataclass(frozen=True)
class Verdict:
    name: str
    version: str
    licences: tuple[str, ...]
    ok: bool
    reason: str


def normalise(raw: str) -> str:
    text = " ".join(raw.split()).upper()
    if text.startswith("APACHE LICENSE VERSION 2.0") or text.startswith("APACHE LICENSE 2"):
        return "APACHE-2.0"
    if "LESSER GENERAL PUBLIC" in text or text.startswith("LGPL"):
        return "LGPL"
    return ALIASES.get(text, text)


def split_expression(expr: str) -> list[str]:
    parts = re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", expr)
    return [p.strip() for p in parts if p.strip()]


def licences_of(
    expression: str | None, licence: str | None, classifiers: Iterable[str]
) -> tuple[str, ...]:
    if expression:
        return tuple(normalise(p) for p in split_expression(expression))
    if licence and licence.strip() and len(licence) < 80:
        return (normalise(licence),)
    found = [normalise(c.split(" :: ")[-1]) for c in classifiers if c.startswith("License ::")]
    return tuple(dict.fromkeys(found))


def judge(name: str, version: str, licences: tuple[str, ...], any_of: bool) -> Verdict:
    if name in REVIEWED:
        return Verdict(name, version, licences, True, REVIEWED[name])
    if not licences:
        return Verdict(name, version, licences, False, "no licence metadata: review by hand")
    bad = [lic for lic in licences if any(m in lic for m in FORBIDDEN_MARKERS)]
    good = [lic for lic in licences if lic in ALLOWED]
    if any_of and good:
        return Verdict(name, version, licences, True, "allowed (one option of a choice)")
    if bad:
        return Verdict(name, version, licences, False, f"forbidden licence: {bad}")
    unknown = [lic for lic in licences if lic not in ALLOWED]
    if unknown:
        return Verdict(name, version, licences, False, f"not on the allow-list: {unknown}")
    return Verdict(name, version, licences, True, "allowed")


def check(dists: Iterable[md.Distribution]) -> list[Verdict]:
    verdicts = []
    for dist in dists:
        meta = dist.metadata
        expression = meta.get("License-Expression")
        lics = licences_of(expression, meta.get("License"), meta.get_all("Classifier") or [])
        any_of = bool(expression) and " OR " in expression.upper() and " AND " not in expression
        verdicts.append(judge(meta["Name"], dist.version, lics, any_of))
    return sorted(verdicts, key=lambda v: v.name.lower())


def main() -> int:
    verdicts = check(md.distributions())
    failures = [v for v in verdicts if not v.ok]
    for v in failures:
        print(f"LICENCE FAIL {v.name} {v.version}: {v.reason} {v.licences}", file=sys.stderr)
    print(f"licence check: {len(verdicts)} distributions, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
