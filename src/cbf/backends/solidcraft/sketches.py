"""How SolidCraft draws a sketch and makes a solid of it.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
probes: [PROBE-SKETCH-03, PROBE-OUTLINE-01]
"""

from dataclasses import replace
from functools import singledispatch
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.plan import Drawing, Placed, corners, segments
from cbf.backends.solidcraft.patterns import leave_out, repeat_drawing
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame


def sweep(
    drawing: Drawing, frame: Frame, result: dict[str, Any], body: str | None
) -> list[Command]:
    """Draw every shape in one sketch, and make a solid of all areas together."""
    plane = {
        "origin": list(frame.origin),
        "x_dir": list(frame.direction((1.0, 0.0, 0.0))),
        "y_dir": list(frame.direction((0.0, 1.0, 0.0))),
    }
    one_body = {"touching": "one_body"} if body else {}
    common = {"profiles": "all", **result, **one_body}
    match drawing.swept:
        case ir.Extrude(height=height):
            make = Command("solid.extrude", {"distance": height, **common})
        case ir.Revolve(axis=axis, source=source):
            make = Command("solid.revolve", {"axis": axis, **common}, source=source)
    return [
        Command("sketch.create", {"plane": plane}),
        *_draw_all(drawing),
        Command("sketch.finish", {}),
        make,
    ]


def _draw_all(drawing: Drawing) -> list[Command]:
    """Draw every shape, and repeat those of a pattern as soon as they are there."""
    commands: list[Command] = []
    number = 0
    for one in drawing.shapes:
        first = number + 1
        for shape in (one,) if isinstance(one, Placed) else one.shapes:
            number += 1
            made = _draw(shape.solid, shape.frame, number)
            commands += [replace(command, draws=number) for command in made]
        if not isinstance(one, Placed):
            commands.append(repeat_drawing(one, tuple(range(first, number + 1))))
            commands += leave_out(one)
    return commands


@singledispatch
def _draw(shape: ir.Node, frame: Frame, number: int) -> list[Command]:
    """Draw one 2D shape on the open sketch; it is the number-th shape on it."""
    raise NotSupportedError(f"SolidCraft cannot draw {type(shape).__name__} yet.")


@_draw.register
def _rectangle(shape: ir.Rectangle, frame, number) -> list[Command]:
    points = [list(point) for point in corners(shape, frame)]
    return [Command("sketch.line", {"points": points, "closed": True})]


@_draw.register
def _circle(shape: ir.Circle, frame, number) -> list[Command]:
    center = {"center": list(frame.origin[:2]), "diameter": shape.diameter}
    return [Command("sketch.circle.center", center)]


@_draw.register
def _outline(shape: ir.Outline, frame, number) -> list[Command]:
    """Draw the segments one by one, and then let SolidCraft round the corners.

    ---
    probes: [PROBE-OUTLINE-01]
    """
    placed = segments(shape, frame)
    if len(placed) == 2 and placed[0].radius != placed[1].radius:
        raise NotSupportedError(
            f"{shape.source}: SolidCraft cannot choose one corner of an outline with "
            "two segments. Draw one of them in two parts."
        )
    ids = [f"outline{number}_{index}" for index in range(1, len(placed) + 1)]
    commands, start = [], placed[-1].end
    for one, name in zip(placed, ids, strict=True):
        if one.through:
            points = {"start": start, "through": one.through, "end": one.end}
            params = {key: list(point) for key, point in points.items()}
            command = Command("sketch.arc.three_point", {**params, "id": name})
        else:
            params = {"points": [list(start), list(one.end)], "ids": [name]}
            command = Command("sketch.line", params)
        details = {"source": shape.source, "segment": one.name}
        commands.append(replace(command, **details))
        start = one.end
    for index, one in enumerate(placed):
        if one.radius:
            after = ids[(index + 1) % len(ids)]
            params = {"a": ids[index], "b": after, "radius": one.radius}
            commands.append(Command("sketch.fillet", params, source=shape.source))
    return commands
