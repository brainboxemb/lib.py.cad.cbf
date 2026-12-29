"""The nodes of the model tree.

A node holds only its own sizes and its children. It never changes and knows
nothing about a CAD program.

---
architecture: [ARCH-IR-01]
"""

from dataclasses import dataclass, field
from typing import ClassVar

from cbf.errors import InvalidModelError
from cbf.ir.frame import Frame
from cbf.ir.values import (
    UNKNOWN_SOURCE,
    Angle,
    Length,
    Source,
    Vector,
    number,
    size,
    vector,
)


@dataclass(frozen=True)
class Node:
    """Base class of every node."""


@dataclass(frozen=True)
class Basic(Node):
    """Base class of what is made at once and has faces with names."""

    sides: ClassVar[tuple[str, ...]]
    """The names of its faces. They turn with the shape."""


@dataclass(frozen=True)
class Centered(Basic):
    """Base class of the basic shapes: only sizes, no children.

    A basic shape lies with the middle of its bounding box at the origin.

    ---
    architecture: [ARCH-ORIGIN-01]
    """

    @property
    def half_size(self) -> Vector:
        """Distance from the origin to the sides of the bounding box."""
        raise NotImplementedError


@dataclass(frozen=True)
class Box(Centered):
    """A box with its center at the origin."""

    sides = ("top", "bottom", "left", "right", "front", "back", "side")
    """`side` is the four faces around it, as it is one face around a cylinder."""

    length: Length
    width: Length
    height: Length

    def __post_init__(self) -> None:
        for name in ("length", "width", "height"):
            object.__setattr__(self, name, size(getattr(self, name), name))

    @property
    def half_size(self) -> Vector:
        return (self.length / 2, self.width / 2, self.height / 2)


@dataclass(frozen=True)
class Cylinder(Centered):
    """A cylinder along Z with its center at the origin."""

    sides = ("top", "bottom", "side")

    diameter: Length
    height: Length

    def __post_init__(self) -> None:
        for name in ("diameter", "height"):
            object.__setattr__(self, name, size(getattr(self, name), name))

    @property
    def half_size(self) -> Vector:
        return (self.diameter / 2, self.diameter / 2, self.height / 2)


@dataclass(frozen=True)
class Sphere(Centered):
    """A sphere with its center at the origin."""

    sides = ("side",)

    diameter: Length

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", size(self.diameter, "diameter"))

    @property
    def half_size(self) -> Vector:
        return (self.diameter / 2, self.diameter / 2, self.diameter / 2)


@dataclass(frozen=True)
class Cone(Centered):
    """A cone along Z, with the middle of its height at the origin.

    A top diameter of zero gives a point.
    """

    sides = ("top", "bottom", "side")

    diameter: Length
    top_diameter: Length
    height: Length

    def __post_init__(self) -> None:
        for name in ("diameter", "height"):
            object.__setattr__(self, name, size(getattr(self, name), name))
        top = number(self.top_diameter, "top diameter")
        if top < 0:
            raise InvalidModelError(f"top diameter must not be negative, got {top}.")
        object.__setattr__(self, "top_diameter", top)

    @property
    def half_size(self) -> Vector:
        radius = max(self.diameter, self.top_diameter) / 2
        return (radius, radius, self.height / 2)


@dataclass(frozen=True)
class Torus(Centered):
    """A ring around Z with its center at the origin."""

    sides = ("side",)

    major: Length
    """Radius from the center to the middle of the ring."""
    minor: Length
    """Radius of the ring itself."""

    def __post_init__(self) -> None:
        for name in ("major", "minor"):
            object.__setattr__(self, name, size(getattr(self, name), name))
        if self.minor >= self.major:
            raise InvalidModelError(
                f"minor must be smaller than major, got {self.minor} and {self.major}."
            )

    @property
    def half_size(self) -> Vector:
        radius = self.major + self.minor
        return (radius, radius, self.minor)


@dataclass(frozen=True)
class Flat(Node):
    """Base class of the 2D shapes: only sizes, with the middle at the origin.

    They lie in the XY plane. The placements and the operations below work on them too,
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


@dataclass(frozen=True)
class Cut(Node):
    """The material of base that is not inside tool."""

    base: Node
    tool: Node
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)


@dataclass(frozen=True)
class Join(Node):
    """The material of both shapes together."""

    first: Node
    second: Node


@dataclass(frozen=True)
class Intersect(Node):
    """Only the material that both shapes share."""

    first: Node
    second: Node
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)


@dataclass(frozen=True)
class Face:
    """One side of a basic shape, which may be moved and rotated."""

    shape: Node
    side: str


@dataclass(frozen=True)
class Edges:
    """The edges where two faces meet, or all edges around one face.

    ---
    architecture: [ARCH-EDGE-01]
    """

    pairs: tuple[tuple[Face, Face | None], ...]
    text: str = field(default="", compare=False, repr=False)
    """What the author wrote, only for messages."""


@dataclass(frozen=True)
class Fillet(Node):
    """A shape with round edges."""

    child: Node
    radius: Length
    edges: tuple[Edges, ...]
    tangent_chain: bool = False
    """Whether it goes on along edges that run on smoothly from the chosen ones."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "radius", size(self.radius, "radius"))


@dataclass(frozen=True)
class Chamfer(Node):
    """A shape with its edges cut off at an equal distance on both faces."""

    child: Node
    distance: Length
    edges: tuple[Edges, ...]
    tangent_chain: bool = False
    """Whether it goes on along edges that run on smoothly from the chosen ones."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "distance", size(self.distance, "distance"))
