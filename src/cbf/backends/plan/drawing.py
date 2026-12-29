"""Split a 2D shape into drawings that fit in one sketch.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
"""

from dataclasses import replace

from cbf import ir
from cbf.backends.plan.layouts import Layout, Place
from cbf.backends.plan.parts import (
    Combined,
    Drawing,
    Part,
    Patterned,
    Placed,
    Repeated,
)
from cbf.ir import Frame

_MOST_COPIES = 500
"""The programs do not repeat a shape more often than this on a sketch."""


def draw(area: Part, whole: Placed) -> Part:
    """Cut a hole from the solid instead of from the sketch.

    Then it does not matter whether the hole crosses the outline, and the CAD program
    does the work that it is made for.

    ---
    rules: [SKETCH-02]
    """
    if shapes := _joined(area):
        drawing = Drawing(shapes, whole.solid)
        return Placed(drawing, whole.frame)
    if isinstance(area, Patterned):
        return draw(write_out(area), whole)
    together = tuple(shape for tool in area.tools for shape in _joined(tool))
    tools = [draw(tool, whole) for tool in area.tools if not _joined(tool)]
    if together:
        drawing = Drawing(tuple(dict.fromkeys(together)), whole.solid)
        tools.insert(0, Placed(drawing, whole.frame))
    base = draw(area.base, whole)
    return Combined(area.operation, base, tuple(tools), area.source)


def write_out(area: Part) -> Part:
    """Replace a pattern of 2D shapes by all its copies, so that each of them is drawn.

    ---
    architecture: [ARCH-PATTERN-01]
    """
    match area:
        case Combined(operation, base, tools, source):
            tools = tuple(write_out(tool) for tool in tools)
            return Combined(operation, write_out(base), tools, source)
        case Patterned(base, layout):
            base = write_out(base)
            first, *copies = (_put(base, layout, place) for place in layout.places)
            return Combined("join", first, tuple(copies))
    return area


def _put(area: Part, layout: Layout, place: Place) -> Part:
    """Return the copy of a 2D shape at one place."""
    if isinstance(area, Placed):
        return replace(area, frame=layout.put(area.frame, place))
    tools = tuple(_put(tool, layout, place) for tool in area.tools)
    return replace(area, base=_put(area.base, layout, place), tools=tools)


def corners(shape: ir.Rectangle, frame: Frame) -> list[tuple[float, float]]:
    """Return the corners of a rectangle on its sketch, counterclockwise."""
    x, y = shape.length / 2, shape.width / 2
    places = (-x, -y), (x, -y), (x, y), (-x, y)
    return [frame.point((*place, 0.0))[:2] for place in places]


def segments(shape: ir.Outline, frame: Frame) -> list[ir.Segment]:
    """Return the segments of an outline with their points on its sketch."""
    placed = []
    for one in shape.segments:
        through = one.through and frame.point((*one.through, 0.0))[:2]
        end = frame.point((*one.end, 0.0))[:2]
        placed.append(replace(one, end=end, through=through))
    return placed


def _joined(area: Part) -> tuple[Placed | Repeated, ...]:
    """Return the 2D shapes when they are only joined; otherwise nothing."""
    if isinstance(area, Placed):
        return (area,)
    if isinstance(area, Patterned):
        return _repeated(area)
    parts = [_joined(part) for part in (area.base, *area.tools)]
    if area.operation != "join" or not all(parts):
        return ()
    return tuple(dict.fromkeys(shape for part in parts for shape in part))


def _repeated(pattern: Patterned) -> tuple[Placed | Repeated, ...]:
    """Keep a pattern of joined shapes, so that the CAD program makes the copies.

    A pattern inside a pattern is written out, because not every program can repeat
    copies on a sketch. So is one with places that are left out: no program does that
    on a sketch.

    ---
    architecture: [ARCH-PATTERN-01]
    probes: [PROBE-PATTERN-03, PROBE-PATTERN-04]
    """
    shapes = _joined(write_out(pattern.base))
    if pattern.layout.skip or len(pattern.layout.places) > _MOST_COPIES:
        return _joined(write_out(pattern))
    return (Repeated(shapes, pattern.layout, pattern.source),) if shapes else ()
