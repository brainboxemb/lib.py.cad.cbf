"""How MitCAD names faces and edges.

An edge is named after its two faces, as in E{F1:top|F2:side0}. A seam has the same face
twice. A face that was split has a number behind a #, and one that a fillet or a chamfer
made holds the name of the old edge, as in F3:fillet(E{F1:side0|F1:side1}). The
name of a copy is around that of the first one, as in F2:inst1(F1:side0).

---
architecture: [ARCH-EDGE-01, ARCH-PATTERN-01]
probes:
  - PROBE-EDGE-03
  - PROBE-FILLET-02
  - PROBE-PATTERN-02
  - PROBE-SHELL-02
  - PROBE-SKETCH-02
"""

import re

from cbf import ir
from cbf.backends.brackets import split
from cbf.backends.edges import Face, Made, MadeFace, Side, copied
from cbf.backends.mitcad.patterns import place_of
from cbf.backends.plan import ChosenFace, Layout, PlacedFace

_BOX_SIDES = {"side0": "front", "side1": "right", "side2": "back", "side3": "left"}
_ENDS = {"end": "top", "start": "bottom"}
_COPY = re.compile(r"(\w+):inst(\d+)\((.*)\)")
_MADE = re.compile(r"\w+:(fillet|chamfer)\((.*)\)")


def sides_of(
    edge: str, shapes: dict[str, Made | Layout], merged: dict[str, list[str]]
) -> frozenset[Side]:
    """Read what lies beside an edge.

    `shapes` has the shape or the copies that each feature made, and `merged` all names
    of a face that several faces became.
    """
    return frozenset(
        frozenset(_face(one, shapes) for one in (name, *merged.get(name, ())))
        for name in split(edge.removeprefix("E{").removesuffix("}"), "|")
    )


def is_face(name: str, chosen: ChosenFace, shapes: dict[str, Made | Layout]) -> bool:
    """Tell whether a name in MitCAD is for the face that the author chose."""
    face = _face(name, shapes)
    faces = {PlacedFace(shape, chosen.side) for shape in chosen.shapes}
    return face in faces


def _face(name: str, shapes: dict[str, Made | Layout]) -> Face:
    name = split(name, "#")[0]
    if copy := _COPY.fullmatch(name):
        feature, number, first = copy.groups()
        layout = shapes[feature]
        return copied(_face(first, shapes), layout, place_of(layout, int(number)))
    feature, _, side = name.partition(":")
    if made := shapes.get(feature):
        shape = made.shape
        if isinstance(shape.solid, ir.Swept):
            kind, _, curve = side.partition("(")
            if kind in _ENDS:
                return PlacedFace(shape, _ENDS[kind])
            return made.face_of(curve.partition("[")[0], name)
        return PlacedFace(shape, _side(shape.solid, side))
    finish = _MADE.fullmatch(name)
    return MadeFace(name, sides_of(finish[2], shapes, {}) if finish else frozenset())


def _side(solid: ir.Basic, side: str) -> str:
    if isinstance(solid, ir.Box):
        return _BOX_SIDES.get(side, side)
    return "side" if side == "side0" else side
