"""Find the placed shapes that the author means with the faces of an edge.

---
architecture: [ARCH-EDGE-01]
complexity: medium
reason: One function has a case for every kind of node.
"""

from collections.abc import Iterator

from cbf import ir
from cbf.backends.plan.parts import Finished, Part, Placed, PlacedEdges, PlacedFace
from cbf.errors import InvalidModelError
from cbf.ir import Frame


def finish(node: ir.Fillet | ir.Chamfer, base: Part, frame: Frame) -> Finished:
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
        base,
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
