"""Choose edges by the faces of the shapes that made them.

---
architecture: [ARCH-EDGE-01]
"""

from collections.abc import Callable

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Axis
from cbf.frontend.solid.face import Face
from cbf.frontend.solid.shape import Shape
from cbf.frontend.solid.solid import Solid
from cbf.frontend.solid.this import FaceOfThis, face_on

_AROUND_AXIS = {
    Axis.X: (("top", "bottom"), ("front", "back")),
    Axis.Y: (("top", "bottom"), ("left", "right")),
    Axis.Z: (("left", "right"), ("front", "back")),
}
"""The faces of a box that lie along an axis, as two pairs of opposite faces."""


class Edges:
    """Edges of a solid, chosen by the faces of the shapes in it.

    ---
    architecture: [ARCH-EDGE-01]
    """

    def __init__(self, choice: ir.Edges | Callable[[Solid], ir.Edges]) -> None:
        self.choice = choice
        """The edges, or how to find them on the solid that is worked on."""

    @staticmethod
    def between(first: Face | FaceOfThis, second: Face | FaceOfThis) -> "Edges":
        """Choose the edges where two faces meet.

        ---
        api: [API-EDGES-BETWEEN]
        """
        return _choose(_between, first, second)

    @staticmethod
    def around(face: Face | FaceOfThis) -> "Edges":
        """Choose every edge of a face.

        ---
        api: [API-EDGES-AROUND]
        """
        return _choose(_around, face)

    @staticmethod
    def along(axis: Axis | None = None, *, of: Shape | None = None) -> "Edges":
        """Choose the edges of a shape that run in one direction.

        That is the shape that you work on, or the shape `of` in a combined solid. For a
        box the axis is one of its own. An extrude has only one direction: the one that
        its sketch went.

        ---
        api: [API-EDGES-ALONG]
        """
        if axis is not None and not isinstance(axis, Axis):
            raise InvalidModelError(
                "Edges.along needs an Axis, as in Edges.along(Axis.Z). Name a shape in "
                "a combined solid with of, as in Edges.along(Axis.Z, of=plate)."
            )
        if of is None:
            return Edges(lambda solid: _along(solid, axis))
        return Edges(_along(of, axis))


def _choose(find: Callable[..., ir.Edges], *faces: Face | FaceOfThis) -> Edges:
    """Choose edges now, or later when a face is one of the shape that is worked on."""
    if any(isinstance(face, FaceOfThis) for face in faces):
        return Edges(lambda solid: find(*(face_on(solid, face) for face in faces)))
    return Edges(find(*faces))


def _between(first: Face, second: Face) -> ir.Edges:
    text = f"Edges.between({_text(first)}, {_text(second)})"
    return ir.Edges(((first.node, second.node),), text)


def _around(face: Face) -> ir.Edges:
    text = f"Edges.around({_text(face)})"
    return ir.Edges(((face.node, None),), text)


def _along(solid: Solid, axis: Axis | None) -> ir.Edges:
    """Find the pairs of faces beside the edges in one direction."""
    if not isinstance(solid, Shape):
        raise InvalidModelError(
            "Edges.along needs to know which shape you mean in a combined solid, as in "
            "Edges.along(Axis.Z, of=plate)."
        )
    basic = _basic(solid.node)
    if isinstance(basic, ir.Extrude) and axis is None:
        side = ir.Face(solid.node, "side")
        return ir.Edges(((side, side),), "Edges.along(of=Extrude)")
    if not isinstance(basic, ir.Box | ir.TaperedBox) or axis is None:
        raise InvalidModelError(
            "Edges.along needs a Box and an Axis, as in Edges.along(Axis.Z)."
            " An extrude needs no axis."
        )
    ones, others = _AROUND_AXIS[axis]
    pairs = tuple(
        (ir.Face(solid.node, one), ir.Face(solid.node, other))
        for one in ones
        for other in others
    )
    return ir.Edges(pairs, f"Edges.along({axis}, of={type(basic).__name__})")


def _text(face: Face) -> str:
    """Name a face in a message, for example Box.top."""
    if not isinstance(face, Face):
        raise InvalidModelError(
            f"Choose edges with a face of a shape, such as plate.top, got {face!r}."
        )
    inside = "inside." if face.node.is_inside else ""
    shape = _basic(face.node.shape)
    name = "Hole" if isinstance(shape, ir.Bore) else type(shape).__name__
    return f"{name}.{inside}{face.node.side}"


def _basic(node: ir.Node) -> ir.Basic:
    """Return what a shape was before it was moved or its edges were changed."""
    while not isinstance(node, ir.Basic):
        node = node.child
    return node
