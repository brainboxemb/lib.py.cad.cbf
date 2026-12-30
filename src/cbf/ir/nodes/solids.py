"""The basic 3D shapes.

---
architecture: [ARCH-IR-01, ARCH-ORIGIN-01]
complexity: medium
reason: A list of small classes, one for every basic shape.
"""

import math
from dataclasses import dataclass

from cbf.errors import InvalidModelError
from cbf.ir.linked import largest
from cbf.ir.nodes.base import Basic
from cbf.ir.values import Length, Vector, number, size

_SAME = 1e-8
"""Two sizes that differ less than this part of them count as equal."""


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
class TaperedBox(Centered):
    """A box with another length and width at the top, with its center at the origin.

    ---
    architecture: [ARCH-TAPER-01]
    """

    sides = Box.sides

    length: Length
    width: Length
    height: Length
    top_length: Length
    top_width: Length

    def __post_init__(self) -> None:
        for name in ("length", "width", "height", "top_length", "top_width"):
            object.__setattr__(self, name, size(getattr(self, name), name))

    @property
    def half_size(self) -> Vector:
        length = largest(self.length, self.top_length)
        return (length / 2, largest(self.width, self.top_width) / 2, self.height / 2)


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

    A top diameter of zero gives a point. A top as wide as the bottom is refused.

    ---
    rules: [CONE-02]
    probes: [PROBE-CONE-01]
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
        if math.isclose(top, self.diameter, rel_tol=_SAME):
            raise InvalidModelError(
                f"This cone is {self.diameter} wide at both ends, so it is a cylinder. "
                "Use Cylinder."
            )
        object.__setattr__(self, "top_diameter", top)

    @property
    def half_size(self) -> Vector:
        radius = largest(self.diameter, self.top_diameter) / 2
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
