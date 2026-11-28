"""Object storage on the local filesystem (development, and single-VM pilots with backups).

Keys are random UUIDs; objects are written atomically (temporary file, then rename) under
``<root>/<k[:2]>/<key>`` with a JSON sidecar holding the SHA-256 and MIME type.
"""

from __future__ import annotations

import hashlib
import json
import os
import uuid
from pathlib import Path

from handel.ports.storage import ObjectNotFoundError, StoredObject


class FileStorage:
    def __init__(self, root: Path) -> None:
        self.root = root

    def _path(self, key: str) -> Path:
        try:
            uuid.UUID(key)
        except ValueError:
            raise ObjectNotFoundError(key) from None
        return self.root / key[:2] / key

    async def put(self, data: bytes, mime: str) -> StoredObject:
        meta = StoredObject(
            key=str(uuid.uuid4()),
            sha256=hashlib.sha256(data).hexdigest(),
            mime=mime,
            size=len(data),
        )
        path = self._path(meta.key)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, path)
        path.with_suffix(".json").write_text(meta.model_dump_json(), encoding="utf-8")
        return meta

    async def get(self, key: str) -> bytes:
        path = self._path(key)
        if not path.exists():
            raise ObjectNotFoundError(key)
        return path.read_bytes()

    def meta(self, key: str) -> StoredObject:
        sidecar = self._path(key).with_suffix(".json")
        if not sidecar.exists():
            raise ObjectNotFoundError(key)
        return StoredObject.model_validate(json.loads(sidecar.read_text(encoding="utf-8")))

    async def delete(self, key: str) -> None:
        path = self._path(key)
        path.unlink(missing_ok=True)
        path.with_suffix(".json").unlink(missing_ok=True)
