"""How SolidCraft draws a sketch and makes a solid of it.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
probes: [PROBE-SKETCH-03, PROBE-OUTLINE-01, PROBE-SHAPE-01]
complexity: medium
reason: A small function for every 2D shape, and one for a loft.
"""

import math
from dataclasses import replace
from functools import singledispatch
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.plan import (
    Drawing,
    Placed,
    angle,
    corners,
    goes_up,
    long_axis,
    rounded,
    segments,
    slot_centers,
)
from cbf.backends.solidcraft.patterns import repeat_drawing
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame


def sweep(
    drawing: Drawing, frame: Frame, result: dict[str, Any], body: str | None
) -> list[Command]:
    """Draw every shape in one sketch, and make a solid of all areas together."""
    if isinstance(drawing.swept, ir.Loft):
        return _loft(drawing, frame, result, body)
    plane = _plane(frame)
    one_body = {"touching": "one_body"} if body else {}
    common = {"profiles": "all", **result, **one_body}
    match drawing.swept:
        case ir.Extrude(height=height):
            make = Command("solid.extrude", {"distance": height, **common})
        case ir.Through(both=both):
            way = {"direction": "positive" if goes_up(frame) else "negative"}
            ends = {"through_all": True, "through_all2": both}
            make = Command("solid.extrude", {**ends, **way, **common})
        case ir.Revolve(axis=axis):
            make = Command("solid.revolve", {"axis": axis, **common})
    return [
        Command("sketch.create", {"plane": plane}),
        *_draw_all(drawing),
        Command("sketch.finish", {}),
        make,
    ]


def _loft(
    drawing: Drawing, frame: Frame, result: dict[str, Any], body: str | None
) -> list[Command]:
    """Draw both sketches, and go from the one to the other.

    It cannot cut directly, because the sketches are named after the body.

    ---
    probes: [PROBE-LOFT-01]
    """
    if body is None:
        return []
    commands, sections = [], []
    ends = {
        "start": (drawing, frame),
        "end": (
            replace(drawing, shapes=drawing.end),
            frame.inside(drawing.swept.lies),
        ),
    }
    for end, (drawn, lies) in ends.items():
        name = f"{body} {end}"
        create = {"plane": _plane(lies), "name": name}
        commands.append(Command("sketch.create", create))
        commands += [*_draw_all(drawn), Command("sketch.finish", {})]
        sections.append({"sketch": name})
    return [*commands, Command("solid.loft", {"sections": sections, **result})]


def _plane(frame: Frame) -> dict[str, list[float]]:
    return {
        "origin": list(frame.origin),
        "x_dir": list(frame.direction((1.0, 0.0, 0.0))),
        "y_dir": list(frame.direction((0.0, 1.0, 0.0))),
    }


def _draw_all(drawing: Drawing) -> list[Command]:
    """Draw every shape, and repeat those of a pattern as soon as they are there."""
    commands: list[Command] = []
    number = 0
    for one in drawing.shapes:
        first = number + 1
        for shape in (one,) if isinstance(one, Placed) else one.shapes:
            number += 1
            made = _draw(shape.solid, shape.frame, number)
            commands += [
                replace(command, draws=number, source=shape.solid.source)
                for command in made
            ]
        if not isinstance(one, Placed):
            commands.append(repeat_drawing(one, tuple(range(first, number + 1))))
    return commands


@singledispatch
def _draw(shape: ir.Node, frame: Frame, number: int) -> list[Command]:
    """Draw one 2D shape on the open sketch; it is the number-th shape on it."""
    raise NotSupportedError(f"SolidCraft cannot draw {type(shape).__name__} yet.")


@_draw.register
def _rectangle(shape: ir.Rectangle, frame, number) -> list[Command]:
    if shape.radius:
        return _outline(rounded(shape), frame, number)
    points = [list(point) for point in corners(shape, frame)]
    return [Command("sketch.line", {"points": points, "closed": True})]


@_draw.register
def _circle(shape: ir.Circle, frame, number) -> list[Command]:
    center = {"center": list(frame.origin[:2]), "diameter": shape.diameter}
    return [Command("sketch.circle.center", center)]


@_draw.register
def _slot(shape: ir.Slot, frame, number) -> list[Command]:
    start, end = (list(center) for center in slot_centers(shape, frame))
    params = {"p0": start, "p1": end, "width": shape.width}
    return [Command("sketch.slot.center_to_center", params)]


@_draw.register
def _ellipse(shape: ir.Ellipse, frame, number) -> list[Command]:
    end, other = long_axis(shape, frame)
    params = {"center": list(frame.origin[:2]), "major": list(end)}
    params |= {"minor_radius": other, "axes": False}
    return [Command("sketch.ellipse", params)]


@_draw.register
def _polygon(shape: ir.RegularPolygon, frame, number) -> list[Command]:
    """Draw it around a circle; the angle says where the middle of a side is."""
    x, y, _ = frame.direction((0.0, -1.0, 0.0))
    params = {
        "center": list(frame.origin[:2]),
        "diameter": shape.across_flats,
        "sides": shape.sides,
        "angle": math.degrees(math.atan2(y, x)),
    }
    return [Command("sketch.polygon.circumscribed", params)]


@_draw.register
def _text(shape: ir.Text, frame, number) -> list[Command]:
    """Without a font it uses the one that is part of SolidCraft.

    ---
    probes: [PROBE-TEXT-01]
    """
    params = {
        "text": shape.text,
        "at": list(frame.origin[:2]),
        "height": shape.height,
        "angle": angle(frame),
        "align": shape.align,
        "vertical_align": "middle",
    }
    if shape.font:
        params |= {"font": shape.font, "bold": shape.bold}
    return [Command("sketch.text", params)]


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
        commands.append(replace(command, segment=one.name))
        start = one.end
    for index, one in enumerate(placed):
        if one.radius:
            after = ids[(index + 1) % len(ids)]
            params = {"a": ids[index], "b": after, "radius": one.radius}
            commands.append(Command("sketch.fillet", params))
    return commands
