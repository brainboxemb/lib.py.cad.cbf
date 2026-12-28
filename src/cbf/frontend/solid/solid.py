"""What every solid can do."""

from copy import copy
from typing import TYPE_CHECKING, Self

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.source import model_line
from cbf.ir.values import Vector, vector

if TYPE_CHECKING:
    from cbf.frontend.solid.edges import Edges

ORIGIN: Vector = (0.0, 0.0, 0.0)
_SIDES = ir.Box.sides


class Solid:
    """A 3D shape. It never changes; every operation returns a new one.

    ---
    architecture: [ARCH-COPY-01]
    """

    def __init__(self, node: ir.Node, origin: Vector = ORIGIN) -> None:
        self.node = node
        self.origin = origin

    def __getattr__(self, name: str) -> object:
        """Explain a face that this shape does not have; it is only called then."""
        if name not in _SIDES:
            raise AttributeError(f"{type(self).__name__} has no {name!r}.")
        if type(self) is Solid:
            raise InvalidModelError(
                f"A combined solid has no {name} of its own. Ask it of a shape in it, "
                f"as in plate.{name}."
            )
        raise InvalidModelError(f"A {type(self).__name__} has no {name}.")

    def copy(self) -> Self:
        """Return an equal solid. This is optional, because a solid never changes.

        ---
        api: [API-COPY]
        architecture: [ARCH-COPY-01]
        """
        return copy(self)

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

    def fillet(
        self, radius: float, *edges: "Edges", tangent_chain: bool = False
    ) -> Self:
        """Round the chosen edges.

        ---
        api: [API-FILLET]
        architecture: [ARCH-EDGE-01]
        """
        choices = _choices(edges)
        node = ir.Fillet(self.node, radius, choices, tangent_chain, model_line())
        return self._placed(node, self.origin)

    def chamfer(
        self, distance: float, *edges: "Edges", tangent_chain: bool = False
    ) -> Self:
        """Cut off the chosen edges, equally far on both faces.

        ---
        api: [API-CHAMFER]
        architecture: [ARCH-EDGE-01]
        """
        choices = _choices(edges)
        node = ir.Chamfer(self.node, distance, choices, tangent_chain, model_line())
        return self._placed(node, self.origin)

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Move this solid from where it is now.

        ---
        api: [API-MOVE]
        architecture: [ARCH-PLAN-01]
        """
        node = ir.Move(self.node, (x, y, z))
        ox, oy, oz = self.origin
        dx, dy, dz = node.offset
        return self._placed(node, (ox + dx, oy + dy, oz + dz))

    def at(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Put the origin of this solid at a position, wherever it was.

        ---
        api: [API-AT]
        architecture: [ARCH-PLAN-01]
        """
        target = vector((x, y, z), "position")
        tx, ty, tz = target
        ox, oy, oz = self.origin
        node = ir.Move(self.node, (tx - ox, ty - oy, tz - oz))
        return self._placed(node, target)

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Rotate this solid around its own origin.

        ---
        api: [API-ROTATE]
        architecture: [ARCH-PLAN-01]
        """
        node = ir.Rotate(self.node, (x, y, z), self.origin)
        return self._placed(node, self.origin)

    def _placed(self, node: ir.Node, origin: Vector) -> Self:
        """Return this shape with another node; a box stays a box, with its faces."""
        placed = copy(self)
        placed.node = node
        placed.origin = origin
        return placed


def _choices(edges: tuple["Edges", ...]) -> tuple[ir.Edges, ...]:
    choices = tuple(getattr(item, "choice", None) for item in edges)
    if not choices or None in choices:
        raise InvalidModelError(
            "Choose the edges, as in fillet(1, Edges.around(plate.top))."
        )
    return choices
