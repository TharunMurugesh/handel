"""Extraction checks for quote and bid fields (RULE-V1 to RULE-V3, RULE-V5, B-012, B-013).

Pure domain rules: never silently correct an extracted value; a failed check
marks the field ``unverified`` and produces one confirmation question.
"""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel

from handel.domain.model.quantity import KG_PER, RateUnit
from handel.domain.rules.numbers import extract_numbers

DEFAULT_GST_SLABS: frozenset[Decimal] = frozenset(
    {Decimal("0"), Decimal("5"), Decimal("12"), Decimal("18"), Decimal("28")}
)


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


class PlausibleBand(BaseModel, frozen=True):
    """Category plausible per-kg rate band in paise (RULE-V2)."""

    min_per_kg_paise: int
    max_per_kg_paise: int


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


def check_unit_sanity(
    rate_paise: int,
    rate_unit: RateUnit,
    band: PlausibleBand,
    *,
    piece_weight_kg: Decimal | None = None,
) -> CheckResult:
    """Apply RULE-V2: convert rate to per-kg and flag ``unit_suspect`` if outside *band*."""
    value = Decimal(rate_paise)
    mass_unit = rate_unit.mass_unit
    if mass_unit is not None:
        implied_per_kg = value / KG_PER[mass_unit]
    elif piece_weight_kg is not None and piece_weight_kg > 0:
        implied_per_kg = value / piece_weight_kg
    else:
        return CheckResult(field="rate_unit", value=value, status=FieldStatus.VERIFIED)

    if band.min_per_kg_paise <= implied_per_kg <= band.max_per_kg_paise:
        return CheckResult(field="rate_unit", value=value, status=FieldStatus.VERIFIED)

    return CheckResult(
        field="rate_unit",
        value=value,
        status=FieldStatus.UNVERIFIED,
        reason="unit_suspect",
        question=(
            f"Please confirm the rate unit ({rate_unit.value}): "
            f"{rate_paise} paise ({rate_unit.value}) is outside the expected range."
        ),
    )


def check_gst_slab(
    gst_pct: Decimal,
    slabs: frozenset[Decimal] = DEFAULT_GST_SLABS,
) -> CheckResult:
    """Apply RULE-V3: GST percentage must be a configured slab."""
    if gst_pct in slabs:
        return CheckResult(field="gst_pct", value=gst_pct, status=FieldStatus.VERIFIED)
    return CheckResult(
        field="gst_pct",
        value=gst_pct,
        status=FieldStatus.UNVERIFIED,
        reason="RULE-V3: GST rate not in configured slabs",
        question=f"Please confirm the GST rate: {gst_pct}% is not a standard slab.",
    )


def check_credit_days(
    days: int,
    *,
    min_days: int = 0,
    max_days: int = 180,
) -> CheckResult:
    """Apply RULE-V3: credit days must fall within 0–180."""
    val = Decimal(days)
    if min_days <= days <= max_days:
        return CheckResult(field="credit_days", value=val, status=FieldStatus.VERIFIED)
    return CheckResult(
        field="credit_days",
        value=val,
        status=FieldStatus.UNVERIFIED,
        reason=f"RULE-V3: credit days outside {min_days}-{max_days}",
        question=(
            f"Please confirm payment credit days: {days} days is outside {min_days}-{max_days}."
        ),
    )


def check_rate_against_history(
    rate_per_kg_paise: Decimal,
    reference_per_kg_paise: Decimal | None,
    *,
    max_deviation_pct: Decimal = Decimal("30"),
) -> CheckResult:
    """Apply RULE-V3: rate must be within ±X% of price history or benchmark when available."""
    if reference_per_kg_paise is None or reference_per_kg_paise <= 0:
        return CheckResult(
            field="rate",
            value=rate_per_kg_paise,
            status=FieldStatus.VERIFIED,
        )

    deviation_pct = (
        abs(rate_per_kg_paise - reference_per_kg_paise) * Decimal(100) / reference_per_kg_paise
    )
    if deviation_pct <= max_deviation_pct:
        return CheckResult(
            field="rate",
            value=rate_per_kg_paise,
            status=FieldStatus.VERIFIED,
        )

    return CheckResult(
        field="rate",
        value=rate_per_kg_paise,
        status=FieldStatus.UNVERIFIED,
        reason=f"RULE-V3: rate outside ±{max_deviation_pct}% of reference",
        question=(
            f"Please confirm the rate: {rate_per_kg_paise} paise/kg differs by more than "
            f"{max_deviation_pct}% from the reference ({reference_per_kg_paise} paise/kg)."
        ),
    )


def check_extracted_fields(fields: list[ExtractedNumericField]) -> list[CheckResult]:
    """Run RULE-V1 checks over a sequence of extracted numeric fields."""
    return [check_source_span(field) for field in fields]
