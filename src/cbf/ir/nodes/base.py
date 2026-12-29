"""What every node has in common.

---
architecture: [ARCH-IR-01]
"""

from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class Node:
    """Base class of every node."""


@dataclass(frozen=True)
class Basic(Node):
    """Base class of what is made at once and has faces with names."""

    sides: ClassVar[tuple[str, ...]]
    """The names of its faces. They turn with the shape."""
