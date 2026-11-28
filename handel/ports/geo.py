"""Geo port: distance between two points (spec RULE-G1, M-17).

Handel's own implementation is straight-line distance (``domain/rules/distance.py``),
labelled *approx.*. Radius search over listings and service areas runs in PostGIS inside
Handel's own database (ADR-016). Self-hosted road routing on OpenStreetMap data may be
added behind this port later. There is no outside maps service.
"""

from __future__ import annotations

from typing import Protocol

from handel.domain.rules.distance import Distance, GeoPoint


class Geo(Protocol):
    async def distance(self, a: GeoPoint, b: GeoPoint) -> Distance: ...
