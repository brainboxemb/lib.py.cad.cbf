"""What every shape can do."""

from cbf import ir
from cbf.ir.values import Vector, vector

ORIGIN: Vector = (0.0, 0.0, 0.0)


class Shape:
    """A solid shape. It never changes; every operation returns a new one.

    ---
    architecture: [ARCH-COPY-01]
    """

    def __init__(self, node: ir.Node, origin: Vector = ORIGIN) -> None:
        self.node = node
        self.origin = origin

    def copy(self) -> "Shape":
        """Return an equal shape. This is optional, because a shape never changes.

        ---
        api: [API-COPY]
        architecture: [ARCH-COPY-01]
        """
        return Shape(self.node, self.origin)

    def __sub__(self, other: "Shape") -> "Shape":
        """Remove the material of other from this shape.

        ---
        api: [API-CUT]
        """
        if not isinstance(other, Shape):
            return NotImplemented
        return Shape(ir.Cut(self.node, other.node), self.origin)

    def __add__(self, other: "Shape") -> "Shape":
        """Join this shape and other into one shape.

        ---
        api: [API-JOIN]
        """
        if not isinstance(other, Shape):
            return NotImplemented
        return Shape(ir.Join(self.node, other.node), self.origin)

    def __and__(self, other: "Shape") -> "Shape":
        """Keep only the material that this shape and other share.

        ---
        api: [API-INTERSECT]
        """
        if not isinstance(other, Shape):
            return NotImplemented
        return Shape(ir.Intersect(self.node, other.node), self.origin)

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Move this shape from where it is now.

        ---
        api: [API-MOVE]
        architecture: [ARCH-PLAN-01]
        """
        node = ir.Move(self.node, (x, y, z))
        ox, oy, oz = self.origin
        dx, dy, dz = node.offset
        return Shape(node, (ox + dx, oy + dy, oz + dz))

    def at(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Put the origin of this shape at a position, wherever it was.

        ---
        api: [API-AT]
        architecture: [ARCH-PLAN-01]
        """
        target = vector((x, y, z), "position")
        tx, ty, tz = target
        ox, oy, oz = self.origin
        return Shape(ir.Move(self.node, (tx - ox, ty - oy, tz - oz)), target)

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Rotate this shape around its own origin.

        ---
        api: [API-ROTATE]
        architecture: [ARCH-PLAN-01]
        """
        return Shape(ir.Rotate(self.node, (x, y, z), self.origin), self.origin)
