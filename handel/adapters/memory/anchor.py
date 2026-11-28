"""In-memory write-once anchor store."""

from __future__ import annotations

from handel.ports.anchor import AnchorExistsError, AnchorRecord


class InMemoryAnchor:
    def __init__(self) -> None:
        self._records: dict[int, AnchorRecord] = {}

    async def put(self, record: AnchorRecord) -> AnchorRecord:
        if record.seq in self._records:
            raise AnchorExistsError(f"anchor {record.seq} already written")
        self._records[record.seq] = record
        return record

    async def list(self) -> list[AnchorRecord]:
        return [self._records[k] for k in sorted(self._records)]
