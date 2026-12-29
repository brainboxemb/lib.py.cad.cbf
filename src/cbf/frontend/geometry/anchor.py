"""The point of a basic shape that is put at the origin.

---
architecture: [ARCH-ORIGIN-01]
"""

from enum import Enum


class Anchor(Enum):
    """A point on the bounding box of a basic shape.

    The value says for X, Y and Z: -1 is the lowest side, 0 the middle and 1 the
    highest side.

    ---
    api: [API-ANCHOR]
    architecture: [ARCH-ORIGIN-01]
    """

    CENTER = (0, 0, 0)
    LEFT = (-1, 0, 0)
    RIGHT = (1, 0, 0)
    BOTTOM = (0, 0, -1)
    BOTTOM_LEFT = (-1, 0, -1)
    BOTTOM_RIGHT = (1, 0, -1)
    TOP = (0, 0, 1)
    TOP_LEFT = (-1, 0, 1)
    TOP_RIGHT = (1, 0, 1)
    FRONT = (0, -1, 0)
    FRONT_LEFT = (-1, -1, 0)
    FRONT_RIGHT = (1, -1, 0)
    FRONT_BOTTOM = (0, -1, -1)
    FRONT_BOTTOM_LEFT = (-1, -1, -1)
    FRONT_BOTTOM_RIGHT = (1, -1, -1)
    FRONT_TOP = (0, -1, 1)
    FRONT_TOP_LEFT = (-1, -1, 1)
    FRONT_TOP_RIGHT = (1, -1, 1)
    BACK = (0, 1, 0)
    BACK_LEFT = (-1, 1, 0)
    BACK_RIGHT = (1, 1, 0)
    BACK_BOTTOM = (0, 1, -1)
    BACK_BOTTOM_LEFT = (-1, 1, -1)
    BACK_BOTTOM_RIGHT = (1, 1, -1)
    BACK_TOP = (0, 1, 1)
    BACK_TOP_LEFT = (-1, 1, 1)
    BACK_TOP_RIGHT = (1, 1, 1)
