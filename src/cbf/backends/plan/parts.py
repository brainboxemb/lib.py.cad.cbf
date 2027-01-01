"""What a plan consists of.

---
architecture: [ARCH-PLAN-01]
complexity: high
reason: A list of separate parts, each easy to follow.
"""

from dataclasses import dataclass, field, replace
from typing import Literal

from cbf import ir
from cbf.backends.plan.layouts import Flip, Layout
from cbf.ir import Frame, Source
from cbf.ir.values import Vector

type Operation = Literal["join", "cut", "intersect"]


@dataclass(frozen=True)
class Placed:
    """One basic shape with its final position."""

    solid: "ir.Basic | ir.Flat | Drawing"
    frame: Frame
    later: "tuple[Stretch, ...]" = ()
    """How it is scaled after it was made at that position."""

    @property
    def named(self) -> "Placed":
        """The shape whose faces the author can name: a drawing is a part of it."""
        if isinstance(self.solid, Drawing):
            return replace(self, solid=self.solid.swept)
        return self


@dataclass(frozen=True)
class Stretch:
    """How a program scales a solid.

    ---
    architecture: [ARCH-SCALE-01]
    """

    factors: tuple[float, float, float]
    """Along the axes of the world."""
    about: Vector
    """The point that stays where it is."""
    turn: Frame | None = None
    """Where the solid goes afterwards, when that turns it away from the axes."""


@dataclass(frozen=True)
class Drawing:
    """2D shapes that a CAD program can draw in one sketch, and make a solid of.

    Together they are one area. The program finds that area, also when they cross.
    """

    shapes: "tuple[Placed | Repeated, ...]"
    swept: ir.Swept
    """What the author made of the whole sketch, which can take several drawings."""
    end: "tuple[Placed, ...]" = ()
    """For a loft: what is on the other sketch, which lies on `swept.lies`."""


@dataclass(frozen=True)
class Repeated:
    """2D shapes that the CAD program repeats together on the sketch."""

    shapes: tuple[Placed, ...]
    layout: Layout
    source: Source | None = field(default=None, compare=False)


@dataclass(frozen=True)
class Combined:
    """A base and all tools that work on it in one go.

    The tools count as one shape: a cut removes all of them, and an intersection
    keeps what the base shares with any of them.
    """

    operation: Operation
    base: "Part"
    tools: tuple["Part", ...]
    source: Source | None = field(default=None, compare=False)
    """The line in the model. When more tools follow, the last one counts."""


@dataclass(frozen=True)
class Patterned:
    """A base and all its copies.

    A program makes a body of every copy. As a tool they are used like that, and
    everywhere else they are joined.
    """

    base: "Part"
    layout: Layout
    source: Source | None = field(default=None, compare=False)
    image: "Part | None" = field(default=None, compare=False)
    """For a mirror: the image as shapes of its own, for a sketch that needs them."""


@dataclass(frozen=True)
class Mirrored:
    """Only the mirror image of a base.

    When the base itself is used in the same place, a Patterned takes over: then the
    program makes the image and keeps the base.

    ---
    architecture: [ARCH-MIRROR-01]
    """

    base: "Part"
    layout: Flip
    image: "Part" = field(compare=False)
    """The same image as shapes of its own, for a sketch."""
    source: Source | None = field(default=None, compare=False)


@dataclass(frozen=True)
class PlacedFace:
    """One side of a basic shape in its final position."""

    shape: Placed
    side: str
    is_inside: bool = False
    """Whether it is the face behind this one, in a hollow shape."""


@dataclass(frozen=True)
class ChosenFace:
    """A face that the author chose. In a pattern that is a face of every copy."""

    shapes: tuple[Placed, ...]
    side: str
    with_rounds: bool = False
    """Whether faces that a fillet or a chamfer made between its faces count too."""
    is_inside: bool = False
    """Whether it is the face behind this one, in a hollow shape."""


@dataclass(frozen=True)
class PlacedEdges:
    """The faces of one choice of edges; see ir.Edges."""

    pairs: tuple[tuple[ChosenFace, ...], ...]
    text: str = field(default="", compare=False)


@dataclass(frozen=True)
class Finished:
    """A base of which some edges are rounded or cut off."""

    operation: Literal["fillet", "chamfer"]
    base: "Part"
    size: float
    edges: tuple[PlacedEdges, ...]
    tangent_chain: bool
    source: Source = field(compare=False)


@dataclass(frozen=True)
class Hollow:
    """A base of which only walls are left.

    ---
    architecture: [ARCH-SHELL-01]
    """

    base: "Part"
    thickness: float
    open: tuple[ChosenFace, ...]
    source: Source = field(compare=False)


@dataclass(frozen=True)
class Tilted:
    """A base of which some faces lean.

    ---
    architecture: [ARCH-TAPER-01]
    """

    base: "Part"
    angle: float
    faces: tuple[ChosenFace, ...]
    fixed: Frame
    """The X and Y of this frame are the plane on which nothing changes."""
    source: Source = field(compare=False)


@dataclass(frozen=True)
class Scaled:
    """A base that is made larger or smaller.

    ---
    architecture: [ARCH-SCALE-01]
    """

    base: "Part"
    how: Stretch
    source: Source = field(compare=False)


@dataclass(frozen=True)
class Halved:
    """The part of a base on one side of a plane.

    ---
    architecture: [ARCH-SPLIT-01]
    """

    base: "Part"
    origin: Vector
    """A point on the plane."""
    normal: Vector
    """Square to the plane, to the positive side."""
    is_positive: bool
    source: Source = field(compare=False)


@dataclass(frozen=True)
class Drilled:
    """A base with one or more equal holes in one of its faces.

    ---
    architecture: [ARCH-HOLE-01]
    """

    base: "Part"
    face: ChosenFace
    frame: Frame
    """A plane on the face that looks away from the material. The points are on it."""
    points: tuple[ir.Point, ...]
    diameter: float | None
    depth: float | None
    head: ir.Head | None
    bottom: ir.DrillPoint | None
    thread: ir.Thread | None
    bores: tuple[Placed, ...]
    """The wall of every hole, so that its faces can be found."""
    source: Source = field(compare=False)

    @property
    def places(self) -> list[list[float]]:
        """Where the holes start in the world."""
        return [list(self.frame.point((*point, 0.0))) for point in self.points]


@dataclass(frozen=True)
class Opened:
    """A base with drawings cut through it, each by a command of its own.

    ---
    architecture: [ARCH-THROUGH-01]
    """

    base: "Part"
    openings: "tuple[Opening, ...]"
    source: Source | None = field(default=None, compare=False)


@dataclass(frozen=True)
class Step:
    """A cut, a join, a hole, a fillet or a chamfer that is repeated later on.

    It stays a step of its own, and is not taken together with the one before it.

    ---
    architecture: [ARCH-PATTERN-01]
    """

    part: "Combined | Opened | Drilled | Finished | Again"
    node: ir.Node
    """What the step made, in the tree."""


@dataclass(frozen=True)
class Again:
    """A base of which the program repeats some steps, in the order that they have.

    ---
    architecture: [ARCH-PATTERN-01]
    """

    base: "Part"
    steps: tuple[ir.Node, ...]
    operation: Operation
    """What the first step does. Pieces that come loose after a cut give a warning."""
    layout: Layout
    source: Source = field(compare=False)


type Opening = Placed | Patterned
"""A drawing that is cut through a base, or one such cut that the program repeats."""

type Part = (
    Placed
    | Combined
    | Patterned
    | Mirrored
    | Finished
    | Drilled
    | Hollow
    | Tilted
    | Scaled
    | Halved
    | Opened
    | Step
    | Again
)
