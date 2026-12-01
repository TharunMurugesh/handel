"""Tests for Indian number formatting, parsing, and extraction (B-011)."""

from __future__ import annotations

from decimal import Decimal

from hypothesis import given
from hypothesis import strategies as st

from handel.domain.rules.numbers import extract_numbers, format_indian, parse_indian_number


def test_indian_grouping() -> None:
    assert format_indian(500) == "500"
    assert format_indian(120000) == "1,20,000"
    assert format_indian(10000000) == "1,00,00,000"
    assert format_indian(-120000) == "-1,20,000"
    assert format_indian(Decimal("120000.50")) == "1,20,000.50"

    assert parse_indian_number("₹1,20,000/-") == Decimal("120000")
    assert parse_indian_number("Rs. 64,500") == Decimal("64500")
    assert parse_indian_number("INR 1,00,00,000") == Decimal("10000000")
    assert parse_indian_number("-1,20,000") == Decimal("-120000")


def test_lakh_crore() -> None:
    assert parse_indian_number("1.5 lakh") == Decimal("150000")
    assert parse_indian_number("2.5L") == Decimal("250000")
    assert parse_indian_number("1 crore 20 lakh") == Decimal("12000000")
    assert parse_indian_number("3 Cr") == Decimal("30000000")
    assert parse_indian_number("45k") == Decimal("45000")


def test_words() -> None:
    assert parse_indian_number("zero") == Decimal("0")
    assert parse_indian_number("sixty-four thousand five hundred") == Decimal("64500")
    assert parse_indian_number("one lakh twenty thousand and five") == Decimal("120005")
    assert parse_indian_number("two crore") == Decimal("20000000")
    assert parse_indian_number("one thousand lakh") == Decimal("100000000")


def test_invalid_inputs_return_none() -> None:
    assert parse_indian_number("") is None
    assert parse_indian_number("₹/-") is None
    assert parse_indian_number("and five") is None
    assert parse_indian_number("hundred") is None
    assert parse_indian_number("lakh") is None
    assert parse_indian_number("not a number") is None


def test_extract_numbers_from_quote_text() -> None:
    nums = extract_numbers("Rate is ₹1,20,000/- or sixty four thousand five hundred per ton.")
    assert Decimal("120000") in nums
    assert Decimal("64500") in nums
    assert extract_numbers("no numbers here, just and then") == []
    assert extract_numbers("just and") == []
    assert extract_numbers("1 crore 20 lakh total")[-1] == Decimal("12000000")


@given(st.integers(min_value=-(10**11), max_value=10**11))
def test_round_trip_format_parse(n: int) -> None:
    formatted = format_indian(n)
    assert parse_indian_number(formatted) == Decimal(n)
