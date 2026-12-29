"""Find the placed shapes that the author means with the faces of an edge.

---
architecture: [ARCH-EDGE-01, ARCH-PATTERN-01]
complexity: high
reason: One function has a case for every kind of node.
"""

from collections.abc import Iterator
from dataclasses import replace

from cbf import ir
from cbf.backends.plan.layouts import Flip, spread
from cbf.backends.plan.parts import (
    ChosenFace,
    Drilled,
    Finished,
    Hollow,
    Part,
    Placed,
    PlacedEdges,
)
from cbf.errors import InvalidModelError
from cbf.ir import Frame

type Use = tuple[tuple[ir.Node, ...], tuple[Placed, ...]]
"""What an author can call a basic shape, and its place. In a pattern it has more."""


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


def hollow(node: ir.Shell, base: Part, frame: Frame) -> Hollow:
    """Look up which placed shapes the open faces belong to.

    ---
    architecture: [ARCH-SHELL-01]
    """
    uses = list(_uses(node.child, frame))
    try:
        faces = tuple(_place_face(face, uses) for face in node.open)
    except InvalidModelError as error:
        raise InvalidModelError(f"{node.source}: open {error}") from error
    return Hollow(base, node.thickness, faces, node.source)


def drill(node: ir.Hole, base: Part, frame: Frame) -> Drilled:
    """Look up which placed shape the chosen face belongs to, and where the holes are.

    In a mirror image the plane is turned back to a real one, and the points with it.

    ---
    architecture: [ARCH-HOLE-01]
    """
    try:
        face = _place_face(node.face, list(_uses(node.child, frame)))
    except InvalidModelError as error:
        raise InvalidModelError(f"{node.source}: hole {error}") from error
    if node.thread:  # Only here, because a thread is in mm and the model may not be.
        try:
            node.check_head(node.thread.diameter)
        except InvalidModelError as error:
            raise InvalidModelError(f"{node.source}: {error}") from error
    plane, points = frame.inside(node.place), node.points
    if plane.is_mirrored:
        plane, points = plane.flipped("x"), tuple((-x, y) for x, y in points)
    way = (node.diameter, node.depth, node.head, node.bottom, node.thread)
    return Drilled(base, face, plane, points, *way, node.source)


def _place_face(face: ir.Face, uses: list[Use]) -> ChosenFace:
    """Find the one place where a shape is used; two places would be a guess.

    The places of a pattern count as one, because the author names them together.
    """
    found = {shapes for names, shapes in uses if face.shape in names}
    if not found:
        raise InvalidModelError(
            "names a shape that is not in this solid, or not at that place."
        )
    if len(found) > 1:
        raise InvalidModelError(
            f"names a shape that is at {len(found)} places in this solid. Choose the "
            "edges before you copy it."
        )
    rounds = _is_finished(face.shape)
    return ChosenFace(found.pop(), face.side, rounds, face.is_inside)


def _is_finished(node: ir.Node) -> bool:
    """Tell whether a basic shape has round or cut off edges, wherever it is."""
    passed = ir.Move | ir.Rotate | ir.Pattern | ir.Mirror | ir.Hole | ir.Shell
    while isinstance(node, passed):
        node = node.child
    return isinstance(node, ir.Fillet | ir.Chamfer)


def _uses(
    node: ir.Node, frame: Frame, names: tuple[ir.Node, ...] = ()
) -> Iterator[Use]:
    """Give every basic shape in a solid, with the nodes that an author can call it."""
    names = names or _same_place(node)
    match node:
        case ir.Move(child, offset):
            yield from _uses(child, frame.moved(offset), names)
        case ir.Rotate(child, angles, pivot):
            yield from _uses(child, frame.rotated(angles, pivot), names)
        case ir.Place(child, inner):
            yield from _uses(child, frame.inside(inner), names)
        case ir.Mirror(child, plane):
            flip = Flip(frame.inside(plane))
            for own, shapes in _uses(child, frame):
                same = tuple(replace(node, child=name) for name in own)
                there = (
                    replace(one, frame=flip.put(one.frame, (1,))) for one in shapes
                )
                yield names if child in own else same, tuple(there)
        case ir.Pattern(child, layout):
            for own, shapes in _uses_in_pattern(child, layout, frame):
                same = tuple(ir.Pattern(name, layout) for name in own)
                yield names if child in own else same, shapes
        case ir.Fillet() | ir.Chamfer() | ir.Hole() | ir.Shell():
            yield from _uses(node.child, frame, names)
        case ir.Join(one, other) | ir.Cut(one, other) | ir.Intersect(one, other):
            yield from _uses(one, frame)
            yield from _uses(other, frame)
        case ir.Basic():
            yield names, (Placed(node, frame),)


def _uses_in_pattern(child: ir.Node, layout: ir.Layout, frame: Frame) -> Iterator[Use]:
    """Give every basic shape in a pattern, with its places in all copies."""
    pieces = spread(layout, frame)
    uses = (_uses(child, first) for first, _ in pieces)
    for same_shape in zip(*uses, strict=True):
        shapes = [
            Placed(shape.solid, copies.put(shape.frame, place))
            for (_, copies), (_, begins) in zip(pieces, same_shape, strict=True)
            for place in copies.places
            for shape in begins
        ]
        yield same_shape[0][0], tuple(shapes)


def _same_place(node: ir.Node) -> tuple[ir.Node, ...]:
    """Return a shape as it is now, and as it was before a finish, hole or shell."""
    match node:
        case ir.Fillet() | ir.Chamfer() | ir.Hole() | ir.Shell():
            return (node, *_same_place(node.child))
        case ir.Mirror(child):
            return tuple(replace(node, child=name) for name in _same_place(child))
        case ir.Pattern(child, layout):
            return tuple(ir.Pattern(name, layout) for name in _same_place(child))
    return (node,)
