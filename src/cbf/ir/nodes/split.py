"""Keep one side of a shape.

---
architecture: [ARCH-IR-01, ARCH-SPLIT-01]
"""

from dataclasses import dataclass, field

from cbf.ir.frame import Frame
from cbf.ir.nodes.base import Node
from cbf.ir.values import UNKNOWN_SOURCE, Source


@dataclass(frozen=True)
class Split(Node):
    """The part of a shape on one side of a plane.

    ---
    architecture: [ARCH-SPLIT-01]
    """

    child: Node
    plane: Frame
    """The plane lies on the X and Y of this frame."""
    is_positive: bool
    """Whether it is the side that the Z of the frame points to."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)
