"""A face of a solid, and where it lies.

---
architecture: [ARCH-EDGE-01, ARCH-OWN-01]
complexity: medium
reason: One function has a case for every way to place a shape.
"""

from dataclasses import dataclass, replace

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Plane
from cbf.ir import Frame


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

    def within(self, made: ir.Node, whole: ir.Node) -> "Face":
        """Return this face of an own shape, where that shape is now.

        ---
        architecture: [ARCH-OWN-01]
        """
        shape = ir.Within(self.node.shape, made, whole)
        node = replace(self.node, shape=shape)
        return Face(node, lies_at(self.frame, made, whole))


def lies_at(flat: Frame | None, made: ir.Node, now: ir.Node) -> Frame | None:
    """Follow the moves, rotations and mirrors of a face since its shape was made.

    A pattern has more than one place, so there is no answer then.
    """
    if flat is None:
        return None
    frame, node = Frame(), now
    while node is not made:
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
    return _readable(frame.inside(flat))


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
