"""Table-driven geo fake: fixed distances between named test points."""

from __future__ import annotations

from handel.domain.rules.distance import Distance, GeoPoint


class TableGeo:
    def __init__(self, table: dict[tuple[GeoPoint, GeoPoint], int] | None = None) -> None:
        self.table: dict[tuple[GeoPoint, GeoPoint], int] = dict(table or {})

    async def distance(self, a: GeoPoint, b: GeoPoint) -> Distance:
        metres = self.table.get((a, b), self.table.get((b, a)))
        if metres is None:
            raise LookupError("TableGeo has no distance for this pair")
        return Distance(metres=metres, approx=True, method="table")
