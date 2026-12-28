"""The shapes and operations a model author uses."""

from enum import Enum

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.ir.values import Vector, vector


class Axis(Enum):
    """The direction of a cylinder."""

    X = "X"
    Y = "Y"
    Z = "Z"


_ORIGIN: Vector = (0.0, 0.0, 0.0)
_TURN_FROM_Z: dict[Axis, Vector] = {
    Axis.X: (0.0, 90.0, 0.0),
    Axis.Y: (-90.0, 0.0, 0.0),
}


class Shape:
    """A solid shape. It never changes; every operation returns a new one.

    ---
    rules: [COPY-01]
    architecture: [ARCH-COPY-01]
    """

    def __init__(self, node: ir.Node, origin: Vector = _ORIGIN) -> None:
        self.node = node
        self.origin = origin

    def copy(self) -> "Shape":
        """Return an equal shape. Optional: a shape can be used again as it is.

        ---
        rules: [COPY-01]
        architecture: [ARCH-COPY-01]
        """
        return Shape(self.node, self.origin)

    def __sub__(self, other: "Shape") -> "Shape":
        """Remove the material of other from this shape.

        ---
        rules: [CUT-01, CUT-02, CUT-03]
        """
        if not isinstance(other, Shape):
            return NotImplemented
        return Shape(ir.Cut(self.node, other.node), self.origin)

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Move this shape by a distance in millimeters.

        ---
        rules: [PLACE-01]
        architecture: [ARCH-PLAN-01]
        """
        node = ir.Move(self.node, (x, y, z))
        ox, oy, oz = self.origin
        dx, dy, dz = node.offset
        return Shape(node, (ox + dx, oy + dy, oz + dz))

    def at(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Put the origin of this shape at a position in millimeters.

        ---
        rules: [PLACE-03]
        architecture: [ARCH-PLAN-01]
        """
        target = vector((x, y, z), "position")
        tx, ty, tz = target
        ox, oy, oz = self.origin
        return Shape(ir.Move(self.node, (tx - ox, ty - oy, tz - oz)), target)

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Rotate this shape in degrees around its own origin.

        The rotation goes around the X axis first, then Y, then Z.

        ---
        rules: [PLACE-02]
        architecture: [ARCH-PLAN-01]
        """
        return Shape(ir.Rotate(self.node, (x, y, z), self.origin), self.origin)


class Box(Shape):
    """A box with its center at the origin.

    ---
    rules: [BOX-01, BOX-02]
    """

    def __init__(self, length: float, width: float, height: float) -> None:
        super().__init__(ir.Box(length, width, height))


class Cylinder(Shape):
    """A cylinder with its center at the origin. Give either d or r.

    ---
    rules: [CYL-01, CYL-02]
    """

    def __init__(
        self,
        *,
        h: float,
        d: float | None = None,
        r: float | None = None,
        axis: Axis = Axis.Z,
    ) -> None:
        if (d is None) == (r is None):
            raise InvalidModelError("Give a cylinder either d or r, not both.")
        node: ir.Node = ir.Cylinder(d if r is None else r * 2, h)
        if axis is not Axis.Z:
            node = ir.Rotate(node, _TURN_FROM_Z[axis], _ORIGIN)
        super().__init__(node)
