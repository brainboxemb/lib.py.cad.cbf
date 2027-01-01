"""Split a 2D shape into drawings that fit in one sketch.

---
architecture: [ARCH-SKETCH-01, ARCH-PATTERN-01, ARCH-TEXT-01]
complexity: medium
reason: It has a function for every way to split a drawing.
"""

import math
from dataclasses import replace

from cbf import ir
from cbf.backends.plan.layouts import Flip, Grid, Ring, refuse_growing
from cbf.backends.plan.parts import (
    Combined,
    Drawing,
    Mirrored,
    Part,
    Patterned,
    Placed,
    Repeated,
)
from cbf.errors import NotSupportedError
from cbf.ir import Frame
from cbf.ir.frame import rotation_matrix
from cbf.ir.linked import Linked, smallest


def draw(area: Part, whole: Placed) -> Part:
    """Cut a hole from the solid instead of from the sketch.

    Then it does not matter whether the hole crosses the outline, and the CAD program
    does the work that it is made for.

    ---
    rules: [SKETCH-02]
    """
    if shapes := _joined(area):
        first, *others = _drawings(shapes, whole)
        return Combined("join", first, tuple(others)) if others else first
    if isinstance(area, Mirrored):
        return draw(area.image, whole)
    if isinstance(area, Patterned):  # A shape with something cut out, and its image.
        area = Combined("join", area.base, (area.image,), area.source)
    together = tuple(shape for tool in area.tools for shape in _joined(tool))
    tools = [draw(tool, whole) for tool in area.tools if not _joined(tool)]
    if together:
        tools = _drawings(tuple(dict.fromkeys(together)), whole) + tools
    base = draw(area.base, whole)
    return Combined(area.operation, base, tuple(tools), area.source)


def _drawings(shapes: tuple[Placed | Repeated, ...], whole: Placed) -> list[Part]:
    """Give every text a sketch of its own, and draw everything else in one.

    A program fills the holes in the letters when it draws something else on them, and
    when it repeats them. So every copy of a text is drawn by itself.

    ---
    architecture: [ARCH-TEXT-01]
    rules: [TEXT-03]
    probes: [PROBE-TEXT-01, PROBE-TEXT-02]
    """
    texts: list[Placed] = []
    others: list[Placed | Repeated] = []
    for one in shapes:
        inside = one.shapes if isinstance(one, Repeated) else (one,)
        letters = [shape for shape in inside if isinstance(shape.solid, ir.Text)]
        rest = tuple(shape for shape in inside if shape not in letters)
        if isinstance(one, Repeated):
            if letters:
                _refuse_moving_text(one)
            places = one.layout.places
            texts += [
                Placed(text.solid, one.layout.put(text.frame, place))
                for place in places
                for text in letters
            ]
            others += [replace(one, shapes=rest)] if rest else []
        else:
            texts += letters
            others += rest
    groups = [tuple(others)] if others else []
    groups += [(text,) for text in dict.fromkeys(texts)]
    return [Placed(Drawing(group, whole.solid), whole.frame) for group in groups]


def _refuse_moving_text(part: Repeated) -> None:
    """Refuse copies of a text that a parameter changes; CBF draws them one by one.

    ---
    rules: [PARAMETER-05]
    """
    refuse_growing(part.layout, "a text", part.source)
    if isinstance(part.layout, Ring) and isinstance(part.layout.turn.angle, Linked):
        raise NotSupportedError(
            f"{part.source}: The angle between copies of a text cannot follow a "
            "parameter. Use cadmath.value(...) for the angle that it has now."
        )


def angle(frame: Frame) -> float:
    """Return how far a shape is turned on its sketch, in degrees."""
    x, y, _ = frame.direction((1.0, 0.0, 0.0))
    return math.degrees(math.atan2(y, x))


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


def as_outline(shape: ir.Rectangle | ir.Slot | ir.RegularPolygon) -> ir.Outline:
    """Return a shape as lines and arcs, so that every point of it is known.

    ---
    architecture: [ARCH-PARAMETER-01]
    """
    if isinstance(shape, ir.Rectangle):
        return rounded(shape)
    if isinstance(shape, ir.Slot):
        (left, _), (right, _) = slot_centers(shape, Frame())
        half = shape.width / 2
        segments = (
            ir.Segment((right, -half)),
            ir.Segment((right, half), through=(shape.length / 2, 0.0)),
            ir.Segment((left, half)),
            ir.Segment((left, -half), through=(-shape.length / 2, 0.0)),
        )
        return ir.Outline(segments, source=shape.source)
    # Its lowest side lies flat, so the first corner is half a side from below.
    turn = math.pi / shape.sides
    angles = [(2 * number + 1) * turn for number in range(shape.sides)]
    radius = shape.across_flats / 2 / math.cos(turn)
    ends = [(radius * math.sin(one), radius * -math.cos(one)) for one in angles]
    return ir.Outline(tuple(map(ir.Segment, ends)), source=shape.source)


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
    return frame.point(end)[:2], smallest(x, y)


def segments(shape: ir.Outline, frame: Frame) -> list[ir.Segment]:
    """Return the segments of an outline with their points on its sketch."""
    placed = []
    for one in shape.segments:
        through = one.through and frame.point((*one.through, 0.0))[:2]
        end = frame.point((*one.end, 0.0))[:2]
        placed.append(replace(one, end=end, through=through))
    return placed


def turned_back(part: Placed) -> Placed:
    """Draw an image on a plane that is no image, for a program that needs that.

    The plane looks the same way, and everything on it is mirrored in place of it.

    ---
    architecture: [ARCH-MIRROR-01]
    """
    if not part.frame.is_mirrored:
        return part
    drawing = part.solid
    flip = Frame().mirrored(Frame(rotation_matrix((0.0, 90.0, 0.0))))
    shapes = tuple(_flipped(one, flip) for one in drawing.shapes)
    return replace(
        part, solid=replace(drawing, shapes=shapes), frame=part.frame.flipped("x")
    )


def _flipped(one: Placed | Repeated, flip: Frame) -> Placed | Repeated:
    """Return the image of a 2D shape on its own sketch."""
    if isinstance(one, Placed):
        if isinstance(one.solid, ir.Text):
            raise NotSupportedError(
                f"{one.solid.source}: This program cannot cut only the image of a text "
                "through everything. Give the text a depth, or cut the text itself too."
            )
        return replace(one, frame=flip.inside(one.frame))
    shapes = tuple(_flipped(shape, flip) for shape in one.shapes)
    match one.layout:
        case Grid(ways, skip):
            steps = (flip.direction(way.step) for way in ways)
            made = (replace(way, step=s) for way, s in zip(ways, steps, strict=True))
            layout = Grid(tuple(made), skip)
        case Ring(turn, axis):  # The copies go around the other way.
            back = turn if turn.is_full else replace(turn, angle=-turn.angle)
            layout = Ring(back, flip.inside(axis).flipped("x"))
        case Flip(plane):
            layout = Flip(flip.inside(plane))
    return replace(one, shapes=shapes, layout=layout)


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
