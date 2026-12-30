"""Which end of a text is at the origin.

---
architecture: [ARCH-TEXT-01]
"""

from enum import Enum


class Align(Enum):
    """The part of a text that is at its origin.

    ---
    api: [API-ALIGN]
    """

    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
