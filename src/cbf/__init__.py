"""Describe CAD models in Python; build them in SolidCraft or MitCAD."""

from cbf import helpers
from cbf.errors import (
    CbfError,
    InvalidModelError,
    NotSupportedError,
    SeparatePiecesWarning,
)
from cbf.frontend.compensation import Compensation, grow, shrink
from cbf.frontend.component import Component
from cbf.frontend.dovetail import Dovetail
from cbf.frontend.geometry import (
    Align,
    Anchor,
    Axis,
    Circular,
    Linear,
    Plane,
    Rectangular,
)
from cbf.frontend.material import Material, Materials
from cbf.frontend.own_component import component
from cbf.frontend.parameters import (
    Configuration,
    Configurations,
    Parameter,
    Type,
    cadmath,
)
from cbf.frontend.sketch import (
    Circle,
    Ellipse,
    Outline,
    Profile,
    Rectangle,
    RegularPolygon,
    Sketch,
    Slot,
    Swept,
    Text,
)
from cbf.frontend.solid import (
    Box,
    Cone,
    Counterbore,
    Countersink,
    Cylinder,
    DrillPoint,
    Edges,
    Solid,
    Sphere,
    TaperedBox,
    Thread,
    Torus,
    this,
)

__all__ = [
    "Align",
    "Anchor",
    "Axis",
    "Box",
    "CbfError",
    "Circle",
    "Circular",
    "Compensation",
    "Component",
    "Cone",
    "Configuration",
    "Configurations",
    "Counterbore",
    "Countersink",
    "Cylinder",
    "Dovetail",
    "DrillPoint",
    "Edges",
    "Ellipse",
    "InvalidModelError",
    "Linear",
    "Material",
    "Materials",
    "NotSupportedError",
    "Outline",
    "Parameter",
    "Plane",
    "Profile",
    "Rectangle",
    "Rectangular",
    "RegularPolygon",
    "SeparatePiecesWarning",
    "Sketch",
    "Slot",
    "Solid",
    "Sphere",
    "TaperedBox",
    "Swept",
    "Text",
    "Thread",
    "Torus",
    "Type",
    "cadmath",
    "component",
    "grow",
    "helpers",
    "shrink",
    "this",
]
