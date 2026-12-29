"""How MitCAD draws a sketch and makes a solid of it.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
probes: [PROBE-SKETCH-04, PROBE-OUTLINE-02]
"""

from dataclasses import replace
from functools import singledispatch
from itertools import count
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.mitcad.patterns import repeat_drawing
from cbf.backends.plan import Drawing, Placed, corners, segments
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame


def sweep(drawing: Drawing, frame: Frame) -> dict[str, Any]:
    """Make a solid of the last sketch; its areas are only known when it is drawn."""
    match drawing.swept:
        case ir.Extrude(height=height):
            extent = {"type": "distance", "distance": height}
            way = {"type": "extrude", "extent": extent, "flip": False}
        case ir.Revolve(axis=axis):
            along = (1.0, 0.0, 0.0) if axis == "x" else (0.0, 1.0, 0.0)
            direction = list(frame.direction(along))
            line = {"origin": list(frame.origin), "direction": direction}
            way = {"type": "revolve", "extent": {"type": "full"}, "axis": line}
    return {**way, "profiles": "all"}


def sketch(drawing: Drawing, frame: Frame, uid: str) -> list[Command]:
    """Draw every shape of a drawing in one sketch.

    The sketch begins with the points and the simple shapes, under ids that we choose.
    The segments of an outline follow one by one, because only MitCAD can calculate an
    arc through a point, and a round corner. It chooses the ids of those curves. A
    pattern comes right after its shapes.
    """
    entities: list[dict[str, Any]] = []
    curves: list[Command] = []
    numbers, shapes = count(1), count(1)
    for one in drawing.shapes:
        ids, known = [], []
        for shape in (one,) if isinstance(one, Placed) else one.shapes:
            ids.append(next(shapes))
            drawn, after = _draw(shape.solid, shape.frame, numbers, uid)
            entities += drawn
            known += [item["id"] for item in drawn if item["type"] != "point"]
            details = {"draws": ids[-1], "source": shape.solid.source}
            curves += [replace(command, **details) for command in after]
        if not isinstance(one, Placed):
            curves.append(repeat_drawing(one, uid, known, tuple(ids)))
    directions = {
        "x_axis": list(frame.direction((1.0, 0.0, 0.0))),
        "y_axis": list(frame.direction((0.0, 1.0, 0.0))),
    }
    definition = {
        "type": "sketch",
        "plane": "xy",
        "frame": {"origin": list(frame.origin), **directions},
        "entities": entities,
        "constraints": [],
        "dimensions": [],
    }
    params = {"uid": uid, "def": definition}
    source = drawing.swept.source
    return [Command("add_feature", params, source=source), *curves]


type _Drawn = tuple[list[dict[str, Any]], list[Command]]
"""What is in the sketch from the start, and the commands that draw the rest."""


@singledispatch
def _draw(shape: ir.Node, frame: Frame, numbers: count, sketch: str) -> _Drawn:
    """Draw one 2D shape; its points and curves take the next numbers."""
    raise NotSupportedError(f"MitCAD cannot draw {type(shape).__name__} yet.")


def _points(places: list[ir.Point], numbers: count) -> list[dict[str, Any]]:
    return [
        {"id": f"p{next(numbers)}", "type": "point", "at": list(place)}
        for place in places
    ]


@_draw.register
def _rectangle(shape: ir.Rectangle, frame, numbers, sketch) -> _Drawn:
    points = _points(corners(shape, frame), numbers)
    ids = [point["id"] for point in points]
    lines = [
        {"id": f"c{next(numbers)}", "type": "line", "start": start, "end": end}
        for start, end in zip(ids, ids[1:] + ids[:1], strict=True)
    ]
    return points + lines, []


@_draw.register
def _circle(shape: ir.Circle, frame, numbers, sketch) -> _Drawn:
    (center,) = _points([frame.origin[:2]], numbers)
    circle = {"type": "circle", "center": center["id"], "radius": shape.diameter / 2}
    return [center, {"id": f"c{next(numbers)}", **circle}], []


@_draw.register
def _outline(shape: ir.Outline, frame, numbers, sketch) -> _Drawn:
    """Draw between points that are there already, so that the segments are joined.

    ---
    probes: [PROBE-OUTLINE-02]
    """
    placed = segments(shape, frame)
    points = _points([one.end for one in placed], numbers)
    ends = [point["id"] for point in points]
    commands = []
    for one, start, end in zip(placed, ends[-1:] + ends[:-1], ends, strict=True):
        params = {"sketch": sketch, "start": start, "end": end}
        name = "sketch.add_line"
        if one.through:
            name = "sketch.arc"
            params |= {"mode": "three_point", "through": list(one.through)}
        commands.append(Command(name, params, segment=one.name))
    for one, end in zip(placed, ends, strict=True):
        if one.radius:
            params = {"sketch": sketch, "points": [end], "radius": one.radius}
            commands.append(Command("sketch.fillet", params))
    return points, commands
