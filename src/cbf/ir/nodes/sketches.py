"""The 2D shapes, and what makes a solid of them.

---
architecture: [ARCH-IR-01, ARCH-SKETCH-01]
"""

from dataclasses import dataclass, field
from typing import Literal

from cbf.ir.nodes.base import Basic, Node
from cbf.ir.values import UNKNOWN_SOURCE, Length, Point, Source, point, size


@dataclass(frozen=True)
class Flat(Node):
    """Base class of the 2D shapes. An outline has points, the others only sizes.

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
class Segment:
    """One line or arc of an outline. It starts where the one before it ends."""

    end: Point
    through: Point | None = None
    """A point halfway an arc; a line has none."""
    radius: Length | None = None
    """How round the corner at its end is; the CAD program makes that corner."""
    name: str | None = None
    """What the author calls it, to find its wall again."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "end", point(self.end, "end"))
        if self.through is not None:
            object.__setattr__(self, "through", point(self.through, "through"))
        if self.radius is not None:
            object.__setattr__(self, "radius", size(self.radius, "radius"))


@dataclass(frozen=True)
class Outline(Flat):
    """The area inside lines and arcs. The first one starts where the last one ends.

    ---
    architecture: [ARCH-SKETCH-01]
    """

    segments: tuple[Segment, ...]
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)


def face_of(segment: str) -> str:
    """Return the side of a swept shape that one segment of an outline made."""
    return f'face("{segment}")'


@dataclass(frozen=True)
class Swept(Basic):
    """Base class of the solids that a 2D shape makes when it goes along a way.

    Besides its `sides`, it has a side for every segment with a name.

    ---
    architecture: [ARCH-SKETCH-01]
    """

    profile: Node


@dataclass(frozen=True)
class Extrude(Swept):
    """A 2D shape with a height: it stands on the XY plane and goes up along Z."""

    sides = ("top", "bottom", "side")
    """`side` is every wall, also inside a hole."""

    height: Length

    def __post_init__(self) -> None:
        object.__setattr__(self, "height", size(self.height, "height"))


@dataclass(frozen=True)
class Revolve(Swept):
    """A 2D shape that makes a full turn around the x or the y of its own plane."""

    sides = ("side",)

    axis: Literal["x", "y"]
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)
