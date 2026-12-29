"""Combine two shapes.

---
architecture: [ARCH-IR-01]
"""

from dataclasses import dataclass, field

from cbf.ir.nodes.base import Node
from cbf.ir.values import UNKNOWN_SOURCE, Source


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
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)


@dataclass(frozen=True)
class Intersect(Node):
    """Only the material that both shapes share."""

    first: Node
    second: Node
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)
