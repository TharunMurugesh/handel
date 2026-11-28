"""Scripted OCR for tests: results keyed by the image's SHA-256."""

from __future__ import annotations

import hashlib

from handel.ports.ocr import OcrResult


class ScriptedOcr:
    def __init__(self) -> None:
        self.results: dict[str, OcrResult] = {}

    def add(self, image: bytes, result: OcrResult) -> None:
        self.results[hashlib.sha256(image).hexdigest()] = result

    async def read(self, image: bytes, mime: str, language_hint: str | None = None) -> OcrResult:
        key = hashlib.sha256(image).hexdigest()
        try:
            return self.results[key]
        except KeyError:
            raise LookupError(f"ScriptedOcr has no result for image {key[:12]}") from None
