"""Give every basic shape its final position.

---
architecture:
  - ARCH-PLAN-01
  - ARCH-CUT-01
  - ARCH-COMBINE-01
  - ARCH-PATTERN-01
  - ARCH-MIRROR-01
  - ARCH-THROUGH-01
complexity: high
reason: One function has a case for every kind of node.
"""

from dataclasses import replace

from cbf import ir
from cbf.backends.plan.drawing import draw, loft
from cbf.backends.plan.faces import drill, finish, hollow, tilt
from cbf.backends.plan.following import can_change, is_plain_cut, is_plain_tool
from cbf.backends.plan.layouts import Flip, grows, spread
from cbf.backends.plan.openings import open_apart, open_up
from cbf.backends.plan.parts import (
    Again,
    Combined,
    Halved,
    Mirrored,
    Operation,
    Part,
    Patterned,
    Placed,
    Scaled,
    Step,
)
from cbf.backends.plan.scaling import after, stretch
from cbf.errors import NotSupportedError
from cbf.ir import Frame, Source


def place(
    node: ir.Node, frame: Frame | None = None, steps: tuple[ir.Node, ...] = ()
) -> Part:
    """Push every move and rotation down to the basic shapes.

    Moving a combined shape is the same as moving all of its parts, so no
    separate move is left in the result. Each of `steps` stays a step of its own,
    because it is repeated later.
    """
    frame = frame or Frame()
    if isinstance(node, ir.Repeat):
        return _repeat_steps(node, frame, steps)
    if steps:
        return _place_steps(node, frame, steps)
    match node:
        case ir.Move(child, offset):
            return place(child, frame.moved(offset))
        case ir.Rotate(child, angles, pivot):
            return place(child, frame.rotated(angles, pivot))
        case ir.Pattern():
            return _repeat(node, frame)
        case ir.Mirror(child, plane, source):
            image = place(child, frame.mirrored(plane))
            layout = Flip(frame.inside(plane))
            return Mirrored(place(child, frame), layout, image, source)
        case ir.Scale():
            first, how = stretch(node, frame)
            return Scaled(after(place(node.child, first), how), how, node.source)
        case ir.Split(child, plane, is_positive, source):
            lies = frame.inside(plane)
            normal = lies.direction((0.0, 0.0, 1.0))
            base = place(child, frame)
            return Halved(base, lies.origin, normal, is_positive, source)
        case ir.Fillet() | ir.Chamfer() | ir.Shell() | ir.Draft() | ir.Hole():
            return _change(node, frame)
        case ir.Join(first, second, source):
            return _combine("join", place(first, frame), place(second, frame), source)
        case ir.Cut(base, tool, source):
            first, second = place(base, frame), place(tool, frame)
            opened = open_up(first, second, source)
            return opened or _combine("cut", first, second, source)
        case ir.Intersect(first, second, source):
            return Combined(
                "intersect", place(first, frame), _pieces(place(second, frame)), source
            )
        case ir.Place(child, inner):
            return place(child, frame.inside(inner))
        case ir.Loft(profile, end):
            return loft(place(profile), place(end), Placed(node, frame))
        case ir.Swept(profile):
            return draw(place(profile), Placed(node, frame))
        case ir.Basic() | ir.Flat():
            return Placed(node, frame)
    raise NotSupportedError(f"No placement for {type(node).__name__}.")


def _place_steps(node: ir.Node, frame: Frame, steps: tuple[ir.Node, ...]) -> Part:
    """Place a solid, and keep the steps apart that are repeated later.

    ---
    architecture: [ARCH-PATTERN-01]
    """
    match node:
        case ir.Join(first, tool) | ir.Cut(first, tool):
            is_step = node in steps
            base, other = place(first, frame, steps), place(tool, frame)
            is_cut = isinstance(node, ir.Cut)
            open_it = open_apart if is_step else open_up
            if is_cut and (opened := open_it(base, other, node.source)):
                return Step(opened, node) if is_step else opened
            kind: Operation = "cut" if is_cut else "join"
            if not is_step:
                return _combine(kind, base, other, node.source)
            return Step(Combined(kind, base, _pieces(other), node.source), node)
        case ir.Fillet() | ir.Chamfer() | ir.Shell() | ir.Draft() | ir.Hole():
            made = _change(node, frame, steps)
            return Step(made, node) if node in steps else made
    return place(node, frame)


def _repeat_steps(node: ir.Repeat, frame: Frame, steps: tuple[ir.Node, ...]) -> Part:
    """Place a solid, and let the program repeat some of its steps.

    ---
    rules: [PATTERN-07]
    architecture: [ARCH-PATTERN-01]
    """
    base = place(node.child, frame, (*node.steps, *steps))
    ((_, layout),) = spread(node.layout, frame)  # The first one is there already.
    if len(layout.places) == 1 and not grows(layout):
        return base
    kind: Operation = "join" if isinstance(node.steps[0], ir.Join) else "cut"
    again = Again(base, node.steps, kind, layout, node.source)
    return Step(again, node) if node in steps else again


def _change(node: ir.Node, frame: Frame, steps: tuple[ir.Node, ...] = ()) -> Part:
    """Place a solid, and then what is done to its faces or edges."""
    base = place(node.child, frame, steps)
    match node:
        case ir.Shell():
            return hollow(node, base, frame)
        case ir.Draft():
            return tilt(node, base, frame)
        case ir.Hole():
            return drill(node, base, frame)
    return finish(node, base, frame)


def _repeat(node: ir.Pattern, frame: Frame) -> Part:
    """Keep a pattern as one part, so that a CAD program can use its own command.

    ---
    architecture: [ARCH-PATTERN-01]
    """
    pieces: list[Part] = []
    for first, layout in spread(node.layout, frame):
        base = place(node.child, first)
        is_alone = len(layout.places) == 1 and not grows(layout)
        pieces.append(base if is_alone else Patterned(base, layout, node.source))
    if len(pieces) == 1:
        return pieces[0]
    return Combined("join", pieces[0], tuple(pieces[1:]), node.source)


def _combine(
    operation: Operation, base: Part, tool: Part, source: Source | None = None
) -> Part:
    """Add a tool. A join continues an earlier one.

    So does a cut, unless it can be a step of its own, as in CAD.

    ---
    architecture: [ARCH-CUT-01]
    """
    if isinstance(tool, Mirrored):
        if operation == "join" and tool.base == base:
            return _both(tool)
        if found := _with_image(operation, base, tool, source):
            return found
    tools = _pieces(tool)
    is_next = isinstance(base, Combined) and base.operation == operation
    is_apart = is_plain_cut(base) and is_plain_tool(tools) and not can_change(tool)
    if is_next and not is_apart:
        return Combined(operation, base.base, base.tools + tools, source)
    return Combined(operation, base, tools, source)


def _with_image(
    operation: Operation, base: Part, image: Mirrored, source: Source | None
) -> Part | None:
    """Let the step that used a shape use its image too, or return None.

    An earlier cut counts as well, because the order of cuts makes no difference.

    ---
    architecture: [ARCH-MIRROR-01]
    """
    if not isinstance(base, Combined) or base.operation != operation:
        return None
    pieces = _pieces(image.base)
    if all(piece in base.tools for piece in pieces):
        others = tuple(one for one in base.tools if one not in pieces)
        return Combined(operation, base.base, (*others, _both(image)), source)
    earlier = operation == "cut" and _with_image(operation, base.base, image, source)
    return replace(base, base=earlier) if earlier else None


def _both(image: Mirrored) -> Patterned:
    """Return a shape that is used together with its image, so nothing is made twice.

    ---
    architecture: [ARCH-MIRROR-01]
    """
    return Patterned(image.base, image.layout, image.source, image.image)


def _pieces(tool: Part) -> tuple[Part, ...]:
    """Use the shapes of a joined tool directly, because tools count as one."""
    if isinstance(tool, Combined) and tool.operation == "join":
        return (tool.base, *tool.tools)
    return (tool,)
