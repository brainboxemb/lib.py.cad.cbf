"""A solid that is made at once, and so has faces with names.

---
architecture: [ARCH-EDGE-01]
"""

from cbf import ir
from cbf.frontend.blocks import add
from cbf.frontend.solid.face import Face, lies_at
from cbf.frontend.solid.inside import Inside, inside_of
from cbf.frontend.solid.solid import ORIGIN, Solid
from cbf.ir import Frame
from cbf.ir.values import Vector


class Shape(Solid):
    """A solid with faces.

    `flat` tells how a sketch lies on each flat face, for the shape as it was made.
    """

    def __init__(
        self, node: ir.Node, flat: dict[str, Frame], origin: Vector = ORIGIN
    ) -> None:
        self._put(node, origin)
        self._made = node
        self._flat = flat
        add(self)

    @property
    def inside(self) -> Inside:
        """The faces inside this shape, after shell."""
        return inside_of(self)

    def _face(self, side: str) -> Face:
        """Return a face where it is now."""
        lies = lies_at(self._flat.get(side), ir.Face(self._made, side), self.node)
        return Face(ir.Face(self.node, side), lies)
