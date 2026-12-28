"""The directions that a shape can point to."""

from enum import Enum


class Axis(Enum):
    """The direction of a cylinder or a cone.

    ---
    api: [API-AXIS]
    """

    X = "X"
    Y = "Y"
    Z = "Z"
