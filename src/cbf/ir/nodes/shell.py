"""Hollow a shape.

---
architecture: [ARCH-IR-01, ARCH-SHELL-01]
"""

from dataclasses import dataclass, field

from cbf.ir.nodes.base import Node
from cbf.ir.nodes.edges import Face
from cbf.ir.values import UNKNOWN_SOURCE, Length, Source, size


@dataclass(frozen=True)
class Shell(Node):
    """A shape of which only walls of one thickness are left, inside its old faces.

    ---
    architecture: [ARCH-SHELL-01]
    """

    child: Node
    thickness: Length
    open: tuple[Face, ...] = ()
    """The faces that are taken away; none leaves a closed space inside."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "thickness", size(self.thickness, "thickness"))
