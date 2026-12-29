"""Split a 2D shape into drawings that fit in one sketch.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
"""

from dataclasses import replace

from cbf import ir
from cbf.backends.plan.parts import (
    Combined,
    Drawing,
    Part,
    Patterned,
    Placed,
    Repeated,
)
from cbf.ir import Frame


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
    together = tuple(shape for tool in area.tools for shape in _joined(tool))
    tools = [draw(tool, whole) for tool in area.tools if not _joined(tool)]
    if together:
        drawing = Drawing(tuple(dict.fromkeys(together)), whole.solid)
        tools.insert(0, Placed(drawing, whole.frame))
    base = draw(area.base, whole)
    return Combined(area.operation, base, tuple(tools), area.source)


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
    """Return the 2D shapes when they are only joined; otherwise nothing.

    A pattern stays a pattern, so that the CAD program makes the copies.

    ---
    architecture: [ARCH-PATTERN-01]
    probes: [PROBE-PATTERN-03, PROBE-PATTERN-04]
    """
    if isinstance(area, Placed):
        return (area,)
    if isinstance(area, Patterned):
        # The frontend refuses a pattern of anything else.
        return (Repeated(_joined(area.base), area.layout, area.source),)
    parts = [_joined(part) for part in (area.base, *area.tools)]
    if area.operation != "join" or not all(parts):
        return ()
    return tuple(dict.fromkeys(shape for part in parts for shape in part))
