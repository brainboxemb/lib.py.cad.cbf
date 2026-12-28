"""The nodes of the model tree.

A node holds only its own sizes and its children. It never changes and knows
nothing about a CAD program.

---
architecture: [ARCH-IR-01]
"""

from dataclasses import dataclass

from cbf.ir.values import Angle, Length, Vector, size, vector


@dataclass(frozen=True)
class Node:
    """Base class of every node."""


@dataclass(frozen=True)
class Box(Node):
    """A box with its center at the origin."""

    length: Length
    width: Length
    height: Length

    def __post_init__(self) -> None:
        for name in ("length", "width", "height"):
            object.__setattr__(self, name, size(getattr(self, name), name))


@dataclass(frozen=True)
class Cylinder(Node):
    """A cylinder along Z with its center at the origin."""

    diameter: Length
    height: Length

    def __post_init__(self) -> None:
        for name in ("diameter", "height"):
            object.__setattr__(self, name, size(getattr(self, name), name))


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


@dataclass(frozen=True)
class Cut(Node):
    """The material of base that is not inside tool."""

    base: Node
    tool: Node
