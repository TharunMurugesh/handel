"""Indian number formatting, parsing, and span extraction (RULE-V1, B-011).

Pure Python (stdlib only). Handles Indian digit grouping (``1,20,000``),
currency markers (``₹``, ``Rs``, ``/-``), scale words (``lakh``, ``crore``,
``thousand``), and English number words.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

_ONES: dict[str, int] = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
}

_TENS: dict[str, int] = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}

_SCALES: dict[str, Decimal] = {
    "hundred": Decimal(100),
    "thousand": Decimal(1_000),
    "k": Decimal(1_000),
    "lakh": Decimal(100_000),
    "lakhs": Decimal(100_000),
    "lac": Decimal(100_000),
    "lacs": Decimal(100_000),
    "crore": Decimal(10_000_000),
    "crores": Decimal(10_000_000),
    "cr": Decimal(10_000_000),
}

_DIGIT_EXPR_RE = re.compile(
    r"(?:₹|rs\.?|inr)?\s*"
    r"(-?\d+(?:,\d+)*(?:\.\d+)?)"
    r"(?:\s*(?:/-|crores?|cr|lakhs?|lacs?|thousand|hundred|k)\b)?",
    re.IGNORECASE,
)

_NUMBER_TOKEN_WORDS = frozenset(set(_ONES) | set(_TENS) | set(_SCALES) | {"and"})


def format_indian(value: int | Decimal) -> str:
    """Format an integer or Decimal using Indian digit grouping (e.g. ``1,20,000``)."""
    dec = Decimal(value)
    sign = "-" if dec < 0 else ""
    dec = abs(dec)
    raw = format(dec, "f")
    if "." in raw:
        int_part, frac_part = raw.split(".", 1)
        frac = f".{frac_part}"
    else:
        int_part, frac = raw, ""

    if len(int_part) <= 3:
        return f"{sign}{int_part}{frac}"

    head, tail = int_part[:-3], int_part[-3:]
    groups = [head[max(i - 2, 0) : i] for i in range(len(head), 0, -2)]
    groups.reverse()
    return f"{sign}{','.join(groups)},{tail}{frac}"


def _strip_currency(text: str) -> str:
    cleaned = re.sub(r"(?:₹|rs\.?|inr)", " ", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"/-", " ", cleaned)
    return " ".join(cleaned.replace("-", " ").split())


def _parse_tokens(tokens: list[str]) -> Decimal | None:
    total = Decimal(0)
    current = Decimal(0)
    seen_number = False

    for tok in tokens:
        low = tok.lower()
        if low == "and":
            if not seen_number:
                return None
            continue
        if low in _ONES:
            current += _ONES[low]
            seen_number = True
        elif low in _TENS:
            current += _TENS[low]
            seen_number = True
        elif low == "hundred":
            if current == 0:
                return None
            current *= 100
        elif low in _SCALES:
            if not seen_number:
                return None
            scale = _SCALES[low]
            if current == 0:
                total *= scale
            else:
                total += current * scale
                current = Decimal(0)
        else:
            raw_num = low.replace(",", "")
            try:
                num = Decimal(raw_num)
            except InvalidOperation:
                return None
            current += num
            seen_number = True

    return total + current


def parse_indian_number(text: str) -> Decimal | None:
    """Parse an Indian-formatted number, currency string, scale phrase, or English words."""
    stripped = text.strip()
    if not stripped:
        return None

    negative = stripped.startswith("-")
    if negative:
        stripped = stripped[1:].lstrip()

    # Handle compact suffixes like "1.5L" or "2Cr" before word splitting.
    compact = re.sub(
        r"(?<=\d)\s*(cr|crores?|lakhs?|lacs?|l|k)\b",
        lambda m: " " + ("lakh" if m.group(1).lower() == "l" else m.group(1).lower()),
        stripped,
        flags=re.IGNORECASE,
    )
    cleaned = _strip_currency(compact)
    if not cleaned:
        return None

    parsed = _parse_tokens(cleaned.split())
    if parsed is None:
        return None
    return -parsed if negative else parsed


def extract_numbers(text: str) -> list[Decimal]:
    """Extract all normalised numbers (digit expressions and word phrases) from *text*."""
    found: list[Decimal] = []

    # 1. Digit expressions (with optional currency / scale suffix).
    for match in _DIGIT_EXPR_RE.finditer(text):
        parsed = parse_indian_number(match.group(0))
        assert parsed is not None
        found.append(parsed)

    # 2. Contiguous English number-word spans and mixed digit+scale phrases.
    tokens = _strip_currency(text).split()
    buf: list[str] = []
    for tok in tokens:
        low = tok.lower().strip(".,;:!?()[]")
        is_num_word = low in _NUMBER_TOKEN_WORDS
        is_digit_tok = bool(re.fullmatch(r"\d+(?:,\d+)*(?:\.\d+)?", low))
        if is_num_word or (is_digit_tok and (not buf or buf[-1].lower() in _SCALES)):
            buf.append(low)
        else:
            if buf:
                val = _parse_tokens(buf)
                if val is not None:
                    found.append(val)
                buf = []
    if buf:
        val = _parse_tokens(buf)
        if val is not None:
            found.append(val)

    return found
