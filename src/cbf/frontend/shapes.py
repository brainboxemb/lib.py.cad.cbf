"""The shapes and operations a model author uses."""

from enum import Enum

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.ir.values import Vector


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
    """A solid shape. An operation uses it up and returns a new shape.

    ---
    rules: [COPY-01]
    architecture: [ARCH-COPY-01]
    """

    def __init__(self, node: ir.Node, origin: Vector = _ORIGIN) -> None:
        self.node = node
        self.origin = origin
        self._used = False

    def copy(self) -> "Shape":
        """Return a separate shape that is equal to this one.

        ---
        rules: [COPY-01]
        architecture: [ARCH-COPY-01]
        """
        return Shape(self.node, self.origin)

    def _use(self) -> ir.Node:
        """Give the tree to a new shape. This can happen only once."""
        if self._used:
            raise InvalidModelError(
                "This shape was already used. Write .copy() to use it again."
            )
        self._used = True
        return self.node

    def __sub__(self, other: "Shape") -> "Shape":
        """Remove the material of other from this shape.

        ---
        rules: [CUT-01, CUT-02, CUT-03]
        """
        if not isinstance(other, Shape):
            return NotImplemented
        return Shape(ir.Cut(self._use(), other._use()), self.origin)

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Move this shape by a distance in millimeters.

        ---
        rules: [PLACE-01]
        architecture: [ARCH-PLAN-01]
        """
        node = ir.Move(self._use(), (x, y, z))
        ox, oy, oz = self.origin
        dx, dy, dz = node.offset
        return Shape(node, (ox + dx, oy + dy, oz + dz))

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> "Shape":
        """Rotate this shape in degrees around its own origin.

        The rotation goes around the X axis first, then Y, then Z.

        ---
        rules: [PLACE-02]
        architecture: [ARCH-PLAN-01]
        """
        return Shape(ir.Rotate(self._use(), (x, y, z), self.origin), self.origin)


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
