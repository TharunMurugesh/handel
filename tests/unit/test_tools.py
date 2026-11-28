"""The CI guards themselves work: the licence check and the secret scan catch planted problems."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

TOOLS = Path(__file__).resolve().parents[2] / "tools"


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, TOOLS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


lic = load("check_licenses")
sec = load("scan_secrets")


def verdict(
    expr: str | None, licence: str | None = None, classifiers: tuple[str, ...] = ()
) -> bool:
    lics = lic.licences_of(expr, licence, classifiers)
    any_of = bool(expr) and " OR " in expr.upper() and " AND " not in expr
    return bool(lic.judge("pkg", "1", lics, any_of).ok)


def test_permissive_licences_pass() -> None:
    assert verdict("MIT")
    assert verdict("MIT AND PSF-2.0")
    assert verdict("Apache-2.0 OR BSD-2-Clause")
    assert verdict(None, "Apache License\n   Version 2.0, January 2004")
    assert verdict(None, None, ("License :: OSI Approved :: BSD License",))
    assert verdict(None, "GNU Lesser General Public License v3")


def test_copyleft_and_unknown_licences_fail() -> None:
    assert not verdict("AGPL-3.0-only")
    assert not verdict("GPL-3.0-or-later")
    assert not verdict("MIT AND GPL-2.0-only")
    assert not verdict(
        None, None, ("License :: OSI Approved :: GNU Affero General Public License v3",)
    )
    assert not verdict("Proprietary-Vendor-EULA")
    assert not verdict(None)


def test_a_choice_with_one_allowed_option_passes() -> None:
    assert verdict("GPL-2.0-only OR MIT")


def test_handel_itself_is_reviewed() -> None:
    assert lic.judge("handel", "0", (), False).ok


def test_installed_environment_passes() -> None:
    import importlib.metadata as md

    failures = [v for v in lic.check(md.distributions()) if not v.ok]
    assert failures == []


def test_secret_scan_catches_real_looking_secrets() -> None:
    planted = "\n".join(
        [
            "HANDEL_ANTHROPIC_API_KEY=" + "sk-" + "ant-api03-AbCdEfGhIjKlMnOpQrStUvWx",
            "token = 1234567890:" + "AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw",
            "-----BEGIN RSA " + "PRIVATE KEY-----",
            "db_pass" + 'word = "S3cr3tValueThatIsLong"',
        ]
    )
    found = sec.findings_in("planted.env", planted)
    assert {line.split(":")[1] for line in found} == {"1", "2", "3", "4"}


def test_secret_scan_ignores_placeholders() -> None:
    text = "\n".join(
        [
            'PHONE_ENC_KEY = "test-encryption-key-0123456789"',
            "HANDEL_S3_SECRET_KEY=handel-local-only",
            "HANDEL_ANTHROPIC_API_KEY=",
            'api_key = "<your key here>"',
        ]
    )
    assert sec.findings_in("ok.py", text) == []


def test_secret_scan_of_the_repository_is_clean() -> None:
    assert sec.main() == 0


docs = load("check_docs")


def test_docs_checker_finds_broken_links(tmp_path: Path) -> None:
    page = tmp_path / "a.md"
    page.write_text("[ok](a.md) [web](https://example.invalid) [bad](missing.md#x)\n")
    original = docs.ROOT
    docs.ROOT = tmp_path
    try:
        assert docs.broken_links([page]) == ["a.md: broken link missing.md"]
    finally:
        docs.ROOT = original


def test_docs_checker_finds_undefined_ids() -> None:
    text = "| FR-BUY-01 | defined |\n### RULE-LG1 heading\n- **AT-34** item\n"
    defined = docs.ID.findall(text)
    found: set[str] = set()
    for line in text.splitlines():
        m = docs.DEFINITION.match(line)
        if m:
            found.add(m.group("id"))
    assert {"FR-BUY-01", "RULE-LG1", "AT-34"} <= found <= set(defined)
    missing = "SEC-" + "99"
    cited = {"FR-BUY-01": {"x"}, missing: {"y"}, "HC-01": {"z"}, "T-3": {"w"}}
    assert docs.undefined(found, cited) == [f"{missing} cited in ['y'] but defined nowhere"]


def test_docs_checker_compares_requirement_counts() -> None:
    text = "\n".join(
        [
            "| BIZ-01 | a | b | Must | Ph0 |",
            "| BIZ-02 | a | b | Should | Ph1 |",
            "## 18. Summary",
            "| BIZ | 1 | 1 | 0 |",
            "| **Total** | **2** | **1** | **0** |",
        ]
    )
    assert docs.count_problems(text) == [
        "§18 total: table says ['2', '1', '0'], rows say [1, 1, 0]"
    ]


def test_docs_of_this_repository_are_consistent() -> None:
    assert docs.main() == 0
