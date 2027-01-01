"""Solids: 3D shapes and what you can do with them."""

from cbf.frontend.solid.definitions import Chamfer, Fillet, Hole
from cbf.frontend.solid.edges import Edges
from cbf.frontend.solid.holes import Counterbore, Countersink, DrillPoint, Thread
from cbf.frontend.solid.shapes import (
    Box,
    Cone,
    Cylinder,
    Sphere,
    TaperedBox,
    Torus,
)
from cbf.frontend.solid.solid import Solid
from cbf.frontend.solid.this import this

__all__ = [
    "Box",
    "Chamfer",
    "Cone",
    "Counterbore",
    "Countersink",
    "Cylinder",
    "DrillPoint",
    "Edges",
    "Fillet",
    "Hole",
    "Solid",
    "Sphere",
    "TaperedBox",
    "Thread",
    "Torus",
    "this",
]
