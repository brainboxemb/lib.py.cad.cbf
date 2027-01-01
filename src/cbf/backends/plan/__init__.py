"""Decide where every shape goes and what is combined at once.

---
architecture: [ARCH-PLAN-01]
"""

from cbf.backends.plan.components import Definition, Placement, arrange
from cbf.backends.plan.drawing import (
    angle,
    as_outline,
    corners,
    lofted_box,
    long_axis,
    rounded,
    segments,
    slot_centers,
    turned_back,
)
from cbf.backends.plan.following import can_change, plain_cuts
from cbf.backends.plan.growing import growing
from cbf.backends.plan.layouts import (
    Flip,
    Grid,
    Layout,
    Place,
    Ring,
    grows,
    refuse_growing,
)
from cbf.backends.plan.openings import goes_up
from cbf.backends.plan.parts import (
    Again,
    ChosenFace,
    Combined,
    Drawing,
    Drilled,
    Finished,
    Halved,
    Hollow,
    Mirrored,
    Opened,
    Opening,
    Operation,
    Part,
    Patterned,
    Placed,
    PlacedEdges,
    PlacedFace,
    Repeated,
    Scaled,
    Step,
    Stretch,
    Tilted,
)
from cbf.backends.plan.place import place

__all__ = [
    "Again",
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
    "Opening",
    "Operation",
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
    "Step",
    "Stretch",
    "Tilted",
    "angle",
    "arrange",
    "can_change",
    "as_outline",
    "corners",
    "goes_up",
    "growing",
    "grows",
    "lofted_box",
    "long_axis",
    "place",
    "plain_cuts",
    "refuse_growing",
    "rounded",
    "segments",
    "slot_centers",
    "turned_back",
]
