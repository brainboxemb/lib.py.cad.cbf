"""Find the placed shapes that the author means with the faces of an edge.

---
architecture: [ARCH-EDGE-01, ARCH-PATTERN-01, ARCH-OWN-01]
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
    Tilted,
)
from cbf.backends.plan.scaling import after, stretch
from cbf.errors import InvalidModelError
from cbf.ir import Frame

type Use = tuple[tuple[ir.Node, ...], tuple[Placed, ...]]
"""What an author can call a basic shape, and its place. In a pattern it has more."""


def finish(node: ir.Fillet | ir.Chamfer, base: Part, frame: Frame) -> Finished:
    """Look up which placed shapes the chosen faces belong to."""
    edges = []
    for choice in node.edges:
        try:
            pairs = tuple(
                tuple(_place_face(face, node.child, frame) for face in pair if face)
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
    try:
        faces = tuple(_place_face(face, node.child, frame) for face in node.open)
    except InvalidModelError as error:
        raise InvalidModelError(f"{node.source}: open {error}") from error
    return Hollow(base, node.thickness, faces, node.source)


def tilt(node: ir.Draft, base: Part, frame: Frame) -> Tilted:
    """Look up which placed shapes the leaning faces belong to.

    ---
    architecture: [ARCH-TAPER-01]
    """
    try:
        faces = tuple(_place_face(face, node.child, frame) for face in node.faces)
    except InvalidModelError as error:
        raise InvalidModelError(f"{node.source}: draft {error}") from error
    return Tilted(base, node.angle, faces, frame.inside(node.fixed), node.source)


def drill(node: ir.Hole, base: Part, frame: Frame) -> Drilled:
    """Look up which placed shape the chosen face belongs to, and where the holes are.

    In a mirror image the plane is turned back to a real one, and the points with it.

    ---
    architecture: [ARCH-HOLE-01]
    """
    try:
        face = _place_face(node.face, node.child, frame)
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
    return Drilled(base, face, plane, points, *way, _bores(node, frame), node.source)


def _bores(node: ir.Hole, frame: Frame) -> tuple[Placed, ...]:
    """Return the wall of every hole of a step, in the order of its points."""
    plane = frame.inside(node.place)
    return tuple(
        Placed(ir.Bore(node), plane.moved((x, y, 0.0))) for x, y in node.points
    )


def _place_face(face: ir.Face, solid: ir.Node, frame: Frame) -> ChosenFace:
    """Find the one place where a shape is used; two places would be a guess.

    The places of a pattern count as one, because the author names them together.
    """
    found = set(_find(face.shape, solid, frame))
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


def _find(shape: ir.Node, solid: ir.Node, frame: Frame) -> list[tuple[Placed, ...]]:
    """Return every place in a solid of what the author calls a shape.

    A shape in an own shape is found in two steps: first the own shape, and then the
    shape in it. So two equal own shapes do not get mixed up.
    """
    own = shape if isinstance(shape, ir.Within) else None
    name = own.whole if own else shape
    return [shapes for names, shapes in _uses(solid, frame, inner=own) if name in names]


def _is_finished(node: ir.Node, made: ir.Node | None = None) -> bool:
    """Tell whether a shape got round or cut off edges, since it was made if given."""
    placed = ir.Move | ir.Rotate | ir.Pattern | ir.Mirror
    passed = placed | ir.Repeat | ir.Hole | ir.Shell | ir.Draft | ir.Scale | ir.Split
    while node != made:
        if isinstance(node, ir.Fillet | ir.Chamfer):
            return True
        if isinstance(node, ir.Within):
            if _is_finished(node.whole, node.made):
                return True
        elif not isinstance(node, passed):
            return False
        node = node.child
    return False


def _uses(
    node: ir.Node,
    frame: Frame,
    names: tuple[ir.Node, ...] = (),
    inner: ir.Within | None = None,
) -> Iterator[Use]:
    """Give every basic shape in a solid, with the nodes that an author can call it.

    With `inner` it gives one shape in every place of that own shape, with the nodes
    that an author can call the own shape.
    """
    names = names or _same_place(node)
    if inner and node == inner.made:
        yield from ((names, shapes) for shapes in _find(inner.child, node, frame))
        return
    match node:
        case ir.Move(child, offset):
            yield from _uses(child, frame.moved(offset), names, inner)
        case ir.Rotate(child, angles, pivot):
            yield from _uses(child, frame.rotated(angles, pivot), names, inner)
        case ir.Place(child, lies):
            yield from _uses(child, frame.inside(lies), names, inner)
        case ir.Mirror(child, plane):
            flip = Flip(frame.inside(plane))
            for own, shapes in _uses(child, frame, inner=inner):
                same = tuple(replace(node, child=name) for name in own)
                there = (
                    replace(one, frame=flip.put(one.frame, (1,))) for one in shapes
                )
                yield names if child in own else same, tuple(there)
        case ir.Scale(child):
            first, how = stretch(node, frame)
            for own, shapes in _uses(child, first, names, inner):
                yield own, after(shapes, how)
        case ir.Pattern(child, layout):
            for own, shapes in _uses_in_pattern(child, layout, frame, inner):
                same = tuple(ir.Pattern(name, layout) for name in own)
                yield names if child in own else same, shapes
        case ir.Repeat():
            yield from _uses_with_copies(node, frame, names, inner)
        case ir.Hole():
            yield from _uses(node.child, frame, names, inner)
            if not inner:
                yield (ir.Bore(node),), _bores(node, frame)
        case ir.Fillet() | ir.Chamfer() | ir.Shell() | ir.Draft() | ir.Split():
            yield from _uses(node.child, frame, names, inner)
        case ir.Join(one, other) | ir.Cut(one, other) | ir.Intersect(one, other):
            yield from _uses(one, frame, inner=inner)
            yield from _uses(other, frame, inner=inner)
        case ir.Basic() if not inner:
            yield names, (Placed(node, frame),)


def _uses_with_copies(
    node: ir.Repeat, frame: Frame, names: tuple[ir.Node, ...], inner: ir.Within | None
) -> Iterator[Use]:
    """Give every basic shape in a solid; one in a repeated step has more places."""
    ((_, layout),) = spread(node.layout, frame)
    repeated = _placed_by(node.steps, frame)
    for own, shapes in _uses(node.child, frame, names, inner):
        copies = tuple(
            replace(shape, frame=layout.put(shape.frame, place))
            for place in layout.places[1:]
            for shape in shapes
            if shape in repeated
        )
        yield own, shapes + copies


def _placed_by(steps: tuple[ir.Node, ...], frame: Frame) -> set[Placed]:
    """Return what some steps cut away, join or drill, in their places."""
    found: set[Placed] = set()
    for step in steps:
        match step:
            case ir.Cut(_, tool) | ir.Join(_, tool):
                for _, shapes in _uses(tool, frame):
                    found.update(shapes)
            case ir.Hole():
                found.update(_bores(step, frame))
            case ir.Repeat():
                for _, shapes in _uses(step, frame):
                    if found.intersection(shapes):
                        found.update(shapes)
    return found


def _uses_in_pattern(
    child: ir.Node, layout: ir.Layout, frame: Frame, inner: ir.Within | None
) -> Iterator[Use]:
    """Give every basic shape in a pattern, with its places in all copies."""
    pieces = spread(layout, frame)
    uses = (_uses(child, first, inner=inner) for first, _ in pieces)
    for same_shape in zip(*uses, strict=True):
        shapes = [
            replace(shape, frame=copies.put(shape.frame, place))
            for (_, copies), (_, begins) in zip(pieces, same_shape, strict=True)
            for place in copies.places
            for shape in begins
        ]
        yield same_shape[0][0], tuple(shapes)


def _same_place(node: ir.Node) -> tuple[ir.Node, ...]:
    """Return a shape as it is now, and as it was before something was done to it."""
    match node:
        case ir.Fillet() | ir.Chamfer() | ir.Hole() | ir.Shell() | ir.Draft():
            return (node, *_same_place(node.child))
        case ir.Split():
            return (node, *_same_place(node.child))
        case ir.Mirror(child):
            return tuple(replace(node, child=name) for name in _same_place(child))
        case ir.Pattern(child, layout):
            return tuple(ir.Pattern(name, layout) for name in _same_place(child))
        case ir.Repeat():
            return (node, *_same_place(node.child))
    return (node,)
