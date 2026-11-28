"""Straight-line distance between two points (spec RULE-G1).

Handel's own distance: great-circle (haversine) distance on a spherical Earth, labelled
*approx.* because road distance is longer. Road distance from self-hosted routing on
OpenStreetMap data may replace it later behind the ``geo`` port.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

EARTH_RADIUS_M = 6_371_008.8


@dataclass(frozen=True, slots=True)
class GeoPoint:
    lat: Decimal
    lon: Decimal

    def __post_init__(self) -> None:
        if not Decimal(-90) <= self.lat <= Decimal(90):
            raise ValueError("latitude must be between -90 and 90")
        if not Decimal(-180) <= self.lon <= Decimal(180):
            raise ValueError("longitude must be between -180 and 180")


@dataclass(frozen=True, slots=True)
class Distance:
    metres: int
    approx: bool
    method: str

    @property
    def km(self) -> Decimal:
        return (Decimal(self.metres) / 1000).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    def label(self) -> str:
        return f"{self.km} km" + (" approx." if self.approx else "")


def straight_line(a: GeoPoint, b: GeoPoint) -> Distance:
    lat1, lat2 = math.radians(float(a.lat)), math.radians(float(b.lat))
    dlat = lat2 - lat1
    dlon = math.radians(float(b.lon) - float(a.lon))
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    metres = 2 * EARTH_RADIUS_M * math.asin(min(1.0, math.sqrt(h)))
    return Distance(metres=round(metres), approx=True, method="straight_line")
