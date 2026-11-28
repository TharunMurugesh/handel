"""Handel's own geo: straight-line distance, labelled approx. (RULE-G1)."""

from __future__ import annotations

from handel.domain.rules.distance import Distance, GeoPoint, straight_line


class StraightLineGeo:
    async def distance(self, a: GeoPoint, b: GeoPoint) -> Distance:
        return straight_line(a, b)
