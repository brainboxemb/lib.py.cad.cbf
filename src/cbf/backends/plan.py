"""Decide where every shape goes and what is combined at once.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01, ARCH-COMBINE-01, ARCH-EDGE-01]
"""

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Literal

from cbf import ir
from cbf.errors import InvalidModelError, NotSupportedError
from cbf.ir import Source
from cbf.ir.frame import Frame

type Operation = Literal["join", "cut", "intersect"]


@dataclass(frozen=True)
class Placed:
    """One basic shape with its final position."""

    solid: "ir.Basic | ir.Flat | Drawing"
    frame: Frame
    part_of: "Placed | None" = None
    """For a drawing: the whole extrude, when a sketch takes more than one drawing."""

    @property
    def named(self) -> "Placed":
        """The shape whose faces the author can name."""
        return self.part_of or self


@dataclass(frozen=True)
class Drawing:
    """2D shapes that a CAD program can draw in one sketch, and give a height.

    Together they are one area. The program finds that area, also when they cross.
    """

    shapes: tuple[Placed, ...]
    height: float


@dataclass(frozen=True)
class Combined:
    """A base and all tools that work on it in one go.

    The tools count as one shape: a cut removes all of them, and an intersection
    keeps what the base shares with any of them.
    """

    operation: Operation
    base: "Part"
    tools: tuple["Part", ...]
    source: Source | None = field(default=None, compare=False)
    """The line in the model, for a cut or an intersection."""


@dataclass(frozen=True)
class PlacedFace:
    """One side of a basic shape in its final position."""

    shape: Placed
    side: str
    with_rounds: bool = False
    """Whether faces that a fillet or a chamfer made between its faces count too."""


@dataclass(frozen=True)
class PlacedEdges:
    """The faces of one choice of edges; see ir.Edges."""

    pairs: tuple[tuple[PlacedFace, ...], ...]
    text: str = field(default="", compare=False)


@dataclass(frozen=True)
class Finished:
    """A base of which some edges are rounded or cut off."""

    operation: Literal["fillet", "chamfer"]
    base: "Part"
    size: float
    edges: tuple[PlacedEdges, ...]
    tangent_chain: bool
    source: Source = field(compare=False)


type Part = Placed | Combined | Finished


def place(node: ir.Node, frame: Frame | None = None) -> Part:
    """Push every move and rotation down to the basic shapes.

    Moving a combined shape is the same as moving all of its parts, so no
    separate move is left in the result.
    """
    frame = frame or Frame()
    match node:
        case ir.Move(child, offset):
            return place(child, frame.moved(offset))
        case ir.Rotate(child, angles, pivot):
            return place(child, frame.rotated(angles, pivot))
        case ir.Fillet() | ir.Chamfer():
            return _finish(node, frame)
        case ir.Join(first, second):
            return _combine("join", place(first, frame), place(second, frame))
        case ir.Cut(base, tool, source):
            return _combine("cut", place(base, frame), place(tool, frame), source)
        case ir.Intersect(first, second, source):
            return Combined(
                "intersect", place(first, frame), _pieces(place(second, frame)), source
            )
        case ir.Place(child, inner):
            return place(child, frame.inside(inner))
        case ir.Extrude(profile, _):
            return _draw(place(profile), Placed(node, frame))
        case ir.Basic() | ir.Flat():
            return Placed(node, frame)
    raise NotSupportedError(f"No placement for {type(node).__name__}.")


def _combine(
    operation: Operation, base: Part, tool: Part, source: Source | None = None
) -> Combined:
    """Add a tool; a join or cut continues an earlier one of the same kind."""
    tools = _pieces(tool)
    if isinstance(base, Combined) and base.operation == operation:
        return Combined(operation, base.base, base.tools + tools, source)
    return Combined(operation, base, tools, source)


def _pieces(tool: Part) -> tuple[Part, ...]:
    """Use the shapes of a joined tool directly, because tools count as one."""
    if isinstance(tool, Combined) and tool.operation == "join":
        return (tool.base, *tool.tools)
    return (tool,)


def _draw(area: Part, whole: Placed) -> Part:
    """Cut a hole from the solid instead of from the sketch.

    Then it does not matter whether the hole crosses the outline, and the CAD program
    does the work that it is made for.

    ---
    rules: [SKETCH-02]
    """
    if shapes := _joined(area):
        drawing = Drawing(shapes, whole.solid.height)
        return Placed(drawing, whole.frame, whole)
    together = tuple(shape for tool in area.tools for shape in _joined(tool))
    tools = [_draw(tool, whole) for tool in area.tools if not _joined(tool)]
    if together:
        drawing = Drawing(tuple(dict.fromkeys(together)), whole.solid.height)
        tools.insert(0, Placed(drawing, whole.frame, whole))
    base = _draw(area.base, whole)
    return Combined(area.operation, base, tuple(tools), area.source)


def corners(shape: ir.Rectangle, frame: Frame) -> list[tuple[float, float]]:
    """Return the corners of a rectangle on its sketch, counterclockwise."""
    x, y = shape.length / 2, shape.width / 2
    places = (-x, -y), (x, -y), (x, y), (-x, y)
    return [frame.point((*place, 0.0))[:2] for place in places]


def _joined(area: Part) -> tuple[Placed, ...]:
    """Return the 2D shapes when they are only joined; otherwise nothing."""
    if isinstance(area, Placed):
        return (area,)
    parts = [_joined(part) for part in (area.base, *area.tools)]
    if area.operation != "join" or not all(parts):
        return ()
    return tuple(dict.fromkeys(shape for part in parts for shape in part))


def _finish(node: ir.Fillet | ir.Chamfer, frame: Frame) -> Finished:
    """Look up which placed shapes the chosen faces belong to."""
    uses = list(_uses(node.child, frame))
    edges = []
    for choice in node.edges:
        try:
            pairs = tuple(
                tuple(_place_face(face, uses) for face in pair if face)
                for pair in choice.pairs
            )
        except InvalidModelError as error:
            raise InvalidModelError(f"{node.source}: {choice.text} {error}") from error
        edges.append(PlacedEdges(pairs, choice.text))
    is_fillet = isinstance(node, ir.Fillet)
    return Finished(
        "fillet" if is_fillet else "chamfer",
        place(node.child, frame),
        node.radius if is_fillet else node.distance,
        tuple(edges),
        node.tangent_chain,
        node.source,
    )


def _place_face(
    face: ir.Face, uses: list[tuple[tuple[ir.Node, ...], Placed]]
) -> PlacedFace:
    """Find the one place where a shape is used; two places would be a guess."""
    found = {shape for names, shape in uses if face.shape in names}
    if not found:
        raise InvalidModelError(
            "names a shape that is not in this solid, or not at that place."
        )
    if len(found) > 1:
        raise InvalidModelError(
            f"names a shape that is at {len(found)} places in this solid. Choose the "
            "edges before you copy it."
        )
    return PlacedFace(found.pop(), face.side, _is_finished(face.shape))


def _is_finished(node: ir.Node) -> bool:
    """Tell whether a basic shape has round or cut off edges, wherever it is."""
    while isinstance(node, ir.Move | ir.Rotate):
        node = node.child
    return isinstance(node, ir.Fillet | ir.Chamfer)


def _uses(
    node: ir.Node, frame: Frame, names: tuple[ir.Node, ...] = ()
) -> Iterator[tuple[tuple[ir.Node, ...], Placed]]:
    """Give every basic shape in a solid, with the nodes that an author can call it."""
    names = names or _same_place(node)
    match node:
        case ir.Move(child, offset):
            yield from _uses(child, frame.moved(offset), names)
        case ir.Rotate(child, angles, pivot):
            yield from _uses(child, frame.rotated(angles, pivot), names)
        case ir.Place(child, inner):
            yield from _uses(child, frame.inside(inner), names)
        case ir.Fillet() | ir.Chamfer():
            yield from _uses(node.child, frame, names)
        case ir.Join(one, other) | ir.Cut(one, other) | ir.Intersect(one, other):
            yield from _uses(one, frame)
            yield from _uses(other, frame)
        case ir.Basic():
            yield names, Placed(node, frame)


def _same_place(node: ir.Node) -> tuple[ir.Node, ...]:
    """Return a shape as it is now, and as it was before its fillets and chamfers."""
    nodes = [node]
    while isinstance(nodes[-1], ir.Fillet | ir.Chamfer):
        nodes.append(nodes[-1].child)
    return tuple(nodes)
