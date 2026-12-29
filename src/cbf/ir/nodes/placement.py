"""Put a shape somewhere else.

---
architecture: [ARCH-IR-01]
"""

from dataclasses import dataclass

from cbf.ir.frame import Frame
from cbf.ir.nodes.base import Node
from cbf.ir.values import Angle, Vector, vector


@dataclass(frozen=True)
class Place(Node):
    """A shape that is made in the XY plane, and put on another plane."""

    child: Node
    frame: Frame


@dataclass(frozen=True)
class Move(Node):
    """A shape moved by an offset in millimeters."""

    child: Node
    offset: Vector

    def __post_init__(self) -> None:
        object.__setattr__(self, "offset", vector(self.offset, "offset"))


@dataclass(frozen=True)
class Rotate(Node):
    """A shape rotated in degrees around a fixed point.

    The rotation goes around the X axis first, then Y, then Z.
    """

    child: Node
    angles: tuple[Angle, Angle, Angle]
    pivot: Vector

    def __post_init__(self) -> None:
        object.__setattr__(self, "angles", vector(self.angles, "angle"))
        object.__setattr__(self, "pivot", vector(self.pivot, "pivot"))
