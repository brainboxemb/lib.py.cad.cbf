"""Tilt faces of a shape.

---
architecture: [ARCH-IR-01, ARCH-TAPER-01]
"""

from dataclasses import dataclass, field

from cbf.errors import InvalidModelError
from cbf.ir.frame import Frame
from cbf.ir.nodes.base import Node
from cbf.ir.nodes.edges import Face
from cbf.ir.values import UNKNOWN_SOURCE, Angle, Source
from cbf.ir.values import angle as checked_angle


@dataclass(frozen=True)
class Draft(Node):
    """A shape of which some faces lean, away from a plane that keeps its size.

    ---
    architecture: [ARCH-TAPER-01]
    """

    child: Node
    angle: Angle
    """In degrees. A positive angle takes material away, further from the plane."""
    faces: tuple[Face, ...]
    fixed: Frame
    """The plane on which nothing changes."""
    source: Source = field(default=UNKNOWN_SOURCE, compare=False, repr=False)

    def __post_init__(self) -> None:
        angle = checked_angle(self.angle, "angle")
        if angle == 0 or abs(angle) >= 90:
            raise InvalidModelError(
                f"angle must be between -90 and 90 and not 0, got {angle:g}."
            )
        object.__setattr__(self, "angle", angle)
