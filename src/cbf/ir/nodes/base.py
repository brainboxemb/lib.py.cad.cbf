"""What every node has in common.

---
architecture: [ARCH-IR-01]
"""

from dataclasses import dataclass, field
from typing import ClassVar

from cbf.ir.values import UNKNOWN_SOURCE, Source


@dataclass(frozen=True)
class Node:
    """Base class of every node."""


@dataclass(frozen=True)
class Shape(Node):
    """Base class of every 2D and 3D shape: it knows which line of the model made it.

    ---
    architecture: [ARCH-ERROR-01]
    """

    source: Source = field(
        default=UNKNOWN_SOURCE, compare=False, repr=False, kw_only=True
    )
    """The line in the model. Two shapes with the same sizes are equal anyway."""


@dataclass(frozen=True)
class Basic(Shape):
    """Base class of what is made at once and has faces with names."""

    sides: ClassVar[tuple[str, ...]]
    """The names of its faces. They turn with the shape."""
