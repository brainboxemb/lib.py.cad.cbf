"""Let places in MitCAD follow parameters where it takes only numbers.

MitCAD takes a formula for a size, but not for the origin of a plane, or for a point
that a sketch starts with. There it has other means: a construction plane at a distance,
and dimensions in a sketch.

---
architecture: [ARCH-PARAMETER-01, ARCH-BACKEND-01]
probes: [PROBE-PARAMETER-02]
complexity: medium
reason: All ways around a place that takes only numbers are together.
"""

import math
from collections.abc import Callable
from itertools import count
from typing import Any

from cbf.backends.base import Command
from cbf.backends.parameters import follows
from cbf.ir import Frame, Source
from cbf.ir.linked import Calculation, value_of
from cbf.ir.values import Vector

type _Next = Callable[[], str]
"""Gives the id for the next feature."""

_FROM_SIDE = Frame().rotated((0.0, -90.0, 0.0), (0.0, 0.0, 0.0))
"""A frame of which X points along the Z of the frame around it."""

_AXIS_LENGTH = 10.0

_CORNER = "p900000"
"""The point at the origin of a sketch, from which its points are measured."""


def radians(angle: float) -> float:
    """Turn degrees into the number that MitCAD wants; a formula says that itself."""
    return angle if isinstance(angle, Calculation) else math.radians(angle)


def lay(
    frame: Frame, next_id: _Next, source: Source | None
) -> tuple[list[Command], dict[str, Any] | str, tuple[float, float]]:
    """Return a plane for a frame that follows parameters, and how it lies on it.

    The plane only follows along its own direction. What is left is the place on the
    plane, and the shape has to begin there.
    """
    if not follows(frame.origin):
        return [], plane_of(frame), (0.0, 0.0)
    x, y, z = (frame.direction(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    along = [_along(frame.origin, axis) for axis in (x, y, z)]
    fixed = [0.0 if isinstance(one, Calculation) else one for one in along]
    base = {
        "origin": list(Frame(frame.rotation).point(tuple(fixed))),
        "normal": list(z),
        "x_axis": list(x),
    }
    moves = tuple(one if isinstance(one, Calculation) else 0.0 for one in along[:2])
    if not isinstance(along[2], Calculation):
        return [], base, moves
    uid = next_id()
    offset = {"type": "offset", "plane": base, "distance": along[2]}
    plane = {"type": "construction_plane", "definition": offset}
    made = Command("add_feature", {"uid": uid, "def": plane}, source=source)
    return [made], uid, moves


def plane_of(frame: Frame) -> dict[str, Any]:
    """Return a plane that follows nothing, with only numbers."""
    return {
        "origin": list(frame.origin),
        "normal": list(frame.direction((0.0, 0.0, 1.0))),
        "x_axis": list(frame.direction((1.0, 0.0, 0.0))),
    }


def settle(
    definition: dict[str, Any], next_id: _Next, source: Source | None
) -> tuple[list[Command], dict[str, Any]]:
    """Replace the plane or the axis of a feature when it follows parameters."""
    plane, axis = definition.get("plane"), definition.get("axis")
    tool = definition.get("tool")
    if isinstance(tool, dict) and follows(tool):
        made, there, _ = lay(_frame_of(tool), next_id, source)
        return made, {**definition, "tool": there}
    if isinstance(plane, dict) and follows(plane):
        made, there, moves = lay(_frame_of(plane), next_id, source)
        definition = {**definition, "plane": there}
        for key in ("corner", "center"):
            if key in definition:
                place = zip(definition[key], moves, strict=True)
                definition[key] = [one + move for one, move in place]
        return made, definition
    if isinstance(axis, dict) and follows(axis):
        lies = _frame_of({"origin": axis["origin"], "normal": axis["direction"]})
        made, there, moves = lay(lies.inside(_FROM_SIDE), next_id, source)
        uid = next_id()
        line = hold(sketch_on(there, axis_line("x", moves)))
        made.append(Command("add_feature", {"uid": uid, "def": line}, source=source))
        along = {"sketch": uid, "curve": AXES["x"]}
        return made, {**definition, "axis": along}
    return [], definition


def sketch_on(
    plane: dict[str, Any] | str, entities: list[dict[str, Any]]
) -> dict[str, Any]:
    """Describe a sketch on a plane, or on a construction plane by its id."""
    where: dict[str, Any] = {"plane": plane}
    if not isinstance(plane, str):
        x, z = plane["x_axis"], plane["normal"]
        y = _cross(z, x)
        axes = {"x_axis": x, "y_axis": [one + 0.0 for one in y]}
        where = {"plane": "xy", "frame": {"origin": plane["origin"], **axes}}
    parts = {"entities": entities, "constraints": [], "dimensions": []}
    return {"type": "sketch", **where, **parts}


AXES = {"x": "c900005", "y": "c900006"}
"""The ids of the lines that stand for the axes of a sketch that moves."""


def axis_line(axis: str, moves: tuple[float, float]) -> list[dict[str, Any]]:
    """Draw an axis of a sketch, through the place where its origin went."""
    x, y = moves
    start, end = ("p900001", "p900002") if axis == "x" else ("p900003", "p900004")
    far = [x + _AXIS_LENGTH, y] if axis == "x" else [x, y + _AXIS_LENGTH]
    line = {"type": "line", "start": start, "end": end, "construction": True}
    return [
        {"id": start, "type": "point", "at": [x, y]},
        {"id": end, "type": "point", "at": far},
        {"id": AXES[axis], **line},
    ]


def _frame_of(plane: dict[str, Any]) -> Frame:
    """Return the frame of a plane; without an X any direction on it is good."""
    z = tuple(plane["normal"])
    x = tuple(plane.get("x_axis") or _beside(z))
    return Frame(tuple(zip(x, _cross(z, x), z, strict=True)), tuple(plane["origin"]))


def _beside(z: Vector) -> Vector:
    """Return a direction that is square to another one."""
    least = min(range(3), key=lambda axis: abs(z[axis]))
    other = tuple(1.0 if axis == least else 0.0 for axis in range(3))
    found = _cross(other, z)
    length = math.hypot(*found)
    return tuple(one / length for one in found)


def _cross(a: Vector, b: Vector) -> Vector:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _along(place: Vector, axis: Vector) -> Any:
    return sum(a * b for a, b in zip(place, axis, strict=True))


def hold(definition: dict[str, Any]) -> dict[str, Any]:
    """Hold every point and circle of a sketch with dimensions, so that they follow.

    A point that follows nothing gets a plain number, because otherwise the others
    could push it away.
    """
    entities: list[dict[str, Any]] = [
        {"id": _CORNER, "type": "point", "at": [0.0, 0.0], "fixed": True}
    ]
    dimensions: list[dict[str, Any]] = []
    numbers = count(1)

    def measure(value: Any, **what: Any) -> None:
        dimensions.append({"id": f"k{next(numbers)}", **what, "value": value})

    for entity in definition["entities"]:
        entity = dict(entity)
        if entity["type"] == "point":
            place = entity["at"]
            entity["at"] = [value_of(one) for one in place]
            for kind, value in zip(("horizontal", "vertical"), place, strict=True):
                ends = {"a": _CORNER, "b": entity["id"], "signed": True}
                measure(value, type=f"{kind}_distance", **ends)
        elif entity["type"] == "circle":
            size = entity["radius"]
            entity["radius"] = value_of(size)
            measure(size * 2, type="diameter", curve=entity["id"])
        elif entity["type"] == "ellipse":
            size = entity["minor_radius"]
            entity["minor_radius"] = value_of(size)
            measure(size, type="minor_radius", ellipse=entity["id"])
        entities.append(entity)
    return {**definition, "entities": entities, "dimensions": dimensions}
