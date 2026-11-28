"""OCR port: text from document images for Handel's own verification and readers (M-22, AI-11).

Target implementation: a self-hosted open OCR engine run as a separate service. The model
port (``llm``) may read the same image; OCR text is used for RULE-V1 source-span checks on
printed documents and for name and address cross-matching during verification.
"""

from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field


class OcrLine(BaseModel):
    model_config = ConfigDict(frozen=True)

    text: str
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)


class OcrResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    lines: tuple[OcrLine, ...]
    engine: str
    language: str | None = None

    @property
    def text(self) -> str:
        return "\n".join(line.text for line in self.lines)


class Ocr(Protocol):
    async def read(
        self, image: bytes, mime: str, language_hint: str | None = None
    ) -> OcrResult: ...
