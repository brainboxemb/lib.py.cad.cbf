"""A shape inside a shape that the author made with a class.

---
architecture: [ARCH-IR-01, ARCH-OWN-01]
"""

from dataclasses import dataclass

from cbf.ir.nodes.base import Node


@dataclass(frozen=True)
class Within(Node):
    """Names a shape in an own shape, wherever that own shape is now.

    It is only a name in a face, and never a part of the model itself.

    ---
    architecture: [ARCH-OWN-01]
    """

    child: Node
    """The shape, as build() placed it."""
    made: Node
    """The own shape, as build() returned it."""
    whole: Node
    """The own shape as it is now, with the moves and operations since then."""
