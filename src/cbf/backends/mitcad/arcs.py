"""Find points on an edge that MitCAD describes; it gives no middle of an arc."""

import math
from typing import Any

from cbf.ir.values import Vector


def points_on(edge: dict[str, Any]) -> tuple[Vector, ...]:
    """Return the ends of an edge, and the middle when it is an arc.

    An arc runs from its start around its normal, as far as its length says.
    """
    start, end = tuple(edge["start"]), tuple(edge["end"])
    if edge["curve"] != "circle":
        return start, end
    center, normal = edge["center"], edge["normal"]
    x, y, z = (a - b for a, b in zip(start, center, strict=True))
    nx, ny, nz = normal
    across = (ny * z - nz * y, nz * x - nx * z, nx * y - ny * x)
    half = edge["length"] / edge["radius"] / 2
    middle = tuple(
        c + math.cos(half) * a + math.sin(half) * b
        for c, a, b in zip(center, (x, y, z), across, strict=True)
    )
    return start, middle, end
