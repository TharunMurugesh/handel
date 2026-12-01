"""Extraction checks for quote and bid fields (RULE-V1, RULE-V5, B-012).

Pure domain rules: never silently correct an extracted value; a failed check
marks the field ``unverified`` and produces one confirmation question.
"""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel

from handel.domain.rules.numbers import extract_numbers


class SourceKind(StrEnum):
    TEXT = "text"
    TRANSCRIPT = "transcript"
    IMAGE = "image"


class FieldStatus(StrEnum):
    VERIFIED = "verified"
    UNVERIFIED = "unverified"


class ExtractedNumericField(BaseModel, frozen=True):
    name: str
    value: Decimal
    source_span: str
    source_kind: SourceKind = SourceKind.TEXT


class CheckResult(BaseModel, frozen=True):
    field: str
    value: Decimal
    status: FieldStatus
    reason: str | None = None
    question: str | None = None


def check_source_span(field: ExtractedNumericField) -> CheckResult:
    """Apply RULE-V1 (source span) and RULE-V5 (unverified + one question, never corrected)."""
    if field.source_kind is SourceKind.IMAGE:
        return CheckResult(field=field.name, value=field.value, status=FieldStatus.VERIFIED)

    candidates = extract_numbers(field.source_span)
    if any(num == field.value for num in candidates):
        return CheckResult(field=field.name, value=field.value, status=FieldStatus.VERIFIED)

    return CheckResult(
        field=field.name,
        value=field.value,
        status=FieldStatus.UNVERIFIED,
        reason="RULE-V1: value not found in source span",
        question=f"Please confirm {field.name}: we read {field.value} from '{field.source_span}'.",
    )


def check_extracted_fields(fields: list[ExtractedNumericField]) -> list[CheckResult]:
    """Run extraction checks over a sequence of extracted numeric fields."""
    return [check_source_span(field) for field in fields]
