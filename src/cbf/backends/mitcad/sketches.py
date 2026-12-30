"""How MitCAD draws a sketch and makes a solid of it.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
probes: [PROBE-SKETCH-04, PROBE-OUTLINE-02, PROBE-SHAPE-02]
complexity: medium
reason: A list of separate shapes, each easy to follow.
"""

from collections.abc import Callable
from dataclasses import replace
from functools import singledispatch
from itertools import count
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.mitcad.following import (
    AXES,
    axis_line,
    hold,
    radians,
    sketch_on,
)
from cbf.backends.mitcad.letters import FONT, outlines
from cbf.backends.mitcad.patterns import repeat_drawing
from cbf.backends.parameters import follows
from cbf.backends.plan import (
    Drawing,
    Flip,
    Placed,
    Repeated,
    angle,
    as_outline,
    corners,
    goes_up,
    long_axis,
    rounded,
    segments,
    slot_centers,
)
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame
from cbf.ir.linked import value_of


def sweep(drawing: Drawing, frame: Frame, uid: str) -> dict[str, Any]:
    """Make a solid of the last sketch; its areas are only known when it is drawn."""
    match drawing.swept:
        case ir.Extrude(height=height):
            extent = {"type": "distance", "distance": height}
            way = {"type": "extrude", "extent": extent, "flip": False}
        case ir.Through(both=both):
            extent = {"type": "through_all", "both_sides": both}
            way = {"type": "extrude", "extent": extent, "flip": not goes_up(frame)}
        case ir.Revolve(axis=axis):
            along = (1.0, 0.0, 0.0) if axis == "x" else (0.0, 1.0, 0.0)
            direction = list(frame.direction(along))
            line: dict[str, Any] = {
                "origin": list(frame.origin),
                "direction": direction,
            }
            if follows(frame.origin):  # Then the sketch has a line for its axis.
                line = {"sketch": uid, "curve": AXES[axis]}
            way = {"type": "revolve", "extent": {"type": "full"}, "axis": line}
    return {**way, "profiles": "all"}


def loft(first: str, second: str) -> dict[str, Any]:
    """Go from one sketch to another; their areas are only known when they are drawn.

    MitCAD can make one face of lines and arcs that run on into each other. It then
    follows their length, which gives another solid than the drawing asks for.

    ---
    probes: [PROBE-LOFT-02]
    """
    sections = [{"type": "profile", "sketch": uid} for uid in (first, second)]
    return {"type": "loft", "sections": sections, "tangent_edges": "keep"}


def sketch(
    drawing: Drawing,
    plane: dict[str, Any] | str,
    uid: str,
    moves: tuple[float, float],
) -> list[Command]:
    """Draw every shape of a drawing in one sketch.

    The sketch begins with the points and the simple shapes, under ids that we choose.
    The segments of an outline follow one by one, because only MitCAD can calculate an
    arc through a point, and a round corner. It chooses the ids of those curves. A
    pattern comes right after its shapes.

    `moves` is how far the origin of the drawing is from that of the plane.
    """
    entities, curves = _draw_all(drawing, uid, moves, _draw)
    is_held = follows(entities) or any(follows(one.params) for one in curves)
    if is_held:
        entities, curves = _draw_all(drawing, uid, moves, _draw_held)
    has_moved = follows(moves)
    for axis in _axes_in(drawing, is_fixed=not has_moved and isinstance(plane, dict)):
        entities += axis_line(axis, moves)
    definition = sketch_on(plane, entities)
    params = {"uid": uid, "def": hold(definition) if is_held else definition}
    source = drawing.swept.source
    return [Command("add_feature", params, source=source), *curves]


def _axes_in(drawing: Drawing, is_fixed: bool) -> list[str]:
    """Return the axes that a sketch needs as a line, because it follows a parameter."""
    if is_fixed:
        return []
    axes = [
        one.layout.sketch_axis
        for one in drawing.shapes
        if isinstance(one, Repeated) and isinstance(one.layout, Flip)
    ]
    if isinstance(drawing.swept, ir.Revolve):
        axes.append(drawing.swept.axis)
    return sorted(set(axes))


def _draw_all(
    drawing: Drawing, uid: str, moves: tuple[float, float], draw: Callable[..., Any]
) -> "_Drawn":
    entities: list[dict[str, Any]] = []
    curves: list[Command] = []
    numbers, shapes = count(1), count(1)
    moved = Frame().moved((*moves, 0.0))
    for one in drawing.shapes:
        ids, known = [], []
        for shape in (one,) if isinstance(one, Placed) else one.shapes:
            ids.append(next(shapes))
            drawn, after = draw(shape.solid, moved.inside(shape.frame), numbers, uid)
            entities += drawn
            known += [item["id"] for item in drawn if item["type"] != "point"]
            details = {"draws": ids[-1], "source": shape.solid.source}
            curves += [replace(command, **details) for command in after]
        if not isinstance(one, Placed):
            curves.append(repeat_drawing(one, uid, known, tuple(ids), moves))
    return entities, curves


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


def _draw_held(shape: ir.Node, frame: Frame, numbers: count, sketch: str) -> _Drawn:
    """Draw a shape that follows parameters, with only points that can be held.

    ---
    architecture: [ARCH-PARAMETER-01]
    """
    match shape:
        case ir.Slot() | ir.RegularPolygon():
            shape = as_outline(shape)
        case ir.Rectangle(radius=radius) if radius:
            shape = rounded(shape)
        case ir.Ellipse():
            end, other = long_axis(shape, frame)
            center, major = _points([frame.origin[:2], end], numbers)
            ellipse = {"center": center["id"], "major": major["id"]}
            ellipse |= {"type": "ellipse", "minor_radius": other}
            return [center, major, {"id": f"c{next(numbers)}", **ellipse}], []
    if not isinstance(shape, ir.Outline):
        return _draw(shape, frame, numbers, sketch)
    points, commands = _outline(shape, frame, numbers, sketch)
    held = []
    for command in commands:
        held.append(command)
        if through := command.params.get("through"):
            (halfway,) = _points([through], numbers)
            points.append(halfway)
            plain = {**command.params, "through": [value_of(one) for one in through]}
            held[-1] = replace(command, params=plain)
            # The arc has no id yet, so the builder fills that in.
            on_it = {"type": "coincident", "point": halfway["id"], "entity": None}
            params = {"sketch": sketch, "constraint": on_it}
            held.append(Command("sketch.add_constraint", params))
    return points, held


@_draw.register
def _rectangle(shape: ir.Rectangle, frame, numbers, sketch) -> _Drawn:
    if shape.radius:
        return _outline(rounded(shape), frame, numbers, sketch)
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
def _slot(shape: ir.Slot, frame, numbers, sketch) -> _Drawn:
    start, end = (list(center) for center in slot_centers(shape, frame))
    ends = {"mode": "center_to_center", "a": start, "b": end}
    params = {"sketch": sketch, **ends, "width": shape.width}
    return [], [Command("sketch.slot", params)]


@_draw.register
def _ellipse(shape: ir.Ellipse, frame, numbers, sketch) -> _Drawn:
    end, other = long_axis(shape, frame)
    params = {"sketch": sketch, "center": list(frame.origin[:2]), "major": list(end)}
    return [], [Command("sketch.ellipse", {**params, "minor_radius": other})]


@_draw.register
def _polygon(shape: ir.RegularPolygon, frame, numbers, sketch) -> _Drawn:
    """Draw it around a circle; `vertex` is then the middle of a side."""
    side = frame.point((0.0, -shape.across_flats / 2, 0.0))[:2]
    params = {"sketch": sketch, "center": list(frame.origin[:2]), "vertex": list(side)}
    params |= {"sides": shape.sides, "inscribed": False}
    return [], [Command("sketch.polygon", params)]


@_draw.register
def _text(shape: ir.Text, frame, numbers, sketch) -> _Drawn:
    """Draw letters that are as high and as wide as SolidCraft makes them.

    MitCAD can move letters closer together, and begins at the first ink. SolidCraft
    does neither, so both are switched off.

    ---
    probes: [PROBE-TEXT-02]
    """
    params = {
        "sketch": sketch,
        "text": shape.text,
        "at": list(frame.origin[:2]),
        "height": shape.height,
        "cap_height": True,
        "angle": radians(angle(frame)),
        "align": shape.align,
        "valign": "middle",
        "pen_align": True,
        "no_kerning": True,
        "font": shape.font or FONT,
        "bold": shape.bold,
    }
    if not shape.font:
        params["glyphs"] = outlines(shape)
    return [], [Command("sketch.add_text", params)]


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
