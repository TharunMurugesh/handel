"""Tests for extraction checks RULE-V1 and RULE-V5 (B-012)."""

from __future__ import annotations

from decimal import Decimal

from handel.domain.rules.extraction_checks import (
    ExtractedNumericField,
    FieldStatus,
    SourceKind,
    check_extracted_fields,
    check_source_span,
)


def test_value_must_appear_in_span() -> None:
    ok_digit = ExtractedNumericField(
        name="base_rate",
        value=Decimal("120000"),
        source_span="₹1,20,000/- per ton",
    )
    res = check_source_span(ok_digit)
    assert res.status is FieldStatus.VERIFIED
    assert res.question is None

    ok_words = ExtractedNumericField(
        name="base_rate",
        value=Decimal("64500"),
        source_span="sixty four thousand five hundred",
        source_kind=SourceKind.TRANSCRIPT,
    )
    assert check_source_span(ok_words).status is FieldStatus.VERIFIED

    img = ExtractedNumericField(
        name="base_rate",
        value=Decimal("500"),
        source_span="handwritten slip",
        source_kind=SourceKind.IMAGE,
    )
    assert check_source_span(img).status is FieldStatus.VERIFIED


def test_failed_check_marks_unverified() -> None:
    bad = ExtractedNumericField(
        name="base_rate",
        value=Decimal("12000"),
        source_span="₹1,20,000/- per ton",
    )
    res = check_source_span(bad)
    assert res.status is FieldStatus.UNVERIFIED
    # RULE-V5: never silently corrected
    assert res.value == Decimal("12000")
    assert res.reason is not None and "RULE-V1" in res.reason
    assert res.question is not None and "base_rate" in res.question

    batch = check_extracted_fields([bad])
    assert len(batch) == 1
    assert batch[0].status is FieldStatus.UNVERIFIED
