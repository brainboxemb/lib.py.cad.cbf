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
        return Face(node, lies_at(self.frame, node, whole, made))


def lies_at(
    flat: Frame | None, face: ir.Face, now: ir.Node, made: ir.Node | None = None
) -> Frame | None:
    """Follow the moves, rotations, mirrors and scales of a face since it was made.

    A pattern has more than one place, and a draft tilts a face to where only the CAD
    program knows. So there is no answer then.
    """
    made = made or face.shape
    if flat is None:
        return None
    steps, node = [], now
    while node is not made:
        steps.append(node)
        node = node.child
    frame = flat
    for node in reversed(steps):
        match node:
            case ir.Move():
                frame = Frame().moved(node.offset).inside(frame)
            case ir.Mirror():
                frame = Frame().mirrored(node.plane).inside(frame)
            case ir.Pattern():
                return None
            case ir.Draft(faces=tilted) if any(_covers(one, face) for one in tilted):
                return None
            case ir.Rotate():
                frame = Frame().rotated(node.angles, node.pivot).inside(frame)
            case ir.Scale():
                frame = frame.stretched(node.factors, node.pivot)
    return _readable(frame)


def _covers(tilted: ir.Face, face: ir.Face) -> bool:
    """Tell whether a face is one of those that a draft tilted.

    In an own shape, each shape in it has faces of its own. The inside counts as well,
    because CBF finds that with the outside.
    """
    one, other = tilted.shape, face.shape
    is_own = isinstance(one, ir.Within) and isinstance(other, ir.Within)
    if is_own and one.child != other.child:
        return False
    is_side = tilted.side == "side" and face.side not in ("top", "bottom")
    return is_side or tilted.side == face.side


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
