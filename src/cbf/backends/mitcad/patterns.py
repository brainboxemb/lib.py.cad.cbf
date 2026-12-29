"""How MitCAD repeats bodies, and shapes on a sketch.

---
architecture: [ARCH-PATTERN-01]
probes: [PROBE-PATTERN-02, PROBE-PATTERN-04]
"""

import math
from typing import Any

from cbf.backends.base import Command
from cbf.backends.plan import Grid, Layout, Place, Repeated, Ring
from cbf.ir.values import Vector


def repeat(layout: Layout, bodies: list[str]) -> dict[str, Any]:
    """Describe the pattern that repeats bodies."""
    objects: dict[str, Any] = {"objects": {"type": "bodies", "bodies": bodies}}
    if layout.skip:
        numbers = sorted(number_of(layout, place) for place in layout.skip)
        objects["suppressed_elements"] = numbers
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


def repeat_drawing(
    part: Repeated, sketch: str, curves: list[str], numbers: tuple[int, ...]
) -> Command:
    """Repeat shapes on a sketch.

    The curves of simple shapes are known. The builder adds those of an outline.
    """
    layout = part.layout
    params: dict[str, Any] = {"sketch": sketch, "entities": curves}
    if isinstance(layout, Ring):
        name = "sketch.circular_pattern"
        params |= {
            "center": list(layout.axis.origin[:2]),
            "count": layout.turn.count,
            "angle": math.radians(layout.turn.angle),
        }
    else:
        name = "sketch.rectangular_pattern"
        spacing = [math.hypot(*way.step) for way in layout.ways]
        params |= {
            "direction": list(layout.ways[0].step[:2]),
            "count": [way.count for way in layout.ways],
            "spacing": spacing,
        }
        if len(layout.ways) == 2:
            params["direction2"] = list(layout.ways[1].step[:2])
        else:  # MitCAD always wants two directions.
            params |= {"count": [*params["count"], 1], "spacing": spacing * 2}
    return Command(name, params, source=part.source, repeats=numbers)


def leave_out(part: Repeated, sketch: str) -> list[Command]:
    """Remove copies from the sketch; MitCAD keeps the pattern without those places.

    On a sketch it counts the last way of a grid first, other than for bodies.

    ---
    probes: [PROBE-PATTERN-04]
    """
    layout = part.layout
    if not layout.skip:
        return []
    each = layout.ways[-1].count if isinstance(layout, Grid) else 1
    numbers = sorted(
        place[0] * each + place[1] if len(place) == 2 else place[0]
        for place in layout.skip
    )
    params = {"sketch": sketch}
    return [Command("sketch.remove", params, source=part.source, omits=tuple(numbers))]


def number_of(layout: Layout, place: Place) -> int:
    """Return the number of a copy; it is the other way around of place_of."""
    if len(place) == 2:
        first, second = place
        return first + second * layout.ways[0].count
    return place[0]


def place_of(layout: Layout, number: int) -> Place:
    """Return the place of a copy; in a grid MitCAD counts the first way first."""
    if isinstance(layout, Grid) and len(layout.ways) == 2:
        second, first = divmod(number, layout.ways[0].count)
        return (first, second)
    return (number,)


def _axis(origin: Vector, direction: Vector) -> dict[str, list[float]]:
    return {"origin": list(origin), "direction": list(direction)}
