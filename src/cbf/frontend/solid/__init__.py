"""Solids: 3D shapes and what you can do with them."""

from cbf.frontend.solid.edges import Edges
from cbf.frontend.solid.holes import Counterbore, Countersink, DrillPoint
from cbf.frontend.solid.shapes import Box, Cone, Cylinder, Sphere, Torus
from cbf.frontend.solid.solid import Solid

__all__ = [
    "Box",
    "Cone",
    "Counterbore",
    "Countersink",
    "DrillPoint",
    "Cylinder",
    "Edges",
    "Solid",
    "Sphere",
    "Torus",
]
