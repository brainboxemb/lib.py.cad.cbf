"""Decide where every shape goes and what is combined at once.

---
architecture: [ARCH-PLAN-01]
"""

from cbf.backends.plan.components import Definition, Placement, arrange
from cbf.backends.plan.drawing import (
    angle,
    corners,
    lofted_box,
    long_axis,
    rounded,
    segments,
    slot_centers,
)
from cbf.backends.plan.layouts import Flip, Grid, Layout, Place, Ring
from cbf.backends.plan.openings import goes_up
from cbf.backends.plan.parts import (
    ChosenFace,
    Combined,
    Drawing,
    Drilled,
    Finished,
    Halved,
    Hollow,
    Mirrored,
    Opened,
    Part,
    Patterned,
    Placed,
    PlacedEdges,
    PlacedFace,
    Repeated,
    Scaled,
    Stretch,
    Tilted,
)
from cbf.backends.plan.place import place

__all__ = [
    "ChosenFace",
    "Combined",
    "Definition",
    "Drawing",
    "Drilled",
    "Finished",
    "Flip",
    "Grid",
    "Halved",
    "Hollow",
    "Layout",
    "Mirrored",
    "Opened",
    "Part",
    "Patterned",
    "Place",
    "Placed",
    "PlacedEdges",
    "PlacedFace",
    "Placement",
    "Repeated",
    "Ring",
    "Scaled",
    "Stretch",
    "Tilted",
    "angle",
    "arrange",
    "corners",
    "goes_up",
    "lofted_box",
    "long_axis",
    "place",
    "rounded",
    "segments",
    "slot_centers",
]
