"""How MitCAD names faces and edges.

An edge is named after its two faces, as in E{F1:top|F2:side0}. A seam has the same face
twice. A face that was split has a number behind a #, and one that a fillet or a chamfer
made holds the name of the old edge, as in F3:fillet(E{F1:side0|F1:side1}).

---
architecture: [ARCH-EDGE-01]
probes: [PROBE-EDGE-03, PROBE-FILLET-02, PROBE-SHELL-02, PROBE-SKETCH-02]
"""

import re

from cbf import ir
from cbf.backends.brackets import split
from cbf.backends.edges import Edge, Face, MadeFace, Side
from cbf.backends.plan import Placed, PlacedFace

_BOX_SIDES = {"side0": "front", "side1": "right", "side2": "back", "side3": "left"}
_MADE = re.compile(r"\w+:(fillet|chamfer)\((.*)\)")


def sides_of(
    edge: str, shapes: dict[str, Placed], merged: dict[str, list[str]]
) -> frozenset[Side]:
    """Read what lies beside an edge.

    `shapes` has the shape that each feature made, and `merged` all names of a face
    that several faces became.
    """
    return frozenset(
        frozenset(_face(one, shapes) for one in (name, *merged.get(name, ())))
        for name in split(edge.removeprefix("E{").removesuffix("}"), "|")
    )


def is_smooth(edge: Edge) -> bool:
    """Tell whether a fillet lies beside a face that it was made from."""
    return any(
        isinstance(face, MadeFace)
        and ":fillet(" in face.name
        and any(old & other for old in face.between for other in edge.sides)
        for side in edge.sides
        for face in side
    )


def _face(name: str, shapes: dict[str, Placed]) -> Face:
    name = split(name, "#")[0]
    feature, _, side = name.partition(":")
    if shape := shapes.get(feature):
        if isinstance(shape.solid, ir.Extrude):
            ends = {"end": "top", "start": "bottom"}
            end = side.partition("(")[0]
            return PlacedFace(shape, ends.get(end, name))  # A wall keeps its own name.
        return PlacedFace(shape, _side(shape.solid, side))
    made = _MADE.fullmatch(name)
    return MadeFace(name, sides_of(made[2], shapes, {}) if made else frozenset())


def _side(solid: ir.Basic, side: str) -> str:
    if isinstance(solid, ir.Box):
        return _BOX_SIDES.get(side, side)
    return "side" if side == "side0" else side
