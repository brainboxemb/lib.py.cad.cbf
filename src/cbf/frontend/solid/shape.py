"""A solid that is made at once, and so has faces with names.

---
architecture: [ARCH-EDGE-01]
"""

from dataclasses import dataclass

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Plane
from cbf.frontend.solid.inside import Inside, last_shell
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

    @property
    def inside(self) -> Inside:
        """The faces inside this shape, after shell."""
        name, shell = type(self).__name__, last_shell(self.node)
        if shell is None:
            raise InvalidModelError(
                f"This {name} has no inside, because it is not hollow. Use shell first."
            )

        def outside(side: str, *names: str) -> Face:
            face = getattr(self, side)
            return face(*names) if names else face

        return Inside(name, shell, outside)

    def _face(self, side: str) -> Face:
        """Return a face where it is now."""
        flat, frame = self._flat.get(side), self._frame()
        lies = frame.inside(flat) if flat and frame else None
        return Face(ir.Face(self.node, side), lies and _readable(lies))

    def _frame(self) -> Frame | None:
        """Follow the moves, rotations and mirrors since the shape was made.

        A pattern has more than one place, so there is no answer then.
        """
        frame, node = Frame(), self.node
        while node is not self._made:
            match node:
                case ir.Move():
                    frame = frame.moved(node.offset)
                case ir.Mirror():
                    frame = frame.mirrored(node.plane)
                case ir.Pattern():
                    return None
                case ir.Rotate():
                    frame = frame.rotated(node.angles, node.pivot)
            node = node.child
        return frame


def _readable(face: Frame) -> Frame:
    """Return how a sketch lies on a face, also when the shape is a mirror image.

    A drawing on an image must not become an image itself. So x or y points the other
    way: the one that leaves y going up, or else x going to the right.

    ---
    rules: [MIRROR-04]
    """
    if not face.is_mirrored:
        return face

    def upright(frame: Frame) -> tuple[float, float]:
        return (
            frame.direction((0.0, 1.0, 0.0))[2],
            frame.direction((1.0, 0.0, 0.0))[0],
        )

    return max(face.flipped("x"), face.flipped("y"), key=upright)
