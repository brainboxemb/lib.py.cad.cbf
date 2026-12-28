"""What every solid can do."""

from cbf import ir
from cbf.frontend.source import model_line
from cbf.ir.values import Vector, vector

ORIGIN: Vector = (0.0, 0.0, 0.0)


class Solid:
    """A 3D shape. It never changes; every operation returns a new one.

    ---
    architecture: [ARCH-COPY-01]
    """

    def __init__(self, node: ir.Node, origin: Vector = ORIGIN) -> None:
        self.node = node
        self.origin = origin

    def copy(self) -> "Solid":
        """Return an equal solid. This is optional, because a solid never changes.

        ---
        api: [API-COPY]
        architecture: [ARCH-COPY-01]
        """
        return Solid(self.node, self.origin)

    def __sub__(self, other: "Solid") -> "Solid":
        """Remove the material of other from this solid.

        ---
        api: [API-CUT]
        """
        if not isinstance(other, Solid):
            return NotImplemented
        return Solid(ir.Cut(self.node, other.node, model_line()), self.origin)

    def __add__(self, other: "Solid") -> "Solid":
        """Join this solid and other into one solid.

        ---
        api: [API-JOIN]
        """
        if not isinstance(other, Solid):
            return NotImplemented
        return Solid(ir.Join(self.node, other.node), self.origin)

    def __and__(self, other: "Solid") -> "Solid":
        """Keep only the material that this solid and other share.

        ---
        api: [API-INTERSECT]
        """
        if not isinstance(other, Solid):
            return NotImplemented
        return Solid(ir.Intersect(self.node, other.node, model_line()), self.origin)

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> "Solid":
        """Move this solid from where it is now.

        ---
        api: [API-MOVE]
        architecture: [ARCH-PLAN-01]
        """
        node = ir.Move(self.node, (x, y, z))
        ox, oy, oz = self.origin
        dx, dy, dz = node.offset
        return Solid(node, (ox + dx, oy + dy, oz + dz))

    def at(self, x: float = 0, y: float = 0, z: float = 0) -> "Solid":
        """Put the origin of this solid at a position, wherever it was.

        ---
        api: [API-AT]
        architecture: [ARCH-PLAN-01]
        """
        target = vector((x, y, z), "position")
        tx, ty, tz = target
        ox, oy, oz = self.origin
        return Solid(ir.Move(self.node, (tx - ox, ty - oy, tz - oz)), target)

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> "Solid":
        """Rotate this solid around its own origin.

        ---
        api: [API-ROTATE]
        architecture: [ARCH-PLAN-01]
        """
        return Solid(ir.Rotate(self.node, (x, y, z), self.origin), self.origin)
