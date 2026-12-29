"""The 2D shapes, and what gives them a height.

---
architecture: [ARCH-IR-01, ARCH-SKETCH-01]
"""

from dataclasses import dataclass

from cbf.ir.nodes.base import Basic, Node
from cbf.ir.values import Length, size


@dataclass(frozen=True)
class Flat(Node):
    """Base class of the 2D shapes: only sizes, with the middle at the origin.

    They lie in the XY plane. The placements and the operations work on them too,
    as long as everything stays in that plane.

    ---
    architecture: [ARCH-SKETCH-01]
    """


@dataclass(frozen=True)
class Rectangle(Flat):
    """A rectangle with its center at the origin."""

    length: Length
    width: Length

    def __post_init__(self) -> None:
        for name in ("length", "width"):
            object.__setattr__(self, name, size(getattr(self, name), name))


@dataclass(frozen=True)
class Circle(Flat):
    """A circle with its center at the origin."""

    diameter: Length

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", size(self.diameter, "diameter"))


@dataclass(frozen=True)
class Extrude(Basic):
    """A 2D shape with a height: it stands on the XY plane and goes up along Z.

    ---
    architecture: [ARCH-SKETCH-01]
    """

    sides = ("top", "bottom", "side")
    """`side` is every wall, also inside a hole."""

    profile: Node
    height: Length

    def __post_init__(self) -> None:
        object.__setattr__(self, "height", size(self.height, "height"))
