"""The model as a tree of small immutable nodes."""

from cbf.ir.frame import Frame
from cbf.ir.nodes.base import Basic, Node
from cbf.ir.nodes.component import Component, component_name
from cbf.ir.nodes.configurations import Configuration, Configurations
from cbf.ir.nodes.draft import Draft
from cbf.ir.nodes.edges import Chamfer, Edges, Face, Fillet
from cbf.ir.nodes.holes import (
    Bore,
    Counterbore,
    Countersink,
    DrillPoint,
    Head,
    Hole,
)
from cbf.ir.nodes.looks import Material, color
from cbf.ir.nodes.operations import Cut, Intersect, Join
from cbf.ir.nodes.own import Within
from cbf.ir.nodes.patterns import (
    Across,
    CopyPlace,
    Grid,
    Layout,
    Pattern,
    Repeat,
    Ring,
    Way,
)
from cbf.ir.nodes.placement import Mirror, Move, Place, Rotate
from cbf.ir.nodes.scale import Scale
from cbf.ir.nodes.shell import Shell
from cbf.ir.nodes.sketches import (
    Circle,
    Ellipse,
    Extrude,
    Flat,
    Loft,
    Outline,
    Rectangle,
    RegularPolygon,
    Revolve,
    Segment,
    Slot,
    Swept,
    Through,
    face_of,
)
from cbf.ir.nodes.solids import (
    Box,
    Centered,
    Cone,
    Cylinder,
    Sphere,
    TaperedBox,
    Torus,
)
from cbf.ir.nodes.split import Split
from cbf.ir.nodes.text import Text
from cbf.ir.nodes.threads import Thread
from cbf.ir.values import Point, Source

__all__ = [
    "Across",
    "Basic",
    "Bore",
    "Box",
    "Centered",
    "Chamfer",
    "Circle",
    "Component",
    "Cone",
    "Configuration",
    "Configurations",
    "CopyPlace",
    "Counterbore",
    "Countersink",
    "Draft",
    "DrillPoint",
    "Cut",
    "Cylinder",
    "Edges",
    "Ellipse",
    "Extrude",
    "Face",
    "Fillet",
    "Flat",
    "Frame",
    "Grid",
    "Head",
    "Hole",
    "Intersect",
    "Join",
    "Layout",
    "Loft",
    "Material",
    "Mirror",
    "Move",
    "Node",
    "Outline",
    "Pattern",
    "Place",
    "Point",
    "Rectangle",
    "RegularPolygon",
    "Repeat",
    "Revolve",
    "Ring",
    "Rotate",
    "Scale",
    "Segment",
    "Shell",
    "Slot",
    "Source",
    "Sphere",
    "Split",
    "Swept",
    "TaperedBox",
    "Text",
    "Thread",
    "Through",
    "Torus",
    "Way",
    "Within",
    "color",
    "component_name",
    "face_of",
]
