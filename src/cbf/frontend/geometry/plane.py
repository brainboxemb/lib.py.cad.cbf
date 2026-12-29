"""The plane that a sketch lies on.

---
architecture: [ARCH-SKETCH-01]
"""

from dataclasses import dataclass
from typing import ClassVar

from cbf.ir import Frame
from cbf.ir.frame import rotation_matrix
from cbf.ir.values import number

FACING: dict[str, Frame] = {
    side: Frame(rotation_matrix(angles))
    for side, angles in {
        "top": (0, 0, 0),
        "bottom": (180, 0, 0),
        "front": (90, 0, 0),
        "back": (90, 0, 180),
        "right": (90, 0, 90),
        "left": (90, 0, -90),
    }.items()
}
"""How a sketch lies on a flat side. Seen from outside, x goes to the right and y goes
up; on the bottom, y goes to the front."""


@dataclass(frozen=True)
class Plane:
    """A plane to draw on, through the origin.

    ---
    api: [API-PLANE]
    architecture: [ARCH-SKETCH-01]
    """

    frame: Frame

    XY: ClassVar["Plane"]
    XZ: ClassVar["Plane"]
    YZ: ClassVar["Plane"]

    def offset(self, distance: float) -> "Plane":
        """Return a parallel plane, moved to the side that this plane faces.

        ---
        api: [API-PLANE-OFFSET]
        """
        return Plane(self.frame.moved((0.0, 0.0, number(distance, "distance"))))


Plane.XY = Plane(FACING["top"])
Plane.XZ = Plane(FACING["front"])
Plane.YZ = Plane(FACING["right"])
