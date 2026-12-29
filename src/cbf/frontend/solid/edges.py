"""Choose edges by the faces of the shapes that made them.

---
architecture: [ARCH-EDGE-01]
"""

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Axis
from cbf.frontend.solid.shape import Face
from cbf.frontend.solid.shapes import Box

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
    def along(box: Box, axis: Axis) -> "Edges":
        """Choose the four edges of a box that run along one of its own axes.

        ---
        api: [API-EDGES-ALONG]
        """
        if not isinstance(box, Box) or not isinstance(axis, Axis):
            raise InvalidModelError(
                "Edges.along needs a Box and an Axis, as in Edges.along(plate, Axis.Z)."
            )
        ones, others = _AROUND_AXIS[axis]
        pairs = tuple(
            (ir.Face(box.node, one), ir.Face(box.node, other))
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
    shape = face.node.shape
    while not isinstance(shape, ir.Basic):
        shape = shape.child
    return f"{type(shape).__name__}.{face.node.side}"
