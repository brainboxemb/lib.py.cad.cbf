"""Drill holes in a flat face.

---
architecture: [ARCH-IR-01, ARCH-HOLE-01]
"""

import math
from dataclasses import dataclass, field

from cbf.errors import InvalidModelError
from cbf.ir.frame import Frame
from cbf.ir.nodes.base import Basic, Node
from cbf.ir.nodes.edges import Face
from cbf.ir.nodes.threads import Thread
from cbf.ir.values import (
    UNKNOWN_SOURCE,
    Angle,
    Length,
    Point,
    Source,
    angle,
    point,
    size,
)


def _cone(value: object) -> Angle:
    """Return the angle between both sides of a cone, or refuse it."""
    checked = angle(value, "angle")
    if not 0 < checked < 180:
        raise InvalidModelError(f"angle must be between 0 and 180, got {checked:g}.")
    return checked


@dataclass(frozen=True)
class Countersink:
    """A cone at the start of a hole."""

    diameter: Length
    """At the face; it becomes narrower from there."""
    angle: Angle = 90.0
    """Between both sides of the cone, in degrees."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", size(self.diameter, "d of the head"))
        object.__setattr__(self, "angle", _cone(self.angle))

    def depth_above(self, hole: Length) -> Length:
        """Return how deep the cone is where it is as narrow as the hole."""
        return (self.diameter - hole) / 2 / math.tan(math.radians(self.angle / 2))


@dataclass(frozen=True)
class Counterbore:
    """A wider hole with a flat bottom at the start of a hole."""

    diameter: Length
    depth: Length

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", size(self.diameter, "d of the head"))
        object.__setattr__(self, "depth", size(self.depth, "depth of the head"))

    def depth_above(self, hole: Length) -> Length:
        """Return how deep it is; that does not depend on the hole."""
        return self.depth


type Head = Countersink | Counterbore


@dataclass(frozen=True)
class DrillPoint:
    """The cone that a drill leaves below the depth of a hole."""

    angle: Angle = 118.0
    """Between both sides of the cone, in degrees."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "angle", _cone(self.angle))


@dataclass(frozen=True)
class Hole(Node):
    """A shape with one or more equal holes, square to one of its faces.

    ---
    architecture: [ARCH-HOLE-01]
    """

    child: Node
    face: Face
    place: Frame
    """Where a sketch on that face lies; the points are on it."""
    points: tuple[Point, ...]
    diameter: Length | None
    """None for a thread, because the program chooses the bore."""
    depth: Length | None = None
    """Up to the flat bottom or the point of the drill; None goes through."""
    head: Head | None = None
    bottom: DrillPoint | None = None
    """Flat without it."""
    thread: Thread | None = None
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)

    def __post_init__(self) -> None:
        if self.diameter is not None:
            object.__setattr__(self, "diameter", size(self.diameter, "d"))
        points = tuple(point(one, "at") for one in self.points)
        object.__setattr__(self, "points", points)
        if not points or len(set(points)) < len(points):
            raise InvalidModelError("at needs one or more points, all different.")
        if self.depth is not None:
            object.__setattr__(self, "depth", size(self.depth, "depth"))
        elif self.bottom:
            raise InvalidModelError(
                "bottom needs a depth, because a hole that goes through has no bottom."
            )
        if self.diameter:
            self.check_head(self.diameter)

    def check_head(self, diameter: Length) -> None:
        """Refuse a head that does not fit a hole of this diameter."""
        head = self.head
        if not head:
            return
        if head.diameter <= diameter:
            raise InvalidModelError(
                "The head must be wider than the hole, got "
                f"{head.diameter:g} and {diameter:g}."
            )
        if self.depth and head.depth_above(diameter) >= self.depth:
            raise InvalidModelError(
                "The hole must be deeper than its head. The depth goes from the face, "
                f"so it includes the head; got {self.depth:g}."
            )


@dataclass(frozen=True)
class Bore(Basic):
    """The wall of the holes that one step drilled, to choose its faces.

    Nothing builds it: the program already made it with the hole.

    ---
    architecture: [ARCH-HOLE-01, ARCH-STEP-01]
    """

    hole: Hole

    sides = ("side", "bottom")
