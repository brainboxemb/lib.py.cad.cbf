"""How MitCAD names faces and edges.

An edge is named after its two faces, as in E{F1:top|F2:side0}. A seam has the same face
twice. A face that was split has a number behind a #, and one that a fillet or a chamfer
made holds the name of the old edge, as in F3:fillet(E{F1:side0|F1:side1}).

---
architecture: [ARCH-EDGE-01]
probes: [PROBE-EDGE-03, PROBE-FILLET-02, PROBE-SHELL-02]
"""

import re

from cbf import ir
from cbf.backends.brackets import split
from cbf.backends.edges import Edge, Face, MadeFace
from cbf.backends.plan import Placed, PlacedFace

_BOX_SIDES = {"side0": "front", "side1": "right", "side2": "back", "side3": "left"}
_MADE = re.compile(r"\w+:(fillet|chamfer)\((.*)\)")


def faces_beside(edge: str, shapes: dict[str, Placed]) -> frozenset[Face]:
    """Read the faces beside an edge; `shapes` has the shape that each feature made."""
    inside = edge.removeprefix("E{").removesuffix("}")
    names = {split(face, "#")[0] for face in split(inside, "|")}
    return frozenset(_face(name, shapes) for name in names)


def is_smooth(edge: Edge) -> bool:
    """Tell whether a fillet lies beside a face that it was made from."""
    return any(
        isinstance(face, MadeFace)
        and ":fillet(" in face.name
        and face.between & edge.faces
        for face in edge.faces
    )


def _face(name: str, shapes: dict[str, Placed]) -> Face:
    feature, _, side = name.partition(":")
    if shape := shapes.get(feature):
        return PlacedFace(shape, _side(shape.solid, side))
    made = _MADE.fullmatch(name)
    return MadeFace(name, faces_beside(made[2], shapes) if made else frozenset())


def _side(solid: ir.Basic, side: str) -> str:
    if isinstance(solid, ir.Box):
        return _BOX_SIDES.get(side, side)
    return "side" if side == "side0" else side
