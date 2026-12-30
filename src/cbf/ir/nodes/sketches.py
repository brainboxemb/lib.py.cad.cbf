"""The 2D shapes, and what makes a solid of them.

---
architecture: [ARCH-IR-01, ARCH-SKETCH-01]
complexity: medium
reason: A list of separate shapes, each easy to follow.
"""

from dataclasses import dataclass
from typing import Literal

from cbf.errors import InvalidModelError
from cbf.ir.nodes.base import Basic, Node, Shape
from cbf.ir.values import Length, Point, count, point, size


@dataclass(frozen=True)
class Flat(Shape):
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
    radius: Length | None = None
    """How round the four corners are; the CAD program makes them."""

    def __post_init__(self) -> None:
        for name in ("length", "width"):
            object.__setattr__(self, name, size(getattr(self, name), name))
        if self.radius is None:
            return
        object.__setattr__(self, "radius", size(self.radius, "radius"))
        if self.radius * 2 >= min(self.length, self.width):
            raise InvalidModelError(
                "radius must be less than half the shorter side of the rectangle, got "
                f"{self.radius:g}. Draw a Slot when you want round ends."
            )


@dataclass(frozen=True)
class Circle(Flat):
    """A circle with its center at the origin."""

    diameter: Length

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", size(self.diameter, "diameter"))


@dataclass(frozen=True)
class Slot(Flat):
    """Two half circles with lines between them, along X, with its center at the origin.

    ---
    probes: [PROBE-SHAPE-01, PROBE-SHAPE-02]
    """

    length: Length
    """From the one round end to the other."""
    width: Length

    def __post_init__(self) -> None:
        for name in ("length", "width"):
            object.__setattr__(self, name, size(getattr(self, name), name))
        if self.length <= self.width:
            raise InvalidModelError(
                "length must be greater than the width of the slot, got "
                f"{self.length:g} and {self.width:g}. Rotate a slot to turn it."
            )


@dataclass(frozen=True)
class Ellipse(Flat):
    """An ellipse with its center at the origin."""

    length: Length
    width: Length

    def __post_init__(self) -> None:
        for name in ("length", "width"):
            object.__setattr__(self, name, size(getattr(self, name), name))


@dataclass(frozen=True)
class RegularPolygon(Flat):
    """A shape with equal sides and its center at the origin. It stands on a side."""

    sides: int
    across_flats: Length
    """Twice the distance from the center to a side."""

    def __post_init__(self) -> None:
        if count(self.sides, "sides") < 3:
            raise InvalidModelError(f"sides must be 3 or more, got {self.sides}.")
        across = size(self.across_flats, "across_flats")
        object.__setattr__(self, "across_flats", across)


_CROSSING = "ÅÇçĘęĮţų"
"""Letters of the font without a name that have a part that crosses the letter."""


@dataclass(frozen=True)
class Text(Flat):
    """One line of letters, halfway the height of a capital at the origin.

    ---
    architecture: [ARCH-TEXT-01]
    probes: [PROBE-TEXT-01, PROBE-TEXT-02]
    """

    text: str
    height: Length
    """How high a capital is."""
    align: Literal["left", "center", "right"] = "center"
    """Which end of the line is at the origin."""
    font: str | None = None
    """The family of an installed font; None is a font that every backend has."""
    bold: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "height", size(self.height, "height"))
        if not isinstance(self.text, str) or not self.text.strip():
            raise InvalidModelError(f"text must have letters, got {self.text!r}.")
        if not self.text.isprintable():
            raise InvalidModelError(
                f"text must be one line without tabs, got {self.text!r}. Make a Text "
                "for every line."
            )
        self._check_font()

    def _check_font(self) -> None:
        if self.font is None:
            if self.bold:
                raise InvalidModelError(
                    'bold needs a font, as in font="Arial", bold=True. The font '
                    "that you get without a name has no bold letters."
                )
            if found := [one for one in self.text if one in _CROSSING]:
                raise InvalidModelError(
                    f"Not every CAD program can make {', '.join(found)} without a "
                    "font. Name an installed font, and look whether it comes out well."
                )
            return
        if not isinstance(self.font, str) or not self.font.strip():
            raise InvalidModelError(f"font must be a name, got {self.font!r}.")
        if self.font.lower().endswith((".ttf", ".otf", ".ttc")):
            raise InvalidModelError(
                f"font must be the name of an installed font, got {self.font!r}. "
                "Install the file first, because not every CAD program reads it."
            )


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


@dataclass(frozen=True)
class Through(Swept):
    """A 2D shape that goes through everything. It has no size, so it can only cut.

    ---
    architecture: [ARCH-THROUGH-01]
    """

    sides = ("side",)

    both: bool
    """To both sides of the XY plane, or only down along Z."""
