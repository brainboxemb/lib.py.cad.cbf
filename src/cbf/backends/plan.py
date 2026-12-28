"""Decide where every shape goes and what is combined at once.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01, ARCH-COMBINE-01, ARCH-EDGE-01]
"""

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Literal

from cbf import ir
from cbf.backends.frame import Frame
from cbf.errors import InvalidModelError, NotSupportedError
from cbf.ir import Source

type Operation = Literal["join", "cut", "intersect"]


@dataclass(frozen=True)
class Placed:
    """One basic shape with its final position."""

    solid: ir.Basic
    frame: Frame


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
        case ir.Basic():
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


def shapes_in(part: Part, sign: int = 1) -> Iterator[tuple[Placed, int]]:
    """Give every basic shape in a part, with -1 when it takes material away.

    The faces of such a shape look the other way in the result.
    """
    match part:
        case Placed():
            yield part, sign
        case Finished():
            yield from shapes_in(part.base, sign)
        case Combined():
            yield from shapes_in(part.base, sign)
            for tool in part.tools:
                yield from shapes_in(tool, -sign if part.operation == "cut" else sign)
