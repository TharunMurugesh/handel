"""Handel's own audit anchors: signed, write-once files, optionally replicated (SEC-09, ADR-010).

Each anchor is written with exclusive create (``open(..., "x")``), so an existing anchor is
never replaced. Put the primary directory on storage the database host can't rewrite
(an object-locked bucket mount or a second machine), and set a replica directory on
another disk or host. Each record is signed with HMAC-SHA256 under the anchor key, so a
copy exported anywhere can be checked without trusting the database.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from pathlib import Path

from handel.ports.anchor import AnchorExistsError, AnchorRecord


def _body(record: AnchorRecord) -> bytes:
    data = {
        "seq": record.seq,
        "last_event_id": record.last_event_id,
        "head_hash": record.head_hash,
        "anchored_at": record.anchored_at.isoformat(),
    }
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()


def sign(record: AnchorRecord, key: bytes) -> AnchorRecord:
    signature = hmac.new(key, _body(record), hashlib.sha256).hexdigest()
    return record.model_copy(update={"signature": signature})


def signature_ok(record: AnchorRecord, key: bytes) -> bool:
    expected = hmac.new(key, _body(record), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, record.signature)


class FileAnchor:
    def __init__(self, primary: Path, key: bytes, replica: Path | None = None) -> None:
        if not key:
            raise ValueError("audit anchors need a signing key (HANDEL_ANCHOR_SIGNING_KEY)")
        self.primary = primary
        self.replica = replica
        self.key = key

    @staticmethod
    def _name(seq: int) -> str:
        return f"anchor-{seq:012d}.json"

    def _write(self, directory: Path, record: AnchorRecord) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        try:
            with (directory / self._name(record.seq)).open("x", encoding="utf-8") as fh:
                fh.write(record.model_dump_json())
        except FileExistsError:
            raise AnchorExistsError(f"anchor {record.seq} already written in {directory}") from None

    async def put(self, record: AnchorRecord) -> AnchorRecord:
        signed = sign(record, self.key)
        self._write(self.primary, signed)
        if self.replica is not None:
            self._write(self.replica, signed)
        return signed

    async def list(self) -> list[AnchorRecord]:
        if not self.primary.exists():
            return []
        return [
            AnchorRecord.model_validate_json(p.read_text(encoding="utf-8"))
            for p in sorted(self.primary.glob("anchor-*.json"))
        ]


@dataclass(frozen=True, slots=True)
class AnchorCheck:
    ok: bool
    checked: int
    problems: tuple[str, ...]


def verify(records: list[AnchorRecord], chain_hash_at: dict[int, str], key: bytes) -> AnchorCheck:
    """Compare anchors with the audit chain: ``chain_hash_at[event_id]`` is the stored hash.

    Fails if an anchor's signature is wrong, if an anchored event is missing, or if the
    chain's hash at an anchored event differs from the anchored head (the chain was
    rewritten and re-hashed, AT-33).
    """
    problems = []
    for record in records:
        if not signature_ok(record, key):
            problems.append(f"anchor {record.seq}: bad signature")
            continue
        current = chain_hash_at.get(record.last_event_id)
        if current is None:
            problems.append(f"anchor {record.seq}: event {record.last_event_id} is missing")
        elif current != record.head_hash:
            problems.append(f"anchor {record.seq}: chain differs at event {record.last_event_id}")
    return AnchorCheck(not problems, len(records), tuple(problems))
