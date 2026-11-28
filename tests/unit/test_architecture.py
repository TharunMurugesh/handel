"""Architecture §3: ``domain/`` imports only the standard library, Pydantic and itself.

import-linter (``lint-imports``) enforces the layer order. This test is the allow-list
companion: it fails for *any* third-party import in the domain, including ones nobody
thought to forbid.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import handel

DOMAIN = Path(handel.__file__).parent / "domain"
ALLOWED_ROOTS = set(sys.stdlib_module_names) | {"pydantic", "handel", "__future__"}


def _imported_roots(path: Path) -> set[tuple[str, int]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: set[tuple[str, int]] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found |= {(a.name.split(".")[0], node.lineno) for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            found.add((node.module.split(".")[0], node.lineno))
    return found


def _violations(root: Path) -> list[str]:
    bad = []
    for path in sorted(root.rglob("*.py")):
        for name, line in _imported_roots(path):
            if name not in ALLOWED_ROOTS:
                bad.append(f"{path}:{line} imports {name}")
    return bad


def test_domain_imports_only_stdlib_and_pydantic() -> None:
    assert _violations(DOMAIN) == []


def test_domain_must_not_import_outer_handel_layers() -> None:
    outer = ("handel.application", "handel.ports", "handel.adapters", "handel.interfaces")
    bad = []
    for path in DOMAIN.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith(outer):
                bad.append(f"{path}:{node.lineno} imports {node.module}")
    assert bad == []


def test_checker_catches_a_violation(tmp_path: Path) -> None:
    """The check itself works: a planted SQLAlchemy import is reported."""
    (tmp_path / "bad.py").write_text("from sqlalchemy import select\nimport decimal\n")
    assert _violations(tmp_path) == [f"{tmp_path / 'bad.py'}:1 imports sqlalchemy"]


HANDEL = Path(handel.__file__).parent

VENDOR_SDKS: dict[str, str] = {
    "anthropic": "adapters/llm_claude",
    "openai": "adapters/llm_self_hosted",
    "sarvamai": "adapters/sarvam",
    "aiogram": "adapters/telegram",
    "telegram": "adapters/telegram",
    "boto3": "adapters/s3",
    "botocore": "adapters/s3",
    "aioboto3": "adapters/s3",
    "minio": "adapters/s3",
    "razorpay": "adapters/payments_partner",
    "cashfree_pg": "adapters/payments_partner",
    "stripe": "adapters/payments_partner",
    "twilio": "adapters/notify_gateway",
    "vobiz": "adapters/vobiz",
}
HTTP_CLIENTS = {"httpx", "httpx2", "aiohttp", "requests", "urllib3", "websockets"}


def _vendor_violations(root: Path) -> list[str]:
    bad = []
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root).as_posix()
        for name, line in sorted(_imported_roots(path), key=lambda item: item[1]):
            home = VENDOR_SDKS.get(name)
            if home is not None and not rel.startswith(home + "/"):
                bad.append(f"{rel}:{line} imports {name} outside {home}/")
            if name in HTTP_CLIENTS and not rel.startswith("adapters/"):
                bad.append(f"{rel}:{line} imports HTTP client {name} outside adapters/")
    return bad


def test_vendor_sdks_are_imported_only_inside_their_own_adapter() -> None:
    assert _vendor_violations(HANDEL) == []


def test_vendor_checker_catches_a_violation(tmp_path: Path) -> None:
    (tmp_path / "application").mkdir()
    (tmp_path / "application" / "x.py").write_text("import anthropic\nimport httpx\n")
    (tmp_path / "adapters" / "llm_claude").mkdir(parents=True)
    (tmp_path / "adapters" / "llm_claude" / "ok.py").write_text("import anthropic\nimport httpx\n")
    assert _vendor_violations(tmp_path) == [
        "application/x.py:1 imports anthropic outside adapters/llm_claude/",
        "application/x.py:2 imports HTTP client httpx outside adapters/",
    ]


def test_application_never_imports_adapters_or_interfaces() -> None:
    bad = []
    for path in (HANDEL / "application").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.ImportFrom)
                and node.module
                and node.module.startswith(("handel.adapters", "handel.interfaces"))
            ):
                bad.append(f"{path}:{node.lineno} imports {node.module}")
    assert bad == []
