"""How MitCAD repeats bodies.

---
architecture: [ARCH-PATTERN-01]
probes: [PROBE-PATTERN-02]
"""

import math
from typing import Any

from cbf.backends.plan import Grid, Layout, Place, Ring
from cbf.ir.values import Vector


def repeat(layout: Layout, bodies: list[str]) -> dict[str, Any]:
    """Describe the pattern that repeats bodies."""
    objects = {"objects": {"type": "bodies", "bodies": bodies}}
    if isinstance(layout, Ring):
        axis = layout.axis
        return {
            "type": "circular_pattern",
            **objects,
            "axis": _axis(axis.origin, axis.direction((0.0, 0.0, 1.0))),
            "quantity": layout.turn.count,
            "angle": math.radians(layout.turn.angle),
        }
    directions = {
        f"direction{number}": {
            "axis": _axis((0.0, 0.0, 0.0), way.step),
            "quantity": way.count,
            "distance": math.hypot(*way.step),
        }
        for number, way in enumerate(layout.ways, 1)
    }
    kind = {"type": "rectangular_pattern", "distance_type": "spacing"}
    return {**kind, **objects, **directions}


def place_of(layout: Layout, number: int) -> Place:
    """Return the place of a copy; in a grid MitCAD counts the first way first."""
    if isinstance(layout, Grid) and len(layout.ways) == 2:
        second, first = divmod(number, layout.ways[0].count)
        return (first, second)
    return (number,)


def _axis(origin: Vector, direction: Vector) -> dict[str, list[float]]:
    return {"origin": list(origin), "direction": list(direction)}
