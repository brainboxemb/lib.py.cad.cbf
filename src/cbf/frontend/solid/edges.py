"""Choose edges by the faces of the shapes that made them.

---
architecture: [ARCH-EDGE-01]
"""

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Axis
from cbf.frontend.solid.shape import Face, Shape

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

    def __init__(self, choice: ir.Edges) -> None:
        self.choice = choice

    @staticmethod
    def between(first: Face, second: Face) -> "Edges":
        """Choose the edges where two faces meet.

        ---
        api: [API-EDGES-BETWEEN]
        """
        text = f"Edges.between({_text(first)}, {_text(second)})"
        return Edges(ir.Edges(((first.node, second.node),), text))

    @staticmethod
    def around(face: Face) -> "Edges":
        """Choose every edge of a face.

        ---
        api: [API-EDGES-AROUND]
        """
        text = f"Edges.around({_text(face)})"
        return Edges(ir.Edges(((face.node, None),), text))

    @staticmethod
    def along(shape: Shape, axis: Axis | None = None) -> "Edges":
        """Choose the edges of a shape that run in one direction.

        For a box that is one of its own axes. An extrude has only one direction: the
        one that its sketch went.

        ---
        api: [API-EDGES-ALONG]
        """
        basic = _basic(shape.node) if isinstance(shape, Shape) else None
        if isinstance(basic, ir.Extrude) and axis is None:
            side = ir.Face(shape.node, "side")
            return Edges(ir.Edges(((side, side),), "Edges.along(Extrude)"))
        if not isinstance(basic, ir.Box) or not isinstance(axis, Axis):
            raise InvalidModelError(
                "Edges.along needs a Box and an Axis, as in Edges.along(plate, Axis.Z)."
                " An extrude needs no axis."
            )
        ones, others = _AROUND_AXIS[axis]
        pairs = tuple(
            (ir.Face(shape.node, one), ir.Face(shape.node, other))
            for one in ones
            for other in others
        )
        return Edges(ir.Edges(pairs, f"Edges.along(Box, {axis})"))


def _text(face: Face) -> str:
    """Name a face in a message, for example Box.top."""
    if not isinstance(face, Face):
        raise InvalidModelError(
            f"Choose edges with a face of a shape, such as plate.top, got {face!r}."
        )
    return f"{type(_basic(face.node.shape)).__name__}.{face.node.side}"


def _basic(node: ir.Node) -> ir.Basic:
    """Return what a shape was before it was moved or its edges were changed."""
    while not isinstance(node, ir.Basic):
        node = node.child
    return node
