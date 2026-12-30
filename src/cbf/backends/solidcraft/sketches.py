"""How SolidCraft draws a sketch and makes a solid of it.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
probes: [PROBE-SKETCH-03, PROBE-OUTLINE-01, PROBE-SHAPE-01]
complexity: high
reason: A list of separate shapes, each easy to follow.
"""

import math
from dataclasses import replace
from functools import singledispatch
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.parameters import follows
from cbf.backends.plan import (
    Drawing,
    Placed,
    angle,
    as_outline,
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
    """Draw every shape, and hold the points when one of them follows a parameter."""
    commands = _draw_shapes(drawing, is_held=False)
    if any(follows(command.params) for command in commands):
        return _draw_shapes(drawing, is_held=True)
    return commands


def _draw_shapes(drawing: Drawing, is_held: bool) -> list[Command]:
    """Draw every shape, and repeat those of a pattern as soon as they are there."""
    commands: list[Command] = []
    number = 0
    for one in drawing.shapes:
        first = number + 1
        for shape in (one,) if isinstance(one, Placed) else one.shapes:
            number += 1
            solid, source = shape.solid, shape.solid.source
            has_corners = is_held and isinstance(solid, _WITH_CORNERS)
            if has_corners and not _is_rounded_along(solid, shape.frame):
                solid = as_outline(solid)
            drawn = [
                replace(command, draws=number, source=source)
                for command in _draw(solid, shape.frame, number)
            ]
            if is_held and isinstance(solid, ir.Outline):
                # Before the corners are round, because that makes the lines shorter.
                rounds = [one for one in drawn if one.name == "sketch.fillet"]
                held = [
                    replace(command, source=source)
                    for command in _hold(solid, shape.frame, number)
                ]
                drawn = drawn[: len(drawn) - len(rounds)] + held + rounds
            elif is_held:
                drawn = [_hold_corners(command) for command in drawn]
            commands += drawn
        if not isinstance(one, Placed):
            commands.append(repeat_drawing(one, tuple(range(first, number + 1))))
    return commands


_WITH_CORNERS = (ir.Rectangle, ir.Slot, ir.RegularPolygon)
"""What becomes an outline when a sketch follows parameters."""


def _hold(shape: ir.Outline, frame: Frame, number: int) -> list[Command]:
    """Fix the points of an outline that follow nothing.

    A point with a formula stays where that says. The others are free in SolidCraft, so
    they would go along with it.

    ---
    architecture: [ARCH-PARAMETER-01]
    probes: [PROBE-PARAMETER-01]
    """
    placed = segments(shape, frame)
    free = [
        f"{_segment_id(number, index)}.end"
        for index, one in enumerate(placed, 1)
        if not follows(one.end)
    ]
    commands = []
    for index, one in enumerate(placed, 1):
        if one.through and not follows(one.through):
            name = f"through{number}_{index}"
            halfway = {"point": list(one.through), "id": name, "connect": False}
            on_it = {"a": name, "b": _segment_id(number, index)}
            commands.append(Command("sketch.point", halfway))
            commands.append(Command("sketch.constraint.coincident", on_it))
            free.append(name)
    if free:
        fixed = {"entities": free, "fixed": True}
        commands.append(Command("sketch.constraint.fix", fixed))
    return commands


def _hold_corners(command: Command) -> Command:
    """Place the corners of a round rectangle that follow nothing from the origin.

    SolidCraft only fixes a corner of which a coordinate is a formula. The origin of
    the sketch never moves, so such a formula always gives the same number.

    ---
    architecture: [ARCH-PARAMETER-01]
    probes: [PROBE-SKETCH-05]
    """
    if command.name != "sketch.rectangle.rounded":
        return command
    held = {
        end: at if follows(at) else [f"origin.x + ({at[0]!r} mm)", at[1]]
        for end, at in ((end, command.params[end]) for end in ("p0", "p1"))
    }
    return replace(command, params={**command.params, **held})


def _segment_id(number: int, index: int) -> str:
    """Return the id of a segment that we draw; the first one is 1."""
    return f"outline{number}_{index}"


def _is_rounded_along(shape: ir.Node, frame: Frame) -> bool:
    """Tell whether it is a round rectangle that lies along the axes of its sketch.

    SolidCraft has a command for that one. It does not take one that is turned.

    ---
    probes: [PROBE-SKETCH-05]
    """
    if not isinstance(shape, ir.Rectangle) or not shape.radius:
        return False
    x, y, _ = frame.direction((1.0, 0.0, 0.0))
    return not follows((x, y)) and min(abs(x), abs(y)) < _STRAIGHT


_STRAIGHT = 1e-9
"""A direction that leans less than this lies along an axis."""


@singledispatch
def _draw(shape: ir.Node, frame: Frame, number: int) -> list[Command]:
    """Draw one 2D shape on the open sketch; it is the number-th shape on it."""
    raise NotSupportedError(f"SolidCraft cannot draw {type(shape).__name__} yet.")


@_draw.register
def _rectangle(shape: ir.Rectangle, frame, number) -> list[Command]:
    points = [list(point) for point in corners(shape, frame)]
    if _is_rounded_along(shape, frame):
        params = {"p0": points[0], "p1": points[2], "radius": shape.radius}
        return [Command("sketch.rectangle.rounded", params)]
    if shape.radius:
        return _outline(rounded(shape), frame, number)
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
    ids = [_segment_id(number, index) for index in range(1, len(placed) + 1)]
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
