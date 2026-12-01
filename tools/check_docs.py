"""Cross-reference check for the design documents. Usage: ``uv run python tools/check_docs.py``.

Fails when:

1. a relative link in ``README.md`` or ``docs/*.md`` points at a file that doesn't exist;
2. an ID (FR-BUY-03, RULE-LG2, AT-34, MSG-30, …) is cited in the docs or in the code
   but defined nowhere in the docs;
3. the requirement counts in ``01-requirements.md`` §18 don't match the requirement rows.

An ID is *defined* where it starts a table row, a heading or a bold list item. Retired
and intentionally undefined IDs are listed in ``ALLOWED_UNDEFINED`` with the reason.
"""

from __future__ import annotations

import collections
import re
import sys
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ID = re.compile(
    r"\b("
    r"FR-[A-Z]+-\d{2}|RULE-[A-Z]+\d+|BIZ-\d{2}|ST-\d{2}|AG-\d{2}|BD-\d{2}|NF-\d{2}|NFS-\d{2}"
    r"|DT-\d{2}|SEC-\d{2}|LEG-\d{2}|EVD-\d{2}|KPI-\d{2}|OQ-\d{2}|REL-\d{2}|ADR-\d{3}"
    r"|AT-\d{2}|MSG-\d{2}R?|AI-\d{2}|M-\d{2}|D-\d{2}|P-\d{2}|Q-\d{2}|A-\d{1,2}|V-\d{2}"
    r"|B-\d{3}|RO-\d{2}|RO-R\d|T-\d|H\d|W\d\.\d{1,2}"
    r")\b"
)
DEFINITION = re.compile(r"^\s*(?:\|\s*|#+\s+|[-*]\s+)\**`?(?P<id>[A-Z][A-Z0-9.-]*\d[A-Z]?)`?\**")

ALLOWED_UNDEFINED = {
    **{f"T-{n}": "test datasets: defined by RO-05 (open)" for n in range(1, 10)},
    "RULE-X9": "deliberately unknown rule in tests/unit/domain/test_landed_cost.py",
    "REL-07": "retired: phone calls removed (RO-01 / RO-R5)",
    "RO-01": "resolved and moved to review-open-items.md §4 (RO-R5)",
}
RETIRED_PREFIXES = ("HC-", "EV-T", "EV-E", "FD-")


def doc_files() -> list[Path]:
    return [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]


def code_files() -> list[Path]:
    return [
        p
        for base in ("handel", "tests", "migrations", "tools")
        for p in (ROOT / base).rglob("*.py")
    ]


def broken_links(files: Iterable[Path]) -> list[str]:
    out = []
    for path in files:
        for match in re.finditer(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", path.read_text(encoding="utf-8")):
            target = match.group(1)
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (path.parent / target).resolve().exists():
                out.append(f"{path.relative_to(ROOT)}: broken link {target}")
    return out


def defined_ids(files: Iterable[Path]) -> set[str]:
    found: set[str] = set()
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            m = DEFINITION.match(line)
            if m:
                found.add(m.group("id").rstrip(".:"))
            if line.lstrip().startswith("|"):
                found |= set(ID.findall(line.split("|")[1]))
    return found


def cited_ids(files: Iterable[Path]) -> dict[str, set[str]]:
    cited: dict[str, set[str]] = collections.defaultdict(set)
    for path in files:
        text = path.read_text(encoding="utf-8")
        for i in set(ID.findall(text)):
            cited[i].add(str(path.relative_to(ROOT)))
    return cited


def undefined(defined: set[str], cited: dict[str, set[str]]) -> list[str]:
    out = []
    for i in sorted(cited):
        if i in defined or i in ALLOWED_UNDEFINED or i.startswith(RETIRED_PREFIXES):
            continue
        out.append(f"{i} cited in {sorted(cited[i])[:3]} but defined nowhere")
    return out


def requirement_rows(text: str) -> list[tuple[str, str]]:
    rows = []
    for line in text.splitlines():
        m = re.match(r"\|\s*([A-Z]+(?:-[A-Z]+)?-\d+)\s*\|", line)
        if not m or m.group(1).startswith(("ST-", "P-", "OQ-", "KPI-", "REL-")):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        prio = next((c for c in cells if c in ("Must", "Should", "Could")), None)
        if m.group(1).startswith("AG-"):
            prio = "Must"
        if prio:
            rows.append((m.group(1), prio))
    return rows


def count_problems(text: str) -> list[str]:
    rows = requirement_rows(text)
    counts = collections.Counter((re.sub(r"-\d+$", "", i), p) for i, p in rows)
    summary = text[text.index("## 18. Summary") :]
    out = []
    for line in summary.splitlines():
        m = re.match(r"\|\s*([A-Z][A-Z-]*)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", line)
        if m:
            group, *nums = m.groups()
            actual = [counts[group, p] for p in ("Must", "Should", "Could")]
            if [int(n) for n in nums] != actual:
                out.append(f"§18 {group}: table says {nums}, rows say {actual}")
        t = re.match(
            r"\|\s*\*\*Total\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)\*\*\s*\|\s*\*\*(\d+)\*\*",
            line,
        )
        if t:
            actual = [
                sum(v for (_, p), v in counts.items() if p == q)
                for q in ("Must", "Should", "Could")
            ]
            if [int(n) for n in t.groups()] != actual:
                out.append(f"§18 total: table says {list(t.groups())}, rows say {actual}")
    return out


def main() -> int:
    docs = doc_files()
    defined = defined_ids(docs)
    cited = cited_ids([*docs, *code_files()])
    problems = broken_links(docs) + undefined(defined, cited)
    problems += count_problems((ROOT / "docs" / "01-requirements.md").read_text(encoding="utf-8"))
    for p in problems:
        print(p, file=sys.stderr)
    print(f"docs check: {len(docs)} documents, {len(cited)} IDs cited, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
