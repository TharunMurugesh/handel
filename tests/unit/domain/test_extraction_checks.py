"""Tests for extraction checks RULE-V1 to RULE-V3 and RULE-V5 (B-012, B-013)."""

from __future__ import annotations

from decimal import Decimal

from handel.domain.model.quantity import RateUnit
from handel.domain.rules.extraction_checks import (
    ExtractedNumericField,
    FieldStatus,
    PlausibleBand,
    SourceKind,
    check_credit_days,
    check_extracted_fields,
    check_gst_slab,
    check_rate_against_history,
    check_source_span,
    check_unit_sanity,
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


def test_per_ton_read_as_per_kg_is_unit_suspect() -> None:
    """AT-20: 64,500 per ton extracted as ₹64,500/kg raises unit_suspect."""
    steel_band = PlausibleBand(min_per_kg_paise=4_000, max_per_kg_paise=12_000)

    ok = check_unit_sanity(6_450_000, RateUnit.PER_TONNE, steel_band)
    assert ok.status is FieldStatus.VERIFIED

    suspect = check_unit_sanity(6_450_000, RateUnit.PER_KG, steel_band)
    assert suspect.status is FieldStatus.UNVERIFIED
    assert suspect.reason == "unit_suspect"
    assert suspect.question is not None and "per_kg" in suspect.question

    piece_ok = check_unit_sanity(
        12_000, RateUnit.PER_PIECE, steel_band, piece_weight_kg=Decimal("2")
    )
    assert piece_ok.status is FieldStatus.VERIFIED

    piece_no_weight = check_unit_sanity(12_000, RateUnit.PER_PIECE, steel_band)
    assert piece_no_weight.status is FieldStatus.VERIFIED


def test_gst_must_be_a_slab() -> None:
    for slab in ("0", "5", "12", "18", "28"):
        assert check_gst_slab(Decimal(slab)).status is FieldStatus.VERIFIED

    bad = check_gst_slab(Decimal("15"))
    assert bad.status is FieldStatus.UNVERIFIED
    assert bad.reason is not None and "RULE-V3" in bad.reason
    assert bad.question is not None and "15%" in bad.question


def test_credit_days_range() -> None:
    assert check_credit_days(0).status is FieldStatus.VERIFIED
    assert check_credit_days(30).status is FieldStatus.VERIFIED
    assert check_credit_days(180).status is FieldStatus.VERIFIED

    too_low = check_credit_days(-1)
    assert too_low.status is FieldStatus.UNVERIFIED
    assert too_low.reason is not None and "RULE-V3" in too_low.reason

    too_high = check_credit_days(181)
    assert too_high.status is FieldStatus.UNVERIFIED
    assert too_high.question is not None and "181" in too_high.question


def test_rate_against_history() -> None:
    assert check_rate_against_history(Decimal("6400"), None).status is FieldStatus.VERIFIED
    assert (
        check_rate_against_history(Decimal("6400"), Decimal("6000")).status is FieldStatus.VERIFIED
    )

    outlier = check_rate_against_history(Decimal("9000"), Decimal("6000"))
    assert outlier.status is FieldStatus.UNVERIFIED
    assert outlier.reason is not None and "RULE-V3" in outlier.reason
