"""Choose edges by their faces, and round them or cut them off.

---
architecture: [ARCH-IR-01, ARCH-EDGE-01]
"""

from dataclasses import dataclass, field

from cbf.ir.nodes.base import Node
from cbf.ir.values import UNKNOWN_SOURCE, Length, Source, size


@dataclass(frozen=True)
class Face:
    """One side of a basic shape, which may be moved and rotated."""

    shape: Node
    side: str
    is_inside: bool = False
    """Whether it is the face behind this one, in a hollow shape."""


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
