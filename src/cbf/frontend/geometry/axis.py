"""The directions that a shape can point to.

---
architecture: [ARCH-ORIGIN-01]
"""

from enum import Enum


class Axis(Enum):
    """A direction, for example of a cylinder.

    ---
    api: [API-AXIS]
    """

    X = "X"
    Y = "Y"
    Z = "Z"
