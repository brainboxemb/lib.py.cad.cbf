"""A solid that is made at once, and so has faces with names.

---
architecture: [ARCH-EDGE-01]
"""

from dataclasses import dataclass

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Plane
from cbf.frontend.solid.solid import ORIGIN, Solid
from cbf.ir import Frame
from cbf.ir.values import Vector


@dataclass(frozen=True)
class Face:
    """One face of a shape, to choose edges with or to draw on."""

    node: ir.Face
    frame: Frame | None
    """Where a sketch on it lies; a round face has none."""

    @property
    def plane(self) -> Plane:
        """Return the plane of this face, for a sketch.

        ---
        rules: [SKETCH-03]
        """
        if self.frame is None:
            raise InvalidModelError(
                f"You cannot draw on the {self.node.side}: CBF does not know it as one "
                "flat face. Use a face such as top, or a Plane."
            )
        return Plane(self.frame)


class Shape(Solid):
    """A solid with faces.

    `flat` tells how a sketch lies on each flat face, for the shape as it was made.
    """

    def __init__(
        self, node: ir.Node, flat: dict[str, Frame], origin: Vector = ORIGIN
    ) -> None:
        super().__init__(node, origin)
        self._made = node
        self._flat = flat

    def _face(self, side: str) -> Face:
        """Return a face where it is now."""
        flat, frame = self._flat.get(side), self._frame()
        lies = frame.inside(flat) if flat and frame else None
        return Face(ir.Face(self.node, side), lies)

    def _frame(self) -> Frame | None:
        """Follow the moves and rotations since the shape was made.

        A pattern has more than one place, so there is no answer then.
        """
        frame, node = Frame(), self.node
        while node is not self._made:
            match node:
                case ir.Move():
                    frame = frame.moved(node.offset)
                case ir.Pattern():
                    return None
                case ir.Rotate():
                    frame = frame.rotated(node.angles, node.pivot)
            node = node.child
        return frame
