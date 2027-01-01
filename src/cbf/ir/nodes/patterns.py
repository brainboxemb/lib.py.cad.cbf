"""Repeat a shape.

---
architecture: [ARCH-IR-01, ARCH-PATTERN-01]
"""

from dataclasses import dataclass, field
from typing import Literal

from cbf.ir.frame import Frame
from cbf.ir.nodes.base import Node
from cbf.ir.values import UNKNOWN_SOURCE, Angle, Source, Vector, count, vector
from cbf.ir.values import angle as checked_angle

type CopyPlace = tuple[int, ...]
"""The number of a copy along each direction, from 0."""


@dataclass(frozen=True)
class Way:
    """One direction of a grid: how many there are, and the step to the next one."""

    count: int
    step: Vector

    def __post_init__(self) -> None:
        object.__setattr__(self, "count", count(self.count, "count"))
        object.__setattr__(self, "step", vector(self.step, "step"))


@dataclass(frozen=True)
class Grid:
    """Copies in a row, or in rows and columns."""

    ways: tuple[Way, ...]
    centered: bool = False
    """Whether the middle of the grid is where the shape was, and not its first copy."""
    skip: tuple[CopyPlace, ...] = ()
    """The places without a copy. They count for the middle."""

    @property
    def is_flat(self) -> bool:
        """Whether every copy of a 2D shape stays in the XY plane."""
        return all(way.step[2] == 0 for way in self.ways)


@dataclass(frozen=True)
class Ring:
    """Copies around an axis, which turn along."""

    count: int
    angle: Angle
    """From the first copy to the last one, or a full turn."""
    axis: Literal["x", "y", "z"]
    center: Vector
    """A point on the axis."""
    skip: tuple[CopyPlace, ...] = ()
    """The places without a copy."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "count", count(self.count, "count"))
        object.__setattr__(self, "angle", checked_angle(self.angle, "angle"))
        object.__setattr__(self, "center", vector(self.center, "center"))

    @property
    def is_flat(self) -> bool:
        """Whether every copy of a 2D shape stays in the XY plane."""
        return self.axis == "z"

    @property
    def is_full(self) -> bool:
        """Whether the copies go around completely."""
        return float(abs(self.angle)) == 360

    @property
    def step(self) -> Angle:
        """The angle between two copies; after a full turn the first one comes again."""
        gaps = self.count if self.is_full else self.count - 1 or 1
        return self.angle / gaps


type Layout = Grid | Ring


@dataclass(frozen=True)
class Across:
    """Where a mirror repeats steps: once, on the other side of a plane.

    ---
    architecture: [ARCH-MIRROR-01]
    """

    plane: Frame
    """The mirror lies on the X and Y of this frame."""


@dataclass(frozen=True)
class Pattern(Node):
    """A shape together with its copies.

    The copies are not written out, so a CAD program can use a pattern of its own.

    ---
    architecture: [ARCH-PATTERN-01]
    """

    child: Node
    layout: Layout
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)


@dataclass(frozen=True)
class Repeat(Node):
    """A solid of which some steps are repeated at other places.

    Every step is a node in the child: a cut, a join, a hole, a fillet, a chamfer or
    an earlier Repeat. They are in the order in which they were made.

    ---
    architecture: [ARCH-PATTERN-01]
    """

    child: Node
    steps: tuple[Node, ...]
    layout: Layout | Across
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)
