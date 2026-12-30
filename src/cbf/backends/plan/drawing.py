"""Split a 2D shape into drawings that fit in one sketch.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01]
complexity: medium
reason: It has a function for every way to split a drawing.
"""

from dataclasses import replace

from cbf import ir
from cbf.backends.plan.layouts import Flip
from cbf.backends.plan.parts import (
    Combined,
    Drawing,
    Mirrored,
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
    if isinstance(area, Mirrored):
        return draw(area.image, whole)
    if isinstance(area, Patterned):  # A shape with something cut out, and its image.
        area = Combined("join", area.base, (area.image,), area.source)
    together = tuple(shape for tool in area.tools for shape in _joined(tool))
    tools = [draw(tool, whole) for tool in area.tools if not _joined(tool)]
    if together:
        drawing = Drawing(tuple(dict.fromkeys(together)), whole.solid)
        tools.insert(0, Placed(drawing, whole.frame))
    base = draw(area.base, whole)
    return Combined(area.operation, base, tuple(tools), area.source)


def loft(start: Part, end: Part, whole: Placed) -> Placed:
    """Go from one drawing to another; the frontend allows one shape on each.

    ---
    architecture: [ARCH-TAPER-01]
    """
    drawing = Drawing(_joined(start), whole.solid, _joined(end))
    return Placed(drawing, whole.frame)


def lofted_box(shape: ir.TaperedBox, frame: Frame) -> Placed:
    """Return a tapered box as a loft between two rectangles.

    ---
    architecture: [ARCH-TAPER-01]
    """
    start = ir.Rectangle(shape.length, shape.width, source=shape.source)
    end = ir.Rectangle(shape.top_length, shape.top_width, source=shape.source)
    top = Frame().moved((0.0, 0.0, shape.height))
    whole = ir.Loft(start, end, top, source=shape.source)
    lies = frame.moved((0.0, 0.0, -shape.height / 2))
    return loft(Placed(start, Frame()), Placed(end, Frame()), Placed(whole, lies))


def corners(shape: ir.Rectangle, frame: Frame) -> list[tuple[float, float]]:
    """Return the corners of a rectangle on its sketch, counterclockwise."""
    x, y = shape.length / 2, shape.width / 2
    places = (-x, -y), (x, -y), (x, y), (-x, y)
    return [frame.point((*place, 0.0))[:2] for place in places]


def rounded(shape: ir.Rectangle) -> ir.Outline:
    """Return a rectangle with round corners as four lines, each with a corner to round.

    ---
    architecture: [ARCH-SKETCH-01]
    """
    ends = corners(shape, Frame())
    lines = tuple(ir.Segment(end, radius=shape.radius) for end in ends)
    return ir.Outline(lines, source=shape.source)


def slot_centers(shape: ir.Slot, frame: Frame) -> list[tuple[float, float]]:
    """Return the centers of both round ends on the sketch.

    ---
    rules: [SHAPE-01]
    """
    x = (shape.length - shape.width) / 2
    return [frame.point((end, 0.0, 0.0))[:2] for end in (-x, x)]


def long_axis(shape: ir.Ellipse, frame: Frame) -> tuple[tuple[float, float], float]:
    """Return the end of the longest axis on the sketch, and half of the other axis.

    ---
    rules: [SHAPE-01]
    """
    x, y = shape.length / 2, shape.width / 2
    end = (x, 0.0, 0.0) if x >= y else (0.0, y, 0.0)
    return frame.point(end)[:2], min(x, y)


def segments(shape: ir.Outline, frame: Frame) -> list[ir.Segment]:
    """Return the segments of an outline with their points on its sketch."""
    placed = []
    for one in shape.segments:
        through = one.through and frame.point((*one.through, 0.0))[:2]
        end = frame.point((*one.end, 0.0))[:2]
        placed.append(replace(one, end=end, through=through))
    return placed


def _joined(area: Part, is_repeated: bool = False) -> tuple[Placed | Repeated, ...]:
    """Return the 2D shapes when they are only joined; otherwise nothing.

    A pattern stays a pattern, so that the CAD program makes the copies. What is in a
    pattern is repeated, and must be drawn without a mirror command.

    ---
    architecture: [ARCH-PATTERN-01]
    probes: [PROBE-PATTERN-03, PROBE-PATTERN-04]
    """
    if isinstance(area, Placed):
        return (area,)
    if isinstance(area, Mirrored):
        return _joined(area.image, is_repeated)
    if isinstance(area, Patterned) and isinstance(area.layout, Flip):
        return _with_image(area, is_repeated)
    if isinstance(area, Patterned):
        # The frontend refuses a pattern of anything else.
        return (Repeated(_joined(area.base, True), area.layout, area.source),)
    parts = [_joined(part, is_repeated) for part in (area.base, *area.tools)]
    if area.operation != "join" or not all(parts):
        return ()
    return tuple(dict.fromkeys(shape for part in parts for shape in part))


def _with_image(area: Patterned, is_repeated: bool) -> tuple[Placed | Repeated, ...]:
    """Return 2D shapes and their image; the CAD program makes the image if it can.

    It cannot when a pattern is in between, because then a command would repeat what
    another command made. CBF draws the image itself then, as for a shape that moved.

    ---
    architecture: [ARCH-MIRROR-01]
    probes: [PROBE-MIRROR-03, PROBE-MIRROR-04]
    """
    shapes, image = _joined(area.base, is_repeated), _joined(area.image, is_repeated)
    is_simple = all(isinstance(shape, Placed) for shape in shapes)
    if shapes and is_simple and not is_repeated and area.layout.sketch_axis:
        return (Repeated(shapes, area.layout, area.source),)
    return shapes and tuple(dict.fromkeys(shapes + image))
