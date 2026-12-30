"""Put a shape somewhere else.

---
architecture: [ARCH-IR-01]
"""

from dataclasses import dataclass, field

from cbf.ir.frame import Frame
from cbf.ir.nodes.base import Node
from cbf.ir.values import UNKNOWN_SOURCE, Angle, Source, Vector, fixed, vector


@dataclass(frozen=True)
class Place(Node):
    """A shape that is made in the XY plane, and put on another plane."""

    child: Node
    frame: Frame


@dataclass(frozen=True)
class Move(Node):
    """A shape moved by an offset."""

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
        angles = tuple(
            fixed(one, f"angle {axis}")
            for one, axis in zip(self.angles, "xyz", strict=True)
        )
        object.__setattr__(self, "angles", angles)
        object.__setattr__(self, "pivot", vector(self.pivot, "pivot"))


@dataclass(frozen=True)
class Mirror(Node):
    """The mirror image of a shape, without the shape itself.

    ---
    architecture: [ARCH-MIRROR-01]
    """

    child: Node
    plane: Frame
    """The mirror lies on the X and Y of this frame."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)
