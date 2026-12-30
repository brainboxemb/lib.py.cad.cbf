"""How MitCAD repeats bodies, and shapes on a sketch.

---
architecture: [ARCH-PATTERN-01]
probes: [PROBE-PATTERN-02, PROBE-PATTERN-04, PROBE-MIRROR-02, PROBE-MIRROR-04]
"""

from typing import Any

from cbf.backends.base import Command
from cbf.backends.mitcad.following import AXES, radians
from cbf.backends.parameters import direction_of, follows
from cbf.backends.plan import Flip, Grid, Layout, Place, Repeated, Ring, refuse_growing
from cbf.ir import Source
from cbf.ir.linked import size_of
from cbf.ir.values import Vector


def repeat(layout: Layout, bodies: list[str], source: Source | None) -> dict[str, Any]:
    """Describe the pattern that repeats bodies."""
    refuse_growing(layout, "a solid", source)
    return _pattern(layout, {"type": "bodies", "bodies": bodies}, source)


def repeat_cut(layout: Layout, cut: str, source: Source | None) -> dict[str, Any]:
    """Describe the pattern that repeats what one feature cuts away.

    Only here the number of copies can follow a parameter, because nothing after it uses
    the names of the copies.

    ---
    rules: [PARAMETER-05]
    probes: [PROBE-PARAMETER-02]
    """
    return _pattern(layout, {"type": "features", "features": [cut]}, source)


def _pattern(
    layout: Layout, what: dict[str, Any], source: Source | None
) -> dict[str, Any]:
    objects: dict[str, Any] = {"objects": what}
    if isinstance(layout, Flip):
        plane = {"origin": list(layout.plane.origin), "normal": list(layout.normal)}
        return {"type": "mirror", **objects, "plane": plane, "combine": False}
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
            "angle": radians(layout.turn.angle),
        }
    directions = {
        f"direction{number}": {
            "axis": _axis((0.0, 0.0, 0.0), direction_of(way.step, source)),
            "quantity": way.count,
            "distance": size_of(way.step),
        }
        for number, way in enumerate(layout.ways, 1)
    }
    kind = {"type": "rectangular_pattern", "distance_type": "spacing"}
    return {**kind, **objects, **directions}


def repeat_drawing(
    part: Repeated,
    sketch: str,
    curves: list[str],
    numbers: tuple[int, ...],
    moves: tuple[float, float],
) -> Command:
    """Repeat shapes on a sketch.

    The curves of simple shapes are known. The builder adds those of an outline.
    """
    layout = part.layout
    refuse_growing(layout, "a drawing that is not cut away", part.source)
    params: dict[str, Any] = {"sketch": sketch, "entities": curves}
    if isinstance(layout, Flip):
        name = "sketch.mirror"
        axis = layout.sketch_axis
        params["axis"] = AXES[axis] if follows(moves) else axis
    elif isinstance(layout, Ring):
        name = "sketch.circular_pattern"
        params |= {
            "center": [a + b for a, b in zip(layout.axis.origin, moves, strict=False)],
            "count": layout.turn.count,
            "angle": radians(layout.turn.angle),
        }
    else:
        name = "sketch.rectangular_pattern"
        spacing = [size_of(way.step) for way in layout.ways]
        params |= {
            "direction": direction_of(layout.ways[0].step, part.source)[:2],
            "count": [way.count for way in layout.ways],
            "spacing": spacing,
        }
        if len(layout.ways) == 2:
            params["direction2"] = direction_of(layout.ways[1].step, part.source)[:2]
        else:  # MitCAD always wants two directions.
            params |= {"count": [*params["count"], 1], "spacing": spacing * 2}
    return Command(name, params, source=part.source, repeats=numbers)


def number_of(layout: Layout, place: Place) -> int:
    """Return the number of a copy; it is the other way around of place_of."""
    if len(place) == 2:
        first, second = place
        return first + second * int(layout.ways[0].count)
    return place[0]


def place_of(layout: Layout, number: int) -> Place:
    """Return the place of a copy; in a grid MitCAD counts the first way first."""
    if isinstance(layout, Grid) and len(layout.ways) == 2:
        second, first = divmod(number, int(layout.ways[0].count))
        return (first, second)
    return (number,)


def _axis(origin: Vector, direction: Vector) -> dict[str, list[float]]:
    return {"origin": list(origin), "direction": list(direction)}
