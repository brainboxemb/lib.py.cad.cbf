"""How MitCAD drills holes.

---
architecture: [ARCH-HOLE-01]
probes: [PROBE-HOLE-02, PROBE-HOLE-04, PROBE-THREAD-02]
"""

from typing import Any

from cbf import ir
from cbf.backends.mitcad.following import hold, radians, sketch_on
from cbf.backends.parameters import follows
from cbf.backends.plan import Drilled


def points(
    part: Drilled, plane: dict[str, Any] | str, moves: tuple[float, float]
) -> dict[str, Any]:
    """Describe a sketch with a point for every hole."""
    x, y = moves
    entities = [
        {"id": name, "type": "point", "at": [one[0] + x, one[1] + y]}
        for name, one in zip(point_names(part), part.points, strict=True)
    ]
    made = sketch_on(plane, entities)
    return hold(made) if follows(entities) else made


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
    bottom = part.bottom
    end = {"tip_angle": radians(bottom.angle)} if bottom else {"flat": True}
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
            cone = {"diameter": diameter, "angle": radians(angle)}
            return {"type": "countersink", **cone}
        case ir.Counterbore(diameter, depth):
            return {"type": "counterbore", "diameter": diameter, "depth": depth}
    return {"type": "simple"}
