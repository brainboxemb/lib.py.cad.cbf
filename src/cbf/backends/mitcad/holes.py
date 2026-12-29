"""How MitCAD drills holes.

---
architecture: [ARCH-HOLE-01]
probes: [PROBE-HOLE-02, PROBE-HOLE-04, PROBE-THREAD-02]
"""

import math
from typing import Any

from cbf import ir
from cbf.backends.plan import Drilled


def points(part: Drilled) -> dict[str, Any]:
    """Describe a sketch with a point for every hole."""
    directions = {
        "x_axis": list(part.frame.direction((1.0, 0.0, 0.0))),
        "y_axis": list(part.frame.direction((0.0, 1.0, 0.0))),
    }
    return {
        "type": "sketch",
        "plane": "xy",
        "frame": {"origin": list(part.frame.origin), **directions},
        "entities": [
            {"id": name, "type": "point", "at": list(point)}
            for name, point in zip(point_names(part), part.points, strict=True)
        ],
        "constraints": [],
        "dimensions": [],
    }


def point_names(part: Drilled) -> list[str]:
    """Return the ids that we give the points in the sketch."""
    return [f"p{number}" for number in range(1, len(part.points) + 1)]


def hole(part: Drilled, body: str, sketch: str) -> dict[str, Any]:
    """Describe the holes at the points of a sketch."""
    at = {"type": "sketch_points", "sketch": sketch, "points": point_names(part)}
    if part.depth is None:
        extent = {"type": "through_all"}
    else:
        extent = {"type": "distance", "depth": part.depth}
    if part.bottom:
        end = {"tip_angle": math.radians(part.bottom.angle)}
    else:
        end = {"flat": True}
    if part.thread:  # It wants a diameter too, and then takes that of the bore.
        name, modeled = part.thread.name, part.thread.modeled
        bore = {"thread": {"designation": name, "modeled": modeled}}
        bore["diameter"] = part.thread.diameter
    else:
        bore = {"diameter": part.diameter}
    return {
        "type": "hole",
        "placement": at,
        **bore,
        "kind": _start(part.head),
        "extent": extent,
        **end,
        "participants": [body],
    }


def _start(head: ir.Head | None) -> dict[str, Any]:
    match head:
        case ir.Countersink(diameter, angle):
            cone = {"diameter": diameter, "angle": math.radians(angle)}
            return {"type": "countersink", **cone}
        case ir.Counterbore(diameter, depth):
            return {"type": "counterbore", "diameter": diameter, "depth": depth}
    return {"type": "simple"}
